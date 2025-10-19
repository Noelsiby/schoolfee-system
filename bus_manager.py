import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class BusManager:
    def __init__(self, app):
        self.app = app
        self.db = app.db
        self.current_route_id = None
        
    def show_bus_routes(self):
        """Display bus route management interface"""
        self.app.clear_frame()
        self.current_route_id = None
        
        # Main container
        container = ttk.Frame(self.app.main_frame)
        container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Route List Frame
        list_frame = ttk.Frame(container)
        list_frame.pack(side='left', fill='y', padx=5, pady=5)
        
        # Route Details Frame
        detail_frame = ttk.LabelFrame(container, text="Route Details")
        detail_frame.pack(side='right', fill='both', expand=True, padx=5, pady=5)
        
        # Route List Treeview
        self.route_tree = ttk.Treeview(list_frame, columns=('id', 'name'), show='headings')
        self.route_tree.heading('id', text='Route ID')
        self.route_tree.heading('name', text='Route Name')
        self.route_tree.column('id', width=80)
        self.route_tree.column('name', width=150)
        self.route_tree.pack(fill='both', expand=True)
        self.route_tree.bind('<<TreeviewSelect>>', self.load_route_details)
        
        # Buttons for route management
        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(fill='x', pady=5)
        
        ttk.Button(btn_frame, text="Add Route", command=self.add_route).pack(side='left', padx=2)
        ttk.Button(btn_frame, text="Delete Route", command=self.delete_route).pack(side='left', padx=2)
        
        # Route Details Form
        detail_form = ttk.Frame(detail_frame)
        detail_form.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(detail_form, text="Route Name:").grid(row=0, column=0, sticky='w')
        self.route_name = ttk.Entry(detail_form)
        self.route_name.grid(row=0, column=1, sticky='ew', padx=5, pady=2)
        
        ttk.Label(detail_form, text="Stops:").grid(row=1, column=0, sticky='nw')
        self.route_stops = tk.Text(detail_form, height=5, width=30)
        self.route_stops.grid(row=1, column=1, sticky='ew', padx=5, pady=2)
        
        ttk.Label(detail_form, text="Bus Number:").grid(row=2, column=0, sticky='w')
        self.bus_number = ttk.Entry(detail_form)
        self.bus_number.grid(row=2, column=1, sticky='ew', padx=5, pady=2)
        
        ttk.Label(detail_form, text="Driver:").grid(row=3, column=0, sticky='w')
        self.driver_name = ttk.Entry(detail_form)
        self.driver_name.grid(row=3, column=1, sticky='ew', padx=5, pady=2)
        
        # Save button
        ttk.Button(detail_frame, text="Save Route", command=self.save_route).pack(pady=5)
        
        # Load existing routes
        self.load_routes()
    
    def load_routes(self):
        """Load all bus routes into the treeview"""
        # Clear existing items
        for item in self.route_tree.get_children():
            self.route_tree.delete(item)
            
        # Example data - replace with actual database query
        routes = [
            (1, "North Route", "Stop1, Stop2, Stop3", "BUS-101", "John Doe"),
            (2, "South Route", "StopA, StopB, StopC", "BUS-102", "Jane Smith")
        ]
        
        for route in routes:
            self.route_tree.insert('', 'end', values=(route[0], route[1]))
    
    def load_route_details(self, event):
        """Load details of selected route"""
        selected = self.route_tree.focus()
        if not selected:
            return
            
        route_data = self.route_tree.item(selected, 'values')
        self.current_route_id = route_data[0]
        
        # Example - replace with actual database query
        route_details = {
            1: ("North Route", "Stop1, Stop2, Stop3", "BUS-101", "John Doe"),
            2: ("South Route", "StopA, StopB, StopC", "BUS-102", "Jane Smith")
        }.get(int(route_data[0]), ("", "", "", ""))
        
        if route_details:
            self.route_name.delete(0, 'end')
            self.route_name.insert(0, route_details[0])
            self.route_stops.delete('1.0', 'end')
            self.route_stops.insert('1.0', route_details[1])
            self.bus_number.delete(0, 'end')
            self.bus_number.insert(0, route_details[2])
            self.driver_name.delete(0, 'end')
            self.driver_name.insert(0, route_details[3])
    
    def add_route(self):
        """Prepare form for adding a new route"""
        self.current_route_id = None
        self.route_name.delete(0, 'end')
        self.route_stops.delete('1.0', 'end')
        self.bus_number.delete(0, 'end')
        self.driver_name.delete(0, 'end')
        self.route_name.focus()
    
    def delete_route(self):
        """Delete selected route"""
        selected = self.route_tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a route to delete")
            return
            
        if messagebox.askyesno("Confirm", "Delete this route and all associated data?"):
            # Delete from database
            self.load_routes()
            self.add_route()  # Clear form
    
    def save_route(self):
        """Save route details to database"""
        name = self.route_name.get().strip()
        stops = self.route_stops.get('1.0', 'end').strip()
        bus_num = self.bus_number.get().strip()
        driver = self.driver_name.get().strip()
        
        if not name:
            messagebox.showwarning("Warning", "Route name is required")
            return
            
        # Save to database
        if self.current_route_id:
            # Update existing route
            messagebox.showinfo("Success", "Route updated successfully")
        else:
            # Add new route
            messagebox.showinfo("Success", "New route added successfully")
        
        self.load_routes()
    
    def show_bus_students(self):
        """Show students assigned to each route with fee information"""
        self.app.clear_frame()
        
        # Main container
        container = ttk.Frame(self.app.main_frame)
        container.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Route selection
        route_frame = ttk.LabelFrame(container, text="Select Bus Route")
        route_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(route_frame, text="Route:").pack(side='left', padx=5)
        self.route_combobox = ttk.Combobox(route_frame, state='readonly')
        self.route_combobox.pack(side='left', padx=5, fill='x', expand=True)
        self.route_combobox.bind('<<ComboboxSelected>>', self.load_students_for_route)
        
        # Load routes into combobox
        self.route_combobox['values'] = ["North Route (BUS-101)", "South Route (BUS-102)"]
        
        # Students Treeview
        student_frame = ttk.LabelFrame(container, text="Students on Route")
        student_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.student_tree = ttk.Treeview(student_frame, columns=('id', 'name', 'grade', 'fee', 'status'), show='headings')
        self.student_tree.heading('id', text='ID')
        self.student_tree.heading('name', text='Name')
        self.student_tree.heading('grade', text='Grade')
        self.student_tree.heading('fee', text='Monthly Fee')
        self.student_tree.heading('status', text='Payment Status')
        
        self.student_tree.column('id', width=50, anchor='center')
        self.student_tree.column('name', width=150)
        self.student_tree.column('grade', width=80, anchor='center')
        self.student_tree.column('fee', width=100, anchor='center')
        self.student_tree.column('status', width=120, anchor='center')
        
        self.student_tree.pack(fill='both', expand=True)
        
        # Fee payment button
        btn_frame = ttk.Frame(container)
        btn_frame.pack(fill='x', pady=5)
        
        ttk.Button(btn_frame, text="Record Payment", command=self.record_payment).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Print Report", command=self.print_report).pack(side='left', padx=5)
    
    def load_students_for_route(self, event=None):
        """Load students for the selected route"""
        selected_route = self.route_combobox.get()
        if not selected_route:
            return
            
        # Clear existing items
        for item in self.student_tree.get_children():
            self.student_tree.delete(item)
            
        # Example data - replace with actual database query
        students = {
            "North Route (BUS-101)": [
                (101, "Alice Johnson", "5A", 500, "Paid (05/01/2023)"),
                (102, "Bob Smith", "6B", 500, "Pending")
            ],
            "South Route (BUS-102)": [
                (201, "Charlie Brown", "4C", 600, "Paid (05/05/2023)"),
                (202, "Diana Prince", "7A", 600, "Pending")
            ]
        }.get(selected_route, [])
        
        for student in students:
            self.student_tree.insert('', 'end', values=student)
    
    def record_payment(self):
        """Record payment for selected student"""
        selected = self.student_tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select a student")
            return
            
        student_data = self.student_tree.item(selected, 'values')
        
        # Payment dialog
        pay_win = tk.Toplevel(self.app.main_frame)
        pay_win.title(f"Record Payment for {student_data[1]}")
        
        ttk.Label(pay_win, text=f"Student: {student_data[1]}").pack(padx=10, pady=5)
        ttk.Label(pay_win, text=f"Grade: {student_data[2]}").pack(padx=10, pady=5)
        ttk.Label(pay_win, text=f"Monthly Fee: {student_data[3]}").pack(padx=10, pady=5)
        
        ttk.Label(pay_win, text="Amount Paid:").pack(padx=10, pady=5)
        amount = ttk.Entry(pay_win)
        amount.pack(padx=10, pady=5)
        amount.insert(0, student_data[3])  # Default to full amount
        
        ttk.Label(pay_win, text="Payment Date:").pack(padx=10, pady=5)
        pay_date = ttk.Entry(pay_win)
        pay_date.pack(padx=10, pady=5)
        pay_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        def save_payment():
            # Save payment to database
            messagebox.showinfo("Success", "Payment recorded successfully")
            pay_win.destroy()
            self.load_students_for_route()
        
        ttk.Button(pay_win, text="Record Payment", command=save_payment).pack(pady=10)
    
    def print_report(self):
        """Generate report for selected route"""
        selected_route = self.route_combobox.get()
        if not selected_route:
            messagebox.showwarning("Warning", "Please select a route")
            return
            
        # Generate report - this would be more comprehensive in real implementation
        report = f"Bus Route Report\n{selected_route}\n\n"
        report += "Students:\n"
        
        for child in self.student_tree.get_children():
            student = self.student_tree.item(child, 'values')
            report += f"{student[0]}: {student[1]} ({student[2]}) - Fee: {student[3]} - Status: {student[4]}\n"
        
        # Show report - in real app you might print or save to file
        messagebox.showinfo("Route Report", report)