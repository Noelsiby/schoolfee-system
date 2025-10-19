import tkinter as tk
from tkinter import ttk, messagebox, font
from datetime import datetime
import webbrowser

class Database:
    """Database class for handling all database operations"""
    def __init__(self):
        # Initialize with some demo data
        self.students = [
            ("1001", "John Doe", "Robert Doe", "Mary Doe", "Male", "Class 5", "A", "2010-05-15", 
             "9876543210", "123 Main St", "Route 1", True, "Active", "2023-01-10"),
            ("1002", "Jane Smith", "Michael Smith", "Sarah Smith", "Female", "Class 3", "B", 
             "2012-08-22", "8765432109", "456 Oak Ave", "Route 2", True, "Active", "2023-01-15"),
            ("1003", "Alex Johnson", "David Johnson", "Lisa Johnson", "Male", "UKG", "A", 
             "2017-03-10", "7654321098", "789 Pine Rd", "Route 3", True, "Active", "2023-02-05")
        ]
        
        # Fee structure data
        self.fee_structure = [
            (1, "Tuition", "Nursery", "All", "Tuition Fee", 800.0, "None", 0.0, "Monthly", "Active"),
            (2, "Tuition", "LKG", "All", "Tuition Fee", 900.0, "None", 0.0, "Monthly", "Active"),
            (3, "Tuition", "UKG", "All", "Tuition Fee", 1000.0, "None", 0.0, "Monthly", "Active"),
            (4, "Tuition", "Class 1", "All", "Tuition Fee", 1100.0, "None", 0.0, "Monthly", "Active"),
            (5, "Tuition", "Class 2", "All", "Tuition Fee", 1200.0, "None", 0.0, "Monthly", "Active"),
            (6, "Tuition", "Class 3", "All", "Tuition Fee", 1300.0, "None", 0.0, "Monthly", "Active"),
            (7, "Tuition", "Class 4", "All", "Tuition Fee", 1400.0, "None", 0.0, "Monthly", "Active"),
            (8, "Tuition", "Class 5", "All", "Tuition Fee", 1500.0, "None", 0.0, "Monthly", "Active"),
            (9, "Tuition", "Class 6", "All", "Tuition Fee", 1600.0, "None", 0.0, "Monthly", "Active"),
            (10, "Tuition", "Class 7", "All", "Tuition Fee", 1700.0, "None", 0.0, "Monthly", "Active"),
            (11, "Tuition", "Class 8", "All", "Tuition Fee", 1800.0, "None", 0.0, "Monthly", "Active"),
            (12, "Tuition", "Class 9", "All", "Tuition Fee", 1900.0, "None", 0.0, "Monthly", "Active"),
            (13, "Tuition", "Class 10", "All", "Tuition Fee", 2000.0, "None", 0.0, "Monthly", "Active"),
            (14, "Bus", "All", "All", "Route 1", 500.0, "None", 0.0, "Monthly", "Active"),
            (15, "Bus", "All", "All", "Route 2", 600.0, "None", 0.0, "Monthly", "Active"),
            (16, "Bus", "All", "All", "Route 3", 700.0, "None", 0.0, "Monthly", "Active")
        ]
        
        # Fee payments data
        self.fee_payments = [
            (1, "1001", 1, "2023-01-10", 1500.0, 0.0, 1500.0, "Cash", "Admin", "Paid"),
            (2, "1001", 14, "2023-01-10", 500.0, 0.0, 500.0, "Cash", "Admin", "Paid"),
            (3, "1002", 6, "2023-01-15", 1300.0, 0.0, 1300.0, "Cash", "Admin", "Paid"),
            (4, "1002", 15, "2023-01-15", 600.0, 0.0, 600.0, "Cash", "Admin", "Paid"),
            (5, "1003", 3, "2023-02-05", 1000.0, 0.0, 1000.0, "Cash", "Admin", "Paid"),
            (6, "1003", 16, "2023-02-05", 700.0, 0.0, 700.0, "Cash", "Admin", "Paid")
        ]
    
    def execute_query(self, query, params=()):
        try:
            if "INSERT INTO students" in query:
                self.students.append(params)
                return True
            elif "INSERT INTO fee_structure" in query:
                self.fee_structure.append(params)
                return True
            elif "INSERT INTO fee_payments" in query:
                self.fee_payments.append(params)
                return True
            elif "UPDATE students" in query:
                student_id = params[-1]
                for i, student in enumerate(self.students):
                    if student[0] == student_id:
                        self.students[i] = params[:-1] + (student[-1],)  # Keep original admission date
                        return True
                return False
            elif "DELETE FROM students" in query:
                admission_no = params[0]
                self.students = [s for s in self.students if s[0] != admission_no]
                return True
            return True
        except Exception as e:
            print(f"Database error: {e}")
            return False
    
    def fetch_all(self, query, params=()):
        try:
            if "SELECT DISTINCT class" in query:
                return list({(s[5],) for s in self.students})
            elif "SELECT DISTINCT section" in query:
                return list({(s[6],) for s in self.students})
            elif "FROM students" in query:
                if "WHERE" in query:
                    if "admission_number LIKE" in query:
                        search = params[0].replace("%", "")
                        return [s for s in self.students if search.lower() in s[0].lower() or 
                                search.lower() in s[1].lower() or search.lower() in s[5].lower()]
                    elif "class=?" in query and "section=?" in query:
                        return [s for s in self.students if s[5] == params[0] and s[6] == params[1]]
                    elif "status='Active'" in query:
                        return [s for s in self.students if s[12] == "Active"]
                return self.students
            elif "FROM fee_structure" in query:
                return self.fee_structure
            elif "FROM fee_payments" in query:
                return self.fee_payments
            return []
        except Exception as e:
            print(f"Fetch error: {e}")
            return []
    
    def fetch_one(self, query, params=()):
        try:
            if "WHERE admission_number" in query:
                for student in self.students:
                    if student[0] == params[0]:
                        return student
            elif "WHERE fee_id" in query:
                for fee in self.fee_structure:
                    if fee[0] == params[0]:
                        return fee
            elif "WHERE student_id" in query:
                for payment in self.fee_payments:
                    if payment[1] == params[0]:
                        return payment
            return None
        except Exception as e:
            print(f"Fetch one error: {e}")
            return None
    
    def get_active_student_count(self):
        return len([s for s in self.students if s[12] == "Active"])
    
    def get_bus_students_count(self):
        return len([s for s in self.students if s[10] != "None"])
    
    def get_tuition_students_count(self):
        return len([s for s in self.students if s[11]])
    
    def get_total_collection(self):
        return sum(payment[6] for payment in self.fee_payments if payment[9] == "Paid")
    
    def get_pending_fees(self):
        return sum(payment[6] for payment in self.fee_payments if payment[9] == "Pending")
    
    def get_defaulter_count(self):
        return len({payment[1] for payment in self.fee_payments if payment[9] == "Pending"})
    
    def get_fee_structure(self):
        return self.fee_structure
    
    def get_student_fee_status(self, student_id):
        """Get fee payment status for a student"""
        student = next((s for s in self.students if s[0] == student_id), None)
        if not student:
            return None
        
        # Get tuition fee for class
        tuition_fee = next((f for f in self.fee_structure 
                          if f[1] == "Tuition" and f[2] == student[5]), None)
        
        # Get bus fee if applicable
        bus_fee = next((f for f in self.fee_structure 
                      if f[1] == "Bus" and f[4] == student[10]), None) if student[10] != "None" else None
        
        # Get payment status
        tuition_payments = [p for p in self.fee_payments 
                          if p[1] == student_id and p[2] == tuition_fee[0]] if tuition_fee else []
        bus_payments = [p for p in self.fee_payments 
                       if p[1] == student_id and p[2] == bus_fee[0]] if bus_fee else []
        
        return {
            "student": student,
            "tuition_fee": tuition_fee,
            "bus_fee": bus_fee,
            "tuition_payments": tuition_payments,
            "bus_payments": bus_payments,
            "last_tuition_payment": max(tuition_payments, key=lambda x: x[3]) if tuition_payments else None,
            "last_bus_payment": max(bus_payments, key=lambda x: x[3]) if bus_payments else None
        }

