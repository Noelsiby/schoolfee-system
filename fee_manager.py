import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from modules.window_manager import BaseWindow
from modules.styles import configure_styles

class FeeManager:
    def __init__(self, gui_instance):
        self.app = gui_instance
        self.db = gui_instance.db
        self.style = configure_styles()
        self.current_student = None
    
    def show_fee_management(self):
        """Main fee management interface with class-based student selection"""
        self.app.clear_frame()
        
        # Main container
        self.current_frame = ttk.Frame(self.app.main_frame)
        self.current_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Configure grid
        self.current_frame.grid_columnconfigure(0, weight=1)
        self.current_frame.grid_rowconfigure(1, weight=1)
        
        # Title
        ttk.Label(
            self.current_frame, 
            text="FEE MANAGEMENT", 
            style='Header.TLabel'
        ).grid(row=0, column=0, pady=10, sticky="w")
        
        # Filter frame
        filter_frame = ttk.Frame(self.current_frame)
        filter_frame.grid(row=1, column=0, sticky="nsew", pady=10)
        
        # Class/Section selection
        ttk.Label(filter_frame, text="Class:").grid(row=0, column=0, padx=5)
        self.class_filter = ttk.Combobox(
            filter_frame, 
            values=["All"] + ["Nursery", "LKG", "UKG"] + [f"Class {i}" for i in range(1, 11)], 
            state="readonly"
        )
        self.class_filter.grid(row=0, column=1, padx=5)
        self.class_filter.bind("<<ComboboxSelected>>", self.load_students_by_class)
        
        ttk.Label(filter_frame, text="Section:").grid(row=0, column=2, padx=5)
        self.section_filter = ttk.Combobox(
            filter_frame, 
            values=["All", "A", "B", "C"], 
            state="readonly"
        )
        self.section_filter.grid(row=0, column=3, padx=5)
        self.section_filter.bind("<<ComboboxSelected>>", self.load_students_by_class)
        
        # Student list frame
        list_frame = ttk.LabelFrame(self.current_frame, text="Students", padding=10)
        list_frame.grid(row=2, column=0, sticky="nsew", pady=10)
        list_frame.grid_columnconfigure(0, weight=1)
        list_frame.grid_rowconfigure(0, weight=1)
        
        # Student treeview
        columns = ("Adm No", "Name", "Class", "Section", "Bus", "Tuition")
        self.student_tree = ttk.Treeview(
            list_frame, 
            columns=columns, 
            show="headings", 
            selectmode="browse"
        )
        
        for col in columns:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=100, anchor="center")
        
        scroll_y = ttk.Scrollbar(list_frame, orient="vertical", command=self.student_tree.yview)
        scroll_y.grid(row=0, column=1, sticky="ns")
        self.student_tree.configure(yscrollcommand=scroll_y.set)
        
        self.student_tree.grid(row=0, column=0, sticky="nsew")
        self.student_tree.bind("<<TreeviewSelect>>", self.show_student_fee_details)
        
        # Fee details frame
        self.fee_details_frame = ttk.LabelFrame(
            self.current_frame, 
            text="Fee Details", 
            padding=10
        )
        self.fee_details_frame.grid(row=3, column=0, sticky="nsew", pady=10)
        
        # Load initial data
        self.load_students_by_class()
    
    def load_students_by_class(self, event=None):
        """Load students filtered by selected class and section"""
        class_filter = self.class_filter.get()
        section_filter = self.section_filter.get()
        
        self.student_tree.delete(*self.student_tree.get_children())
        
        if class_filter == "All":
            students = self.db.fetch_all(
                "SELECT admission_number, full_name, class, section, bus_route, needs_tuition "
                "FROM students WHERE status='Active'"
            )
        else:
            if section_filter == "All":
                students = self.db.fetch_all(
                    "SELECT admission_number, full_name, class, section, bus_route, needs_tuition "
                    "FROM students WHERE class=? AND status='Active'", 
                    (class_filter,)
                )
            else:
                students = self.db.fetch_all(
                    "SELECT admission_number, full_name, class, section, bus_route, needs_tuition "
                    "FROM students WHERE class=? AND section=? AND status='Active'", 
                    (class_filter, section_filter)
                )
        
        for student in students:
            self.student_tree.insert("", tk.END, values=(
                student[0],
                student[1],
                student[2],
                student[3],
                student[4] if student[4] != "None" else "No",
                "Yes" if student[5] else "No"
            ))
    
    def show_student_fee_details(self, event):
        """Show fee details and payment form for selected student"""
        selected = self.student_tree.selection()
        if not selected:
            return
        
        # Clear previous details
        for widget in self.fee_details_frame.winfo_children():
            widget.destroy()
        
        # Get selected student
        admission_no = self.student_tree.item(selected)['values'][0]
        student = self.db.get_student_by_admission(admission_no)
        
        if not student:
            ttk.Label(self.fee_details_frame, text="No student information found").pack()
            return
        
        self.current_student = student
        
        # Student info
        info_frame = ttk.Frame(self.fee_details_frame)
        info_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(
            info_frame, 
            text=f"Student: {student[2]} ({student[1]})", 
            font=('Arial', 10, 'bold')
        ).pack(side=tk.LEFT)
        
        ttk.Label(
            info_frame, 
            text=f"Class: {student[6]}-{student[7]}", 
            font=('Arial', 10)
        ).pack(side=tk.LEFT, padx=10)
        
        # Fee status tabs
        notebook = ttk.Notebook(self.fee_details_frame)
        notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Payment form
        payment_frame = ttk.LabelFrame(
            self.fee_details_frame, 
            text="Record Payment", 
            padding=10
        )
        payment_frame.pack(fill=tk.X, pady=10)
        
        # Form fields
        ttk.Label(payment_frame, text="Amount:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.payment_amount = ttk.Entry(payment_frame)
        self.payment_amount.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        ttk.Label(payment_frame, text="Discount:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.discount_amount = ttk.Entry(payment_frame)
        self.discount_amount.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        self.discount_amount.insert(0, "0")
        
        ttk.Label(payment_frame, text="Payment Mode:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.payment_mode = ttk.Combobox(
            payment_frame, 
            values=["Cash", "Cheque", "Bank Transfer", "Online"]
        )
        self.payment_mode.grid(row=2, column=1, padx=5, pady=5, sticky="w")
        self.payment_mode.set("Cash")
        
        ttk.Label(payment_frame, text="Received By:").grid(row=3, column=0, padx=5, pady=5, sticky="e")
        self.received_by = ttk.Entry(payment_frame)
        self.received_by.grid(row=3, column=1, padx=5, pady=5, sticky="w")
        self.received_by.insert(0, "Admin")
        
        ttk.Button(
            payment_frame, 
            text="Record Payment", 
            command=self.record_payment, 
            style='Primary.TButton'
        ).grid(row=4, column=1, padx=5, pady=5, sticky="e")
    
    def record_payment(self):
        """Record a new payment for the selected student"""
        if not self.current_student:
            messagebox.showerror("Error", "No student selected")
            return
        
        try:
            amount = float(self.payment_amount.get())
            discount = float(self.discount_amount.get())
            
            if amount <= 0:
                raise ValueError("Amount must be positive")
            if discount < 0:
                raise ValueError("Discount cannot be negative")
            if discount >= amount:
                raise ValueError("Discount cannot exceed amount")
            
            # Generate receipt number
            receipt_no = self.db.generate_receipt_number()
            
            # Record payment (simplified example)
            success = self.db.execute_query(
                "INSERT INTO fee_payments (receipt_number, student_id, amount, discount, payment_date) "
                "VALUES (?, ?, ?, ?, datetime('now'))",
                (receipt_no, self.current_student[0], amount, discount)
            )
            
            if success:
                messagebox.showinfo("Success", f"Payment recorded successfully\nReceipt: {receipt_no}")
                self.show_student_fee_details(None)  # Refresh view
            else:
                raise ValueError("Failed to record payment")
                
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")