import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

class ReportManager:
    def __init__(self, app):
        self.app = app
        self.db = app.db
        
    def show_daily_collection(self):
        self.app.create_report_ui("daily")
        
    def show_monthly_collection(self):
        self.app.create_report_ui("monthly")
        
    def show_payment_history(self):
        self.app.create_payment_history_ui()
        
    def show_fee_defaulters(self):
        self.app.create_fee_defaulters_ui()
        
    def show_collection_report(self):
        self.app.create_collection_report_ui()
        
    def generate_report(self, report_type):
        """Generate and display the report"""
        self.app.report_tree.delete(*self.app.report_tree.get_children())
        total = 0
        
        try:
            if report_type == "daily":
                date = self.app.report_date.get()
                # Validate date format
                datetime.strptime(date, "%Y-%m-%d")
                
                payments = self.db.fetch_all('''
                    SELECT p.payment_date, s.full_name, s.class, f.fee_type, f.fee_name, 
                           p.amount_paid, p.discount_amount, p.original_amount
                    FROM fee_payments p
                    JOIN students s ON p.student_id = s.student_id
                    JOIN fee_structure f ON p.fee_id = f.fee_id
                    WHERE date(p.payment_date) = ? AND p.status = 'Paid'
                    ORDER BY p.payment_date DESC
                ''', (date,))
            else:
                month = self.app.report_month.get()
                year = self.app.report_year.get()
                
                payments = self.db.fetch_all('''
                    SELECT p.payment_date, s.full_name, s.class, f.fee_type, f.fee_name, 
                           p.amount_paid, p.discount_amount, p.original_amount
                    FROM fee_payments p
                    JOIN students s ON p.student_id = s.student_id
                    JOIN fee_structure f ON p.fee_id = f.fee_id
                    WHERE strftime('%m', p.payment_date) = ? 
                      AND strftime('%Y', p.payment_date) = ?
                      AND p.status = 'Paid'
                    ORDER BY p.payment_date DESC
                ''', (month, year))
            
            for payment in payments:
                self.app.report_tree.insert("", "end", values=(
                    payment[0],
                    payment[1],
                    payment[2],
                    payment[3],
                    payment[4],
                    f"₹{float(payment[5]):.2f}",
                    f"₹{float(payment[6]):.2f}" if payment[6] else "-",
                    f"₹{float(payment[7]):.2f}"
                ))
                total += float(payment[5])
            
            self.app.total_label.config(text=f"₹{total:.2f}")
            
        except ValueError:
            messagebox.showerror("Error", "Invalid date format. Please use YYYY-MM-DD")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")
    
    def generate_payment_history(self, student_id=None, student_name=None):
        """Generate payment history for a specific student or all students"""
        self.app.report_tree.delete(*self.app.report_tree.get_children())
        total = 0
        
        try:
            query = '''
                SELECT p.payment_id, p.payment_date, s.full_name, s.class, 
                       f.fee_type, f.fee_name, p.amount_paid, p.discount_amount, 
                       p.original_amount, p.status, p.payment_method
                FROM fee_payments p
                JOIN students s ON p.student_id = s.student_id
                JOIN fee_structure f ON p.fee_id = f.fee_id
            '''
            params = ()
            
            if student_id:
                query += " WHERE s.student_id = ?"
                params = (student_id,)
            elif student_name:
                query += " WHERE s.full_name LIKE ?"
                params = (f"%{student_name}%",)
            
            query += " ORDER BY p.payment_date DESC"
            
            payments = self.db.fetch_all(query, params)
            
            for payment in payments:
                self.app.report_tree.insert("", "end", values=(
                    payment[0],  # Payment ID
                    payment[1],  # Date
                    payment[2],  # Student Name
                    payment[3],  # Class
                    payment[4],  # Fee Type
                    payment[5],  # Fee Name
                    f"₹{float(payment[6]):.2f}",  # Amount Paid
                    f"₹{float(payment[7]):.2f}" if payment[7] else "-",  # Discount
                    f"₹{float(payment[8]):.2f}",  # Original Amount
                    payment[9],  # Status
                    payment[10]  # Payment Method
                ))
                if payment[9] == 'Paid':
                    total += float(payment[6])
            
            self.app.total_label.config(text=f"₹{total:.2f}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate payment history: {str(e)}")
    
    def generate_fee_defaulters(self, class_filter=None, fee_type=None):
        """Generate list of fee defaulters"""
        self.app.report_tree.delete(*self.app.report_tree.get_children())
        total_defaulters = 0
        
        try:
            query = '''
                SELECT s.student_id, s.full_name, s.class, 
                       SUM(f.due_amount) as total_due,
                       GROUP_CONCAT(f.fee_name, ', ') as due_fees
                FROM students s
                JOIN fee_assignments fa ON s.student_id = fa.student_id
                JOIN fee_structure f ON fa.fee_id = f.fee_id
                WHERE fa.status = 'Unpaid' OR fa.status = 'Partial'
            '''
            params = []
            
            if class_filter:
                query += " AND s.class = ?"
                params.append(class_filter)
            
            if fee_type:
                query += " AND f.fee_type = ?"
                params.append(fee_type)
            
            query += '''
                GROUP BY s.student_id
                HAVING total_due > 0
                ORDER BY s.class, s.full_name
            '''
            
            defaulters = self.db.fetch_all(query, tuple(params) if params else ())
            
            for defaulter in defaulters:
                self.app.report_tree.insert("", "end", values=(
                    defaulter[0],  # Student ID
                    defaulter[1],  # Student Name
                    defaulter[2],  # Class
                    f"₹{float(defaulter[3]):.2f}",  # Total Due
                    defaulter[4]  # Due Fees
                ))
                total_defaulters += 1
            
            self.app.total_label.config(text=f"Total Defaulters: {total_defaulters}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate fee defaulters report: {str(e)}")
    
    def generate_collection_report(self, start_date, end_date):
        """Generate collection report between two dates"""
        self.app.report_tree.delete(*self.app.report_tree.get_children())
        total_collection = 0
        
        try:
            # Validate date formats
            datetime.strptime(start_date, "%Y-%m-%d")
            datetime.strptime(end_date, "%Y-%m-%d")
            
            payments = self.db.fetch_all('''
                SELECT 
                    strftime('%Y-%m', p.payment_date) as month_year,
                    f.fee_type,
                    COUNT(p.payment_id) as payment_count,
                    SUM(p.amount_paid) as total_collected,
                    SUM(p.discount_amount) as total_discount
                FROM fee_payments p
                JOIN fee_structure f ON p.fee_id = f.fee_id
                WHERE date(p.payment_date) BETWEEN ? AND ?
                AND p.status = 'Paid'
                GROUP BY month_year, f.fee_type
                ORDER BY month_year, f.fee_type
            ''', (start_date, end_date))
            
            for payment in payments:
                self.app.report_tree.insert("", "end", values=(
                    payment[0],  # Month-Year
                    payment[1],  # Fee Type
                    payment[2],  # Payment Count
                    f"₹{float(payment[3]):.2f}",  # Total Collected
                    f"₹{float(payment[4]):.2f}" if payment[4] else "-"  # Total Discount
                ))
                total_collection += float(payment[3])
            
            self.app.total_label.config(text=f"Total Collection: ₹{total_collection:.2f}")
            
        except ValueError:
            messagebox.showerror("Error", "Invalid date format. Please use YYYY-MM-DD")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate collection report: {str(e)}")


class FeeManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("School Fee Management System")
        self.root.geometry("1200x800")
        
        # Initialize database
        self.db = Database()
        
        # Create Report Manager
        self.report_manager = ReportManager(self)
        
        # Create UI elements
        self.create_main_ui()
        
    def create_main_ui(self):
        # Main menu
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Reports menu
        reports_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Reports", menu=reports_menu)
        reports_menu.add_command(label="Daily Collection", command=self.report_manager.show_daily_collection)
        reports_menu.add_command(label="Monthly Collection", command=self.report_manager.show_monthly_collection)
        reports_menu.add_command(label="Payment History", command=self.report_manager.show_payment_history)
        reports_menu.add_command(label="Fee Defaulters", command=self.report_manager.show_fee_defaulters)
        reports_menu.add_command(label="Collection Report", command=self.report_manager.show_collection_report)
        
        # Main frame
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
    
    def clear_frame(self):
        """Clear all widgets from the main frame"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    def create_report_ui(self, report_type):
        """Create common UI elements for reports"""
        self.clear_frame()
        
        # Report controls frame
        controls_frame = ttk.Frame(self.main_frame)
        controls_frame.pack(pady=10, fill=tk.X)
        
        if report_type == "daily":
            ttk.Label(controls_frame, text="Date (YYYY-MM-DD):").pack(side=tk.LEFT, padx=5)
            self.report_date = ttk.Entry(controls_frame)
            self.report_date.pack(side=tk.LEFT, padx=5)
            self.report_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        else:
            ttk.Label(controls_frame, text="Month:").pack(side=tk.LEFT, padx=5)
            self.report_month = ttk.Combobox(controls_frame, values=[f"{i:02d}" for i in range(1, 13)])
            self.report_month.pack(side=tk.LEFT, padx=5)
            self.report_month.set(datetime.now().strftime("%m"))
            
            ttk.Label(controls_frame, text="Year:").pack(side=tk.LEFT, padx=5)
            self.report_year = ttk.Combobox(controls_frame, values=[str(i) for i in range(2020, datetime.now().year + 1)])
            self.report_year.pack(side=tk.LEFT, padx=5)
            self.report_year.set(datetime.now().strftime("%Y"))
        
        generate_btn = ttk.Button(controls_frame, text="Generate Report", 
                                command=lambda: self.report_manager.generate_report(report_type))
        generate_btn.pack(side=tk.LEFT, padx=10)
        
        # Report treeview
        tree_frame = ttk.Frame(self.main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        
        columns = ("Date", "Student Name", "Class", "Fee Type", "Fee Name", "Amount Paid", "Discount", "Original Amount")
        self.report_tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                      yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        for col in columns:
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=120, anchor=tk.CENTER)
        
        scroll_y.config(command=self.report_tree.yview)
        scroll_x.config(command=self.report_tree.xview)
        
        self.report_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Total label
        total_frame = ttk.Frame(self.main_frame)
        total_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(total_frame, text="Total Collection:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT)
        self.total_label = ttk.Label(total_frame, text="₹0.00", font=('Arial', 10, 'bold'))
        self.total_label.pack(side=tk.LEFT, padx=10)
    
    def create_payment_history_ui(self):
        """Create UI for payment history report"""
        self.clear_frame()
        
        # Search controls frame
        controls_frame = ttk.Frame(self.main_frame)
        controls_frame.pack(pady=10, fill=tk.X)
        
        ttk.Label(controls_frame, text="Student ID:").pack(side=tk.LEFT, padx=5)
        self.student_id_entry = ttk.Entry(controls_frame, width=15)
        self.student_id_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(controls_frame, text="OR Student Name:").pack(side=tk.LEFT, padx=5)
        self.student_name_entry = ttk.Entry(controls_frame, width=30)
        self.student_name_entry.pack(side=tk.LEFT, padx=5)
        
        search_btn = ttk.Button(controls_frame, text="Search", command=self.search_payment_history)
        search_btn.pack(side=tk.LEFT, padx=10)
        
        # Report treeview
        tree_frame = ttk.Frame(self.main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        
        columns = ("Payment ID", "Date", "Student Name", "Class", "Fee Type", "Fee Name", 
                  "Amount Paid", "Discount", "Original Amount", "Status", "Payment Method")
        self.report_tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                      yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        for col in columns:
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=100, anchor=tk.CENTER)
        
        scroll_y.config(command=self.report_tree.yview)
        scroll_x.config(command=self.report_tree.xview)
        
        self.report_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Total label
        total_frame = ttk.Frame(self.main_frame)
        total_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(total_frame, text="Total Paid Amount:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT)
        self.total_label = ttk.Label(total_frame, text="₹0.00", font=('Arial', 10, 'bold'))
        self.total_label.pack(side=tk.LEFT, padx=10)
    
    def search_payment_history(self):
        """Search payment history based on student ID or name"""
        student_id = self.student_id_entry.get().strip()
        student_name = self.student_name_entry.get().strip()
        
        if not student_id and not student_name:
            messagebox.showwarning("Warning", "Please enter either Student ID or Student Name")
            return
        
        self.report_manager.generate_payment_history(
            student_id if student_id else None,
            student_name if student_name else None
        )
    
    def create_fee_defaulters_ui(self):
        """Create UI for fee defaulters report"""
        self.clear_frame()
        
        # Filter controls frame
        controls_frame = ttk.Frame(self.main_frame)
        controls_frame.pack(pady=10, fill=tk.X)
        
        ttk.Label(controls_frame, text="Class:").pack(side=tk.LEFT, padx=5)
        self.class_filter = ttk.Combobox(controls_frame, values=["All"] + self.get_classes())
        self.class_filter.pack(side=tk.LEFT, padx=5)
        self.class_filter.set("All")
        
        ttk.Label(controls_frame, text="Fee Type:").pack(side=tk.LEFT, padx=5)
        self.fee_type_filter = ttk.Combobox(controls_frame, values=["All"] + self.get_fee_types())
        self.fee_type_filter.pack(side=tk.LEFT, padx=5)
        self.fee_type_filter.set("All")
        
        search_btn = ttk.Button(controls_frame, text="Search", command=self.search_fee_defaulters)
        search_btn.pack(side=tk.LEFT, padx=10)
        
        # Report treeview
        tree_frame = ttk.Frame(self.main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        
        columns = ("Student ID", "Student Name", "Class", "Total Due", "Due Fees")
        self.report_tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                      yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        for col in columns:
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=120, anchor=tk.CENTER)
        
        scroll_y.config(command=self.report_tree.yview)
        scroll_x.config(command=self.report_tree.xview)
        
        self.report_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Total label
        total_frame = ttk.Frame(self.main_frame)
        total_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(total_frame, text="Total Defaulters:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT)
        self.total_label = ttk.Label(total_frame, text="0", font=('Arial', 10, 'bold'))
        self.total_label.pack(side=tk.LEFT, padx=10)
    
    def search_fee_defaulters(self):
        """Search fee defaulters based on filters"""
        class_filter = self.class_filter.get()
        fee_type = self.fee_type_filter.get()
        
        self.report_manager.generate_fee_defaulters(
            None if class_filter == "All" else class_filter,
            None if fee_type == "All" else fee_type
        )
    
    def create_collection_report_ui(self):
        """Create UI for collection report"""
        self.clear_frame()
        
        # Date range controls frame
        controls_frame = ttk.Frame(self.main_frame)
        controls_frame.pack(pady=10, fill=tk.X)
        
        ttk.Label(controls_frame, text="From Date (YYYY-MM-DD):").pack(side=tk.LEFT, padx=5)
        self.start_date_entry = ttk.Entry(controls_frame)
        self.start_date_entry.pack(side=tk.LEFT, padx=5)
        self.start_date_entry.insert(0, datetime.now().replace(day=1).strftime("%Y-%m-%d"))
        
        ttk.Label(controls_frame, text="To Date (YYYY-MM-DD):").pack(side=tk.LEFT, padx=5)
        self.end_date_entry = ttk.Entry(controls_frame)
        self.end_date_entry.pack(side=tk.LEFT, padx=5)
        self.end_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        generate_btn = ttk.Button(controls_frame, text="Generate Report", 
                                command=self.generate_collection_report)
        generate_btn.pack(side=tk.LEFT, padx=10)
        
        # Report treeview
        tree_frame = ttk.Frame(self.main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scroll_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        
        columns = ("Month-Year", "Fee Type", "Payment Count", "Total Collected", "Total Discount")
        self.report_tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                      yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        for col in columns:
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=120, anchor=tk.CENTER)
        
        scroll_y.config(command=self.report_tree.yview)
        scroll_x.config(command=self.report_tree.xview)
        
        self.report_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Total label
        total_frame = ttk.Frame(self.main_frame)
        total_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(total_frame, text="Total Collection:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT)
        self.total_label = ttk.Label(total_frame, text="₹0.00", font=('Arial', 10, 'bold'))
        self.total_label.pack(side=tk.LEFT, padx=10)
    
    def generate_collection_report(self):
        """Generate collection report based on date range"""
        start_date = self.start_date_entry.get().strip()
        end_date = self.end_date_entry.get().strip()
        
        if not start_date or not end_date:
            messagebox.showwarning("Warning", "Please enter both start and end dates")
            return
        
        self.report_manager.generate_collection_report(start_date, end_date)
    
    def get_classes(self):
        """Get list of all classes from database"""
        try:
            classes = self.db.fetch_all("SELECT DISTINCT class FROM students ORDER BY class")
            return [cls[0] for cls in classes]
        except:
            return []
    
    def get_fee_types(self):
        """Get list of all fee types from database"""
        try:
            fee_types = self.db.fetch_all("SELECT DISTINCT fee_type FROM fee_structure ORDER BY fee_type")
            return [ft[0] for ft in fee_types]
        except:
            return []


class Database:
    """Mock database class - you would replace this with your actual database class"""
    def fetch_all(self, query, params=None):
        """Mock fetch_all method - in real code this would connect to your database"""
        # This would return actual data from your database
        return []

if __name__ == "__main__":
    root = tk.Tk()
    app = FeeManagementSystem(root)
    root.mainloop()