class StudentManager:
    def __init__(self, app):
        self.app = app
        self.db = app.db
        self.main_frame = app.main_frame
        self.current_frame = None
        self.parent_frame = app.main_frame
        
        # Configure styles
        self.style = ttk.Style()
        self.style.configure('TFrame', background='#f0f0f0')
        self.style.configure('TLabel', background='#f0f0f0', font=('Arial', 10))
        self.style.configure('Header.TLabel', font=('Arial', 14, 'bold'))
        self.style.configure('Card.TFrame', background='white', borderwidth=1, relief='solid')
        self.style.configure('Card.TLabel', background='white')
        self.style.configure('CardValue.TLabel', background='white', font=('Arial', 16, 'bold'))
        self.style.configure('CardTitle.TLabel', background='white', font=('Arial', 10))
        self.style.configure('TButton', font=('Arial', 10), padding=5)
        self.style.configure('Primary.TButton', background='#4CAF50', foreground='white')
        self.style.configure('Secondary.TButton', background='#2196F3', foreground='white')
        self.style.configure('Danger.TButton', background='#f44336', foreground='white')
        self.style.map('Primary.TButton', background=[('active', '#45a049')])
        self.style.map('Secondary.TButton', background=[('active', '#0b7dda')])
        self.style.map('Danger.TButton', background=[('active', '#d32f2f')])
    
    def clear_current_frame(self):
        if self.current_frame:
            self.current_frame.destroy()
            self.current_frame = None
    
    def show_dashboard(self):
        self.clear_current_frame()
        self.current_frame = ttk.Frame(self.parent_frame)
        self.current_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Dashboard title
        ttk.Label(self.current_frame, text="DASHBOARD", style='Header.TLabel').pack(pady=10)
        
        # Stats cards
        stats_frame = ttk.Frame(self.current_frame)
        stats_frame.pack(fill=tk.X, pady=10)
        
        # Create cards
        cards = [
            ("Total Students", self.db.get_active_student_count(), "#4CAF50"),
            ("Bus Students", self.db.get_bus_students_count(), "#2196F3"),
            ("Tuition Students", self.db.get_tuition_students_count(), "#FF9800"),
            ("Total Collection", f"₹{self.db.get_total_collection():,.2f}", "#9C27B0"),
            ("Pending Fees", f"₹{self.db.get_pending_fees():,.2f}", "#F44336"),
            ("Fee Defaulters", self.db.get_defaulter_count(), "#607D8B")
        ]
        
        for i, (title, value, color) in enumerate(cards):
            card = ttk.Frame(stats_frame, style='Card.TFrame')
            card.grid(row=0, column=i, padx=10, sticky="nsew")
            
            ttk.Label(card, text=title, style='CardTitle.TLabel').pack(pady=(10, 5))
            ttk.Label(card, text=value, style='CardValue.TLabel', foreground=color).pack(pady=(0, 10))
            
            # Configure weight for equal spacing
            stats_frame.columnconfigure(i, weight=1)
        
        # Quick actions frame
        actions_frame = ttk.Frame(self.current_frame)
        actions_frame.pack(fill=tk.X, pady=20)
        
        ttk.Label(actions_frame, text="Quick Actions:", font=('Arial', 12)).pack(anchor="w")
        
        btn_frame = ttk.Frame(actions_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        actions = [
            ("Manage Students", self.show_student_management, 'Primary.TButton'),
            ("Collect Fees", self.app.show_fee_management, 'Primary.TButton')
        ]
        
        for i, (text, command, style) in enumerate(actions):
            ttk.Button(btn_frame, text=text, command=command, style=style, width=15).grid(
                row=0, column=i, padx=5, pady=5, sticky="ew")
            btn_frame.columnconfigure(i, weight=1)
    
    def show_student_management(self):
        """Show the main student management screen with 3 options"""
        self.clear_current_frame()
        self.current_frame = ttk.Frame(self.parent_frame)
        self.current_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Title
        ttk.Label(self.current_frame, text="STUDENT MANAGEMENT", style='Header.TLabel').pack(pady=20)
        
        # Create a frame for the buttons
        btn_frame = ttk.Frame(self.current_frame)
        btn_frame.pack(pady=20)
        
        # Create the three main options
        options = [
            ("Add Student", self.show_add_student, 'Primary.TButton'),
            ("View Students", self.show_view_students, 'Secondary.TButton'),
            ("Class View", self.show_class_section_view, 'Secondary.TButton')
        ]
        
        for i, (text, command, style) in enumerate(options):
            btn = ttk.Button(btn_frame, text=text, command=command, style=style, width=20)
            btn.grid(row=0, column=i, padx=20, pady=10, ipady=20)
            btn_frame.columnconfigure(i, weight=1)
        
        # Back to dashboard button
        ttk.Button(self.current_frame, text="Back to Dashboard", command=self.show_dashboard, 
                  style='Danger.TButton').pack(pady=20)
    
    def show_add_student(self):
        self.clear_current_frame()
        self.current_frame = ttk.Frame(self.parent_frame)
        self.current_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create a container frame with padding
        container = ttk.Frame(self.current_frame)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create a scrollable canvas
        canvas = tk.Canvas(container, borderwidth=0, highlightthickness=0, background='#f0f0f0')
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set, background='#f0f0f0')
        
        # Pack the canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Form title
        ttk.Label(scrollable_frame, text="ADD NEW STUDENT", style='Header.TLabel').grid(
            row=0, column=0, columnspan=4, pady=(0, 20), sticky="w")
        
        # Form fields in a grid layout
        fields = [
            ("Admission Number:*", "admission_no", "entry"),
            ("Full Name:*", "full_name", "entry"),
            ("Father's Name:", "father_name", "entry"),
            ("Mother's Name:", "mother_name", "entry"),
            ("Gender:*", "gender", "combobox", ["Male", "Female", "Other"]),
            ("Class:*", "class_", "combobox", ["Nursery", "LKG", "UKG"] + [f"Class {i}" for i in range(1, 11)]),
            ("Section:*", "section", "combobox", ["A", "B", "C"]),
            ("Date of Birth (YYYY-MM-DD):*", "dob", "entry"),
            ("Contact Number:", "contact_no", "entry"),
            ("Address:", "address", "text", 3)
        ]
        
        self.form_vars = {}
        for i, field in enumerate(fields):
            row = i // 2 + 1
            col = (i % 2) * 2
            ttk.Label(scrollable_frame, text=field[0]).grid(row=row, column=col, padx=10, pady=5, sticky="w")
            
            if field[2] == "entry":
                var = ttk.Entry(scrollable_frame, font=('Arial', 10))
                var.grid(row=row, column=col+1, padx=10, pady=5, sticky="ew")
                self.form_vars[field[1]] = var
            elif field[2] == "combobox":
                var = ttk.Combobox(scrollable_frame, values=field[3], state="readonly", font=('Arial', 10))
                var.grid(row=row, column=col+1, padx=10, pady=5, sticky="ew")
                self.form_vars[field[1]] = var
            elif field[2] == "text":
                var = tk.Text(scrollable_frame, height=field[3], font=('Arial', 10), wrap=tk.WORD)
                var.grid(row=row, column=col+1, padx=10, pady=5, sticky="ew")
                self.form_vars[field[1]] = var
        
        # Bus route selection
        ttk.Label(scrollable_frame, text="Bus Route:").grid(
            row=len(fields)//2 + 2, column=0, padx=10, pady=5, sticky="w")
        self.bus_route = ttk.Combobox(scrollable_frame, 
                                     values=["None", "Route 1", "Route 2", "Route 3"], 
                                     state="readonly", font=('Arial', 10))
        self.bus_route.grid(row=len(fields)//2 + 2, column=1, padx=10, pady=5, sticky="ew")
        self.bus_route.set("None")
        
        # Tuition checkbox
        self.needs_tuition = tk.BooleanVar(value=True)
        ttk.Checkbutton(scrollable_frame, text="Needs Tuition", variable=self.needs_tuition, 
                       style='TLabel').grid(row=len(fields)//2 + 3, column=0, padx=10, pady=10, sticky="w")
        
        # Buttons
        btn_frame = ttk.Frame(scrollable_frame)
        btn_frame.grid(row=len(fields)//2 + 4, column=0, columnspan=4, pady=(20, 10))
        
        ttk.Button(btn_frame, text="Save", command=self.save_student, 
                  style='Primary.TButton', width=15).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Clear", command=self.clear_form, 
                  style='Secondary.TButton', width=15).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Back", command=self.show_student_management, 
                  style='Danger.TButton', width=15).pack(side=tk.RIGHT, padx=5)
        
        # Configure grid weights
        for i in range(4):
            scrollable_frame.columnconfigure(i, weight=1)
        
        # Update the scrollable frame to fit all content
        scrollable_frame.update_idletasks()
        canvas.config(scrollregion=canvas.bbox("all"))
        
        # Set focus to first field
        self.form_vars["admission_no"].focus_set()
    
    def save_student(self):
        try:
            # Get all form values
            student_data = (
                self.form_vars["admission_no"].get(),
                self.form_vars["full_name"].get(),
                self.form_vars["father_name"].get(),
                self.form_vars["mother_name"].get(),
                self.form_vars["gender"].get(),
                self.form_vars["class_"].get(),
                self.form_vars["section"].get(),
                self.form_vars["dob"].get(),
                self.form_vars["contact_no"].get(),
                self.form_vars["address"].get("1.0", tk.END).strip(),
                self.bus_route.get(),
                self.needs_tuition.get(),
                "Active",
                datetime.now().strftime("%Y-%m-%d")
            )
            
            # Validate required fields
            required_fields = [
                (student_data[0], "Admission Number"),
                (student_data[1], "Full Name"),
                (student_data[4], "Gender"),
                (student_data[5], "Class"),
                (student_data[6], "Section"),
                (student_data[7], "Date of Birth")
            ]
            
            missing_fields = [name for value, name in required_fields if not value]
            if missing_fields:
                raise ValueError(f"Please fill all required fields: {', '.join(missing_fields)}")
            
            # Validate date format
            try:
                datetime.strptime(student_data[7], "%Y-%m-%d")
            except ValueError:
                raise ValueError("Date of Birth must be in YYYY-MM-DD format!")
            
            # Check if admission number exists
            existing = self.db.fetch_one("SELECT * FROM students WHERE admission_number=?", (student_data[0],))
            if existing:
                raise ValueError("Admission number already exists!")
            
            # Insert into database
            success = self.db.execute_query('''
                INSERT INTO students 
                (admission_number, full_name, father_name, mother_name, gender,
                 class, section, dob, contact_number, address, 
                 bus_route, needs_tuition, status, admission_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', student_data)
            
            if not success:
                raise ValueError("Failed to save student data!")
            
            messagebox.showinfo("Success", "Student added successfully!")
            self.clear_form()
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def clear_form(self):
        for var in self.form_vars.values():
            if isinstance(var, ttk.Entry):
                var.delete(0, tk.END)
            elif isinstance(var, ttk.Combobox):
                var.set('')
            elif isinstance(var, tk.Text):
                var.delete("1.0", tk.END)
        
        self.bus_route.set("None")
        self.needs_tuition.set(True)
    
    def show_view_students(self):
        self.clear_current_frame()
        self.current_frame = ttk.Frame(self.parent_frame)
        self.current_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Container frame
        container = ttk.Frame(self.current_frame)
        container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Title
        ttk.Label(container, text="VIEW STUDENTS", style='Header.TLabel').pack(pady=(0, 10), anchor="w")
        
        # Search controls
        search_frame = ttk.Frame(container)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=5)
        self.search_entry = ttk.Entry(search_frame, width=40, font=('Arial', 10))
        self.search_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.search_entry.bind('<Return>', lambda e: self.search_students())
        
        ttk.Button(search_frame, text="Search", command=self.search_students, 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Refresh", command=self.load_students, 
                  style='Secondary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(search_frame, text="Back", command=self.show_student_management, 
                  style='Danger.TButton').pack(side=tk.RIGHT, padx=5)
        
        # Student table frame
        table_frame = ttk.Frame(container)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # Student table
        columns = ("ID", "Adm No", "Name", "Class", "Section", "Contact", "Bus", "Tuition", "Status")
        self.student_tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        
        # Configure columns
        col_widths = [40, 80, 150, 80, 60, 100, 50, 60, 80]
        for col, width in zip(columns, col_widths):
            self.student_tree.heading(col, text=col, anchor="center")
            self.student_tree.column(col, width=width, anchor="center", minwidth=width)
        
        # Configure tags for status
        self.student_tree.tag_configure('Active', background='#e8f5e9')
        self.student_tree.tag_configure('Inactive', background='#ffebee')
        
        # Add scrollbars
        scroll_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.student_tree.yview)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x = ttk.Scrollbar(table_frame, orient="horizontal", command=self.student_tree.xview)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.student_tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        self.student_tree.pack(fill=tk.BOTH, expand=True)
        
        # Load data
        self.load_students()
        
        # Add double-click event for editing
        self.student_tree.bind("<Double-1>", self.edit_student)
        
        # Add context menu
        self.context_menu = tk.Menu(self.student_tree, tearoff=0)
        self.context_menu.add_command(label="Edit Student", command=self.edit_selected_student)
        self.context_menu.add_command(label="View Details", command=self.view_student_details)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Delete Student", command=self.delete_selected_student)
        self.student_tree.bind("<Button-3>", self.show_context_menu)
    
    def load_students(self, search_term=None):
        self.student_tree.delete(*self.student_tree.get_children())
        
        if search_term:
            students = self.db.fetch_all('''
                SELECT admission_number, full_name, class, section, 
                       contact_number, bus_route, needs_tuition, status
                FROM students
                WHERE (admission_number LIKE ? OR full_name LIKE ? OR class LIKE ?)
                ORDER BY class, section, full_name
            ''', (f"%{search_term}%", f"%{search_term}%", f"%{search_term}%"))
        else:
            students = self.db.fetch_all('''
                SELECT admission_number, full_name, class, section, 
                       contact_number, bus_route, needs_tuition, status
                FROM students
                ORDER BY class, section, full_name
            ''')
        
        for i, student in enumerate(students, 1):
            self.student_tree.insert("", tk.END, values=(
                i,
                student[0],
                student[1],
                student[2],
                student[3],
                student[4],
                student[5] if student[5] != "None" else "No",
                "Yes" if student[6] else "No",
                student[7]
            ), tags=(student[7],))
    
    def search_students(self):
        search_term = self.search_entry.get()
        self.load_students(search_term)
    
    def edit_selected_student(self):
        selected = self.student_tree.selection()
        if selected:
            self.edit_student(None)
    
    def delete_selected_student(self):
        selected = self.student_tree.selection()
        if not selected:
            return
        
        # Get admission number from the selected row
        admission_no = self.student_tree.item(selected)['values'][1]
        
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete student {admission_no}?"):
            success = self.db.execute_query("DELETE FROM students WHERE admission_number=?", (admission_no,))
            
            if success:
                messagebox.showinfo("Success", "Student deleted successfully!")
                self.load_students()
            else:
                messagebox.showerror("Error", "Failed to delete student!")
    
    def view_student_details(self):
        selected = self.student_tree.selection()
        if not selected:
            return
        
        # Get admission number from the selected row
        admission_no = self.student_tree.item(selected)['values'][1]
        
        # Find the student in our database
        student = self.db.fetch_one("SELECT * FROM students WHERE admission_number=?", (admission_no,))
        
        if not student:
            messagebox.showerror("Error", "Student not found!")
            return
        
        self.show_student_details(student)
    
    def show_student_details(self, student):
        details_window = tk.Toplevel(self.app.root)
        details_window.title(f"Student Details - {student[0]}")
        details_window.geometry("600x600")
        details_window.resizable(False, False)
        
        # Main container
        container = ttk.Frame(details_window)
        container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        ttk.Label(container, text=f"STUDENT DETAILS - {student[0]}", 
                 style='Header.TLabel').pack(pady=(0, 15), anchor="w")
        
        # Details frame with scrollbar
        details_frame = ttk.Frame(container)
        details_frame.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(details_frame, borderwidth=0, highlightthickness=0, background='#f0f0f0')
        scrollbar = ttk.Scrollbar(details_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set, background='#f0f0f0')
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Student information
        info_labels = [
            ("Admission Number:", student[0]),
            ("Full Name:", student[1]),
            ("Father's Name:", student[2]),
            ("Mother's Name:", student[3]),
            ("Gender:", student[4]),
            ("Class:", f"{student[5]} - {student[6]}"),
            ("Date of Birth:", student[7]),
            ("Contact Number:", student[8]),
            ("Address:", student[9]),
            ("Bus Route:", student[10] if student[10] != "None" else "No"),
            ("Needs Tuition:", "Yes" if student[11] else "No"),
            ("Status:", student[12]),
            ("Admission Date:", student[13])
        ]
        
        for i, (label, value) in enumerate(info_labels):
            ttk.Label(scrollable_frame, text=label, font=('Arial', 10, 'bold')).grid(
                row=i, column=0, padx=5, pady=2, sticky="w")
            ttk.Label(scrollable_frame, text=value).grid(
                row=i, column=1, padx=5, pady=2, sticky="w")
        
        # Buttons
        btn_frame = ttk.Frame(container)
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        
        ttk.Button(btn_frame, text="Edit", command=lambda: self.edit_student_window(student, details_window), 
                  style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Close", command=details_window.destroy, 
                  style='Secondary.TButton').pack(side=tk.RIGHT, padx=5)
    
    def edit_student_window(self, student, parent_window):
        parent_window.destroy()
        self.show_edit_student(student)
    
    def edit_student(self, event):
        selected = self.student_tree.selection()
        if not selected:
            return
        
        # Get admission number from the selected row
        admission_no = self.student_tree.item(selected)['values'][1]
        
        # Find the student in our database
        student = self.db.fetch_one("SELECT * FROM students WHERE admission_number=?", (admission_no,))
        
        if not student:
            messagebox.showerror("Error", "Student not found!")
            return
        
        self.show_edit_student(student)
    
    def show_context_menu(self, event):
        item = self.student_tree.identify_row(event.y)
        if item:
            self.student_tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)
    
    def show_edit_student(self, student):
        self.clear_current_frame()
        self.current_frame = ttk.Frame(self.parent_frame)
        self.current_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Container frame
        container = ttk.Frame(self.current_frame)
        container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Title
        ttk.Label(container, text=f"EDIT STUDENT - {student[0]}", style='Header.TLabel').pack(pady=(0, 15), anchor="w")
        
        # Form fields in a grid layout
        fields = [
            ("Admission Number:*", "edit_admission_no", "entry", student[0]),
            ("Full Name:*", "edit_full_name", "entry", student[1]),
            ("Father's Name:", "edit_father_name", "entry", student[2]),
            ("Mother's Name:", "edit_mother_name", "entry", student[3]),
            ("Gender:*", "edit_gender", "combobox", ["Male", "Female", "Other"], student[4]),
            ("Class:*", "edit_class", "combobox", ["Nursery", "LKG", "UKG"] + [f"Class {i}" for i in range(1, 11)], student[5]),
            ("Section:*", "edit_section", "combobox", ["A", "B", "C"], student[6]),
            ("Date of Birth (YYYY-MM-DD):*", "edit_dob", "entry", student[7]),
            ("Contact Number:", "edit_contact_no", "entry", student[8]),
            ("Address:", "edit_address", "text", 3, student[9])
        ]
        
        self.edit_vars = {}
        for i, field in enumerate(fields):
            row = i // 2 + 1
            col = (i % 2) * 2
            ttk.Label(container, text=field[0]).grid(row=row, column=col, padx=10, pady=5, sticky="w")
            
            if field[2] == "entry":
                var = ttk.Entry(container, font=('Arial', 10))
                var.insert(0, field[3])
                var.grid(row=row, column=col+1, padx=10, pady=5, sticky="ew")
                self.edit_vars[field[1]] = var
            elif field[2] == "combobox":
                var = ttk.Combobox(container, values=field[4], state="readonly", font=('Arial', 10))
                var.set(field[5])
                var.grid(row=row, column=col+1, padx=10, pady=5, sticky="ew")
                self.edit_vars[field[1]] = var
            elif field[2] == "text":
                var = tk.Text(container, height=field[3], font=('Arial', 10), wrap=tk.WORD)
                var.insert("1.0", field[5])
                var.grid(row=row, column=col+1, padx=10, pady=5, sticky="ew")
                self.edit_vars[field[1]] = var
        
        # Bus route selection
        ttk.Label(container, text="Bus Route:").grid(
            row=len(fields)//2 + 2, column=0, padx=10, pady=5, sticky="w")
        self.edit_bus_route = ttk.Combobox(container, 
                                         values=["None", "Route 1", "Route 2", "Route 3"], 
                                         state="readonly", font=('Arial', 10))
        self.edit_bus_route.set(student[10])
        self.edit_bus_route.grid(row=len(fields)//2 + 2, column=1, padx=10, pady=5, sticky="ew")
        
        # Tuition checkbox
        self.edit_needs_tuition = tk.BooleanVar(value=student[11])
        ttk.Checkbutton(container, text="Needs Tuition", variable=self.edit_needs_tuition, 
                       style='TLabel').grid(row=len(fields)//2 + 3, column=0, padx=10, pady=10, sticky="w")
        
        # Status dropdown
        ttk.Label(container, text="Status:*").grid(
            row=len(fields)//2 + 3, column=2, padx=10, pady=5, sticky="w")
        self.edit_status = ttk.Combobox(container, values=["Active", "Inactive"], state="readonly", font=('Arial', 10))
        self.edit_status.set(student[12])
        self.edit_status.grid(row=len(fields)//2 + 3, column=3, padx=10, pady=5, sticky="ew")
        
        # Buttons
        btn_frame = ttk.Frame(container)
        btn_frame.grid(row=len(fields)//2 + 4, column=0, columnspan=4, pady=(20, 0))
        
        ttk.Button(btn_frame, text="Update", command=lambda: self.update_student(student[0]), 
                  style='Primary.TButton').pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Delete", command=lambda: self.delete_student(student[0]), 
                  style='Danger.TButton').pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Back", command=self.show_view_students, 
                  style='Secondary.TButton').pack(side=tk.RIGHT, padx=5)
        
        # Configure grid weights
        for i in range(4):
            container.columnconfigure(i, weight=1)
    
    def update_student(self, original_admission_no):
        try:
            student_data = (
                self.edit_vars["edit_admission_no"].get(),
                self.edit_vars["edit_full_name"].get(),
                self.edit_vars["edit_father_name"].get(),
                self.edit_vars["edit_mother_name"].get(),
                self.edit_vars["edit_gender"].get(),
                self.edit_vars["edit_class"].get(),
                self.edit_vars["edit_section"].get(),
                self.edit_vars["edit_dob"].get(),
                self.edit_vars["edit_contact_no"].get(),
                self.edit_vars["edit_address"].get("1.0", tk.END).strip(),
                self.edit_bus_route.get(),
                self.edit_needs_tuition.get(),
                self.edit_status.get(),
                original_admission_no  # Original admission number for WHERE clause
            )
            
            # Validate required fields
            required_fields = [
                (student_data[0], "Admission Number"),
                (student_data[1], "Full Name"),
                (student_data[4], "Gender"),
                (student_data[5], "Class"),
                (student_data[6], "Section"),
                (student_data[7], "Date of Birth"),
                (student_data[12], "Status")
            ]
            
            missing_fields = [name for value, name in required_fields if not value]
            if missing_fields:
                raise ValueError(f"Please fill all required fields: {', '.join(missing_fields)}")
            
            # Validate date format
            try:
                datetime.strptime(student_data[7], "%Y-%m-%d")
            except ValueError:
                raise ValueError("Date of Birth must be in YYYY-MM-DD format!")
            
            # Check if new admission number exists (if changed)
            if student_data[0] != original_admission_no:
                existing = self.db.fetch_one("SELECT * FROM students WHERE admission_number=?", (student_data[0],))
                if existing:
                    raise ValueError("Admission number already exists!")
            
            # Update database
            success = self.db.execute_query('''
                UPDATE students SET 
                admission_number=?, full_name=?, father_name=?, mother_name=?, gender=?,
                class=?, section=?, dob=?, contact_number=?, address=?,
                bus_route=?, needs_tuition=?, status=?
                WHERE admission_number=?
            ''', student_data)
            
            if not success:
                raise ValueError("Failed to update student record!")
            
            messagebox.showinfo("Success", "Student updated successfully!")
            self.show_view_students()
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def delete_student(self, admission_no):
        if messagebox.askyesno("Confirm", f"Are you sure you want to delete student {admission_no}?"):
            success = self.db.execute_query("DELETE FROM students WHERE admission_number=?", (admission_no,))
            
            if success:
                messagebox.showinfo("Success", "Student deleted successfully!")
                self.show_view_students()
            else:
                messagebox.showerror("Error", "Failed to delete student!")
    
    def show_class_section_view(self):
        self.clear_current_frame()
        self.current_frame = ttk.Frame(self.parent_frame)
        self.current_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Container frame
        container = ttk.Frame(self.current_frame)
        container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Title
        ttk.Label(container, text="CLASS/SECTION VIEW", style='Header.TLabel').pack(pady=(0, 10), anchor="w")
        
        # Back button
        ttk.Button(container, text="Back", command=self.show_student_management, 
                  style='Danger.TButton').pack(anchor="e", pady=(0, 10))
        
        # Filter controls
        filter_frame = ttk.Frame(container)
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(filter_frame, text="Filter by Class:").pack(side=tk.LEFT, padx=5)
        self.class_filter = ttk.Combobox(filter_frame, 
                                       values=["All"] + ["Nursery", "LKG", "UKG"] + [f"Class {i}" for i in range(1, 11)], 
                                       state="readonly", font=('Arial', 10))
        self.class_filter.pack(side=tk.LEFT, padx=5)
        self.class_filter.set("All")
        self.class_filter.bind('<<ComboboxSelected>>', lambda e: self.load_class_section_view())
        
        ttk.Button(filter_frame, text="Refresh", command=self.load_class_section_view, 
                  style='Secondary.TButton').pack(side=tk.LEFT, padx=5)
        
        # Notebook for class/section tabs
        self.class_notebook = ttk.Notebook(container)
        self.class_notebook.pack(fill=tk.BOTH, expand=True)
        
        # Load initial data
        self.load_class_section_view()
    
    def load_class_section_view(self):
        # Clear existing tabs
        for tab in self.class_notebook.tabs():
            self.class_notebook.forget(tab)
        
        class_filter = self.class_filter.get()
        
        if class_filter == "All":
            classes = self.db.fetch_all("SELECT DISTINCT class FROM students WHERE status='Active' ORDER BY class")
        else:
            classes = [(class_filter,)]
        
        for class_ in classes:
            class_ = class_[0]
            sections = self.db.fetch_all('''
                SELECT DISTINCT section FROM students 
                WHERE class=? AND status='Active' 
                ORDER BY section
            ''', (class_,))
            
            for section in sections:
                section = section[0]
                tab = ttk.Frame(self.class_notebook)
                self.class_notebook.add(tab, text=f"{class_} - {section}")
                
                # Container frame for the tab
                tab_container = ttk.Frame(tab)
                tab_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
                
                # Treeview for students
                tree = ttk.Treeview(tab_container, columns=("ID", "Adm No", "Name", "Contact", "Bus", "Tuition"), 
                                  show="headings", selectmode="browse")
                
                # Configure columns
                col_widths = [40, 80, 200, 100, 50, 60]
                for col, width in zip(("ID", "Adm No", "Name", "Contact", "Bus", "Tuition"), col_widths):
                    tree.heading(col, text=col, anchor="center")
                    tree.column(col, width=width, anchor="center", minwidth=width)
                
                # Add scrollbars
                scroll_y = ttk.Scrollbar(tab_container, orient="vertical", command=tree.yview)
                scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
                scroll_x = ttk.Scrollbar(tab_container, orient="horizontal", command=tree.xview)
                scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
                tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
                
                tree.pack(fill=tk.BOTH, expand=True)
                
                # Load students
                students = self.db.fetch_all('''
                    SELECT admission_number, full_name, contact_number, bus_route, needs_tuition
                    FROM students
                    WHERE class=? AND section=? AND status='Active'
                    ORDER BY full_name
                ''', (class_, section))
                
                for i, student in enumerate(students, 1):
                    tree.insert("", tk.END, values=(
                        i,
                        student[0],
                        student[1],
                        student[2],
                        student[3] if student[3] != "None" else "No",
                        "Yes" if student[4] else "No"
                    ))
                
                # Add double-click event for viewing details
                tree.bind("<Double-1>", lambda e, t=tree: self.view_class_student_details(t))
    
    def view_class_student_details(self, tree):
        selected = tree.selection()
        if not selected:
            return
        
        # Get admission number from the selected row
        admission_no = tree.item(selected)['values'][1]
        
        # Find the student in our database
        student = self.db.fetch_one("SELECT * FROM students WHERE admission_number=?", (admission_no,))
        
        if not student:
            messagebox.showerror("Error", "Student not found!")
            return
        
        self.show_student_details(student)

class SchoolFeeSystemGUI:
    def __init__(self, root):
        self.root = root
        self.db = Database()
        
        # Configure main window
        self.root.title("School Fee Management System")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Set theme
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Create main container frame
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Initialize StudentManager
        self.student_manager = StudentManager(self)
        
        # Create menu and show welcome screen
        self.create_menu()
        self.show_welcome_screen()
    
    def create_menu(self):
        menubar = tk.Menu(self.root)
        
        # Student Menu
        student_menu = tk.Menu(menubar, tearoff=0)
        student_menu.add_command(label="Dashboard", command=self.student_manager.show_dashboard)
        student_menu.add_command(label="Manage Students", command=self.student_manager.show_student_management)
        student_menu.add_separator()
        student_menu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="Students", menu=student_menu)
        
        # Fee Menu
        fee_menu = tk.Menu(menubar, tearoff=0)
        fee_menu.add_command(label="Fee Management", command=self.show_fee_management)
        fee_menu.add_command(label="Fee Reports", command=self.show_fee_reports)
        menubar.add_cascade(label="Fees", menu=fee_menu)
        
        # Reports Menu
        reports_menu = tk.Menu(menubar, tearoff=0)
        reports_menu.add_command(label="Student Reports", command=self.show_student_reports)
        reports_menu.add_command(label="Fee Defaulters", command=self.show_fee_defaulters)
        menubar.add_cascade(label="Reports", menu=reports_menu)
        
        # Help Menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Documentation", command=self.show_documentation)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)
        
        self.root.config(menu=menubar)
    
    def show_fee_management(self):
        self.clear_frame()
        ttk.Label(self.main_frame, 
                 text="Fee Management Module",
                 font=('Arial', 14, 'bold')).pack(pady=50)
        ttk.Label(self.main_frame, 
                 text="This module will allow you to manage student fees",
                 font=('Arial', 12)).pack()
        
        # Add some placeholder content
        btn_frame = ttk.Frame(self.main_frame)
        btn_frame.pack(pady=20)
        
        ttk.Button(btn_frame, text="Collect Fees", style='Primary.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="View Fee Records", style='Secondary.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="Back to Dashboard", command=self.student_manager.show_dashboard, 
                  style='Danger.TButton').pack(side=tk.LEFT, padx=10)
    
    def show_fee_reports(self):
        messagebox.showinfo("Info", "Fee reports module will be implemented here")
    
    def show_student_reports(self):
        messagebox.showinfo("Info", "Student reports module will be implemented here")
    
    def show_fee_defaulters(self):
        messagebox.showinfo("Info", "Fee defaulters module will be implemented here")
    
    def show_documentation(self):
        try:
            webbrowser.open("https://example.com/documentation")  # Replace with actual docs URL
        except:
            messagebox.showinfo("Documentation", "Please visit our website for documentation.")
    
    def show_about(self):
        about_window = tk.Toplevel(self.root)
        about_window.title("About")
        about_window.geometry("400x300")
        about_window.resizable(False, False)
        
        ttk.Label(about_window, text="School Fee Management System", font=('Arial', 14, 'bold')).pack(pady=20)
        ttk.Label(about_window, text="Version 1.0", font=('Arial', 12)).pack()
        ttk.Label(about_window, text="\nDeveloped by:\nYour Company Name", font=('Arial', 11)).pack()
        ttk.Label(about_window, text="\n© 2023 All Rights Reserved", font=('Arial', 10)).pack()
        
        ttk.Button(about_window, text="Close", command=about_window.destroy, style='Primary.TButton').pack(pady=20)
    
    def show_welcome_screen(self):
        self.clear_frame()
        
        # Welcome frame with some styling
        welcome_frame = ttk.Frame(self.main_frame, style='Card.TFrame')
        welcome_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=50)
        
        ttk.Label(welcome_frame, 
                 text="School Fee Management System",
                 font=('Arial', 18, 'bold')).pack(pady=30)
        
        ttk.Label(welcome_frame, 
                 text="Welcome to the School Fee Management System\n\n"
                      "Please select an option from the menu to begin",
                 font=('Arial', 12),
                 justify=tk.CENTER).pack(pady=20)
        
        # Quick action buttons
        btn_frame = ttk.Frame(welcome_frame)
        btn_frame.pack(pady=30)
        
        actions = [
            ("Dashboard", self.student_manager.show_dashboard, 'Primary.TButton'),
            ("Manage Students", self.student_manager.show_student_management, 'Secondary.TButton'),
            ("Collect Fees", self.show_fee_management, 'Primary.TButton')
        ]
        
        for i, (text, command, style) in enumerate(actions):
            ttk.Button(btn_frame, text=text, command=command, style=style, width=15).grid(
                row=0, column=i, padx=5, pady=5, sticky="ew")
            btn_frame.columnconfigure(i, weight=1)
        
        # Show dashboard by default
        self.student_manager.show_dashboard()
    
    def clear_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = SchoolFeeSystemGUI(root)
    root.mainloop()