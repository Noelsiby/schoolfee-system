import tkinter as tk
from tkinter import ttk, messagebox
from modules.database import Database
from modules.student_manager import StudentManager
from modules.fee_manager import FeeManager
from modules.bus_manager import BusManager
from modules.report_manager import ReportManager

class SchoolFeeSystemGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("School Fee Management System")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)  # Set minimum window size
        self.center_window()
        
        try:
            # Initialize database first
            self.db = Database("school_fee_system.db")
            self.db.initialize_database()  # Ensure tables exist
            
            # Configure styles
            self.configure_styles()
            
            # Create main container frame
            self.main_frame = ttk.Frame(self.root)
            self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Initialize managers with proper references
            self.managers = {
                'student': StudentManager(self),
                'fee': FeeManager(self),
                'bus': BusManager(self),
                'report': ReportManager(self)
            }
            
            # Create menu and show dashboard
            self.create_menu()
            self.create_status_bar()
            self.show_dashboard()
            
        except Exception as e:
            self.show_fatal_error(f"Application initialization failed: {str(e)}")

    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'+{x}+{y}')

    def configure_styles(self):
        """Configure application-wide styles"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Base styles
        self.style.configure('.', font=('Arial', 10))
        self.style.configure('TFrame', background='#f0f0f0')
        self.style.configure('TLabel', background='#f0f0f0')
        self.style.configure('TButton', padding=5)
        
        # Custom styles
        self.style.configure('Header.TLabel', 
                           font=('Arial', 12, 'bold'),
                           foreground='#333333')
        self.style.configure('Card.TFrame', 
                           relief=tk.RIDGE, 
                           borderwidth=2,
                           padding=10)
        self.style.configure('Error.TLabel',
                           foreground='red',
                           font=('Arial', 10, 'bold'))
        self.style.configure('Status.TFrame',
                           background='#e0e0e0',
                           relief=tk.SUNKEN)

    def create_menu(self):
        """Create the main menu bar"""
        menubar = tk.Menu(self.root)
        
        # Student menu
        student_menu = tk.Menu(menubar, tearoff=0)
        student_menu.add_command(label="Add Student", command=lambda: self.managers['student'].show_add_student())
        student_menu.add_command(label="View Students", command=lambda: self.managers['student'].show_view_students())
        student_menu.add_command(label="Class/Section View", command=lambda: self.managers['student'].show_class_section_view())
        menubar.add_cascade(label="Students", menu=student_menu)
        
        # Fees menu
        fee_menu = tk.Menu(menubar, tearoff=0)
        fee_menu.add_command(label="Fee Structure", command=lambda: self.managers['fee'].show_fee_structure())
        fee_menu.add_command(label="Collect Fees", command=lambda: self.managers['fee'].show_collect_fees())
        fee_menu.add_command(label="Daily Collection", command=lambda: self.managers['report'].show_daily_collection())
        fee_menu.add_command(label="Monthly Collection", command=lambda: self.managers['report'].show_monthly_collection())
        menubar.add_cascade(label="Fees", menu=fee_menu)
        
        # Bus menu
        bus_menu = tk.Menu(menubar, tearoff=0)
        bus_menu.add_command(label="Manage Routes", command=lambda: self.managers['bus'].show_bus_routes())
        bus_menu.add_command(label="Bus Students", command=lambda: self.managers['bus'].show_bus_students())
        menubar.add_cascade(label="Bus", menu=bus_menu)
        
        # Reports menu
        report_menu = tk.Menu(menubar, tearoff=0)
        report_menu.add_command(label="Payment History", command=lambda: self.managers['report'].show_payment_history())
        report_menu.add_command(label="Fee Defaulters", command=lambda: self.managers['report'].show_fee_defaulters())
        report_menu.add_command(label="Collection Report", command=lambda: self.managers['report'].show_collection_report())
        menubar.add_cascade(label="Reports", menu=report_menu)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)
        
        self.root.config(menu=menubar)

    def create_status_bar(self):
        """Create a status bar at the bottom of the window"""
        self.status_frame = ttk.Frame(self.root, style='Status.TFrame', height=20)
        self.status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = ttk.Label(self.status_frame, text="Ready", background='#e0e0e0')
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        # Add timestamp or other status info if needed
        self.update_status("Application started successfully")

    def update_status(self, message):
        """Update the status bar message"""
        self.status_label.config(text=message)

    def clear_frame(self):
        """Clear all widgets from main frame"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        """Show the main dashboard with summary information"""
        try:
            self.clear_frame()
            
            # Dashboard header
            ttk.Label(self.main_frame, 
                     text="Dashboard Overview", 
                     style='Header.TLabel',
                     font=('Arial', 16, 'bold')).pack(pady=(0, 10), anchor=tk.W)
            
            # Summary cards frame
            summary_frame = ttk.Frame(self.main_frame)
            summary_frame.pack(fill=tk.X, pady=(0, 20))
            
            try:
                # Sample data - replace with actual database call
                data = {
                    'active_students': 150,
                    'total_collection': 1250000,
                    'pending_fees': 25,
                    'monthly_pending': 125000,
                    'bus_students': 75
                }
                
                # Create summary cards - fixed the syntax error here
                cards = [
                    ("Active Students", str(data.get('active_students', 0)), "#2c3e50"),
                    ("Total Collected", f"₹{data.get('total_collection', 0):,.2f}", "#27ae60"),
                    ("Pending Fees", f"{data.get('pending_fees', 0)} students", "#e74c3c"),
                    ("Bus Students", str(data.get('bus_students', 0)), "#3498db")
                ]
                
                for i, (title, value, color) in enumerate(cards):
                    card = ttk.Frame(summary_frame, style='Card.TFrame')
                    card.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")
                    
                    ttk.Label(card, 
                             text=title, 
                             style='Header.TLabel', 
                             foreground=color).pack()
                    ttk.Label(card, 
                             text=value, 
                             font=('Arial', 24), 
                             foreground=color).pack(pady=(5, 0))
                
                # Configure grid weights
                for i in range(2):
                    summary_frame.grid_columnconfigure(i, weight=1)
                
            except Exception as e:
                self.show_error_message(f"Failed to load dashboard data: {str(e)}")
            
            # Recent payments frame
            recent_frame = ttk.LabelFrame(self.main_frame, 
                                        text="Recent Payments (Last 10)",
                                        padding=10)
            recent_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
            
            # Treeview with scrollbar
            tree_container = ttk.Frame(recent_frame)
            tree_container.pack(fill=tk.BOTH, expand=True)
            
            tree_scroll = ttk.Scrollbar(tree_container)
            tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
            
            recent_tree = ttk.Treeview(tree_container, 
                                     columns=("Date", "Student", "Class", "Fee", "Amount"),
                                     show="headings",
                                     yscrollcommand=tree_scroll.set,
                                     height=8)
            
            tree_scroll.config(command=recent_tree.yview)
            recent_tree.pack(fill=tk.BOTH, expand=True)
            
            # Configure columns
            columns = [
                ("Date", 100),
                ("Student", 150),
                ("Class", 80),
                ("Fee", 150),
                ("Amount", 100)
            ]
            
            for col, width in columns:
                recent_tree.heading(col, text=col)
                recent_tree.column(col, width=width, anchor=tk.CENTER if col == "Amount" else tk.W)
            
            # Sample data - replace with actual database call
            payments = [
                ("2023-06-15", "John Doe", "5A", "Term 1", "₹12,500"),
                ("2023-06-14", "Jane Smith", "6B", "Term 1", "₹12,500"),
                ("2023-06-13", "Mike Johnson", "7A", "Term 1", "₹12,500"),
                ("2023-06-12", "Sarah Williams", "8B", "Term 1", "₹12,500"),
                ("2023-06-11", "David Brown", "9A", "Term 1", "₹12,500")
            ]
            
            for payment in payments:
                recent_tree.insert("", tk.END, values=payment)
            
            recent_tree.bind("<Double-1>", lambda e: self.show_payment_details(recent_tree))
            
            self.update_status("Dashboard loaded successfully")
            
        except Exception as e:
            self.show_error_message(f"Failed to load dashboard: {str(e)}")
            self.update_status("Dashboard loading failed")

    def show_payment_details(self, tree):
        """Show details of selected payment"""
        selected = tree.focus()
        if selected:
            values = tree.item(selected, 'values')
            if values and len(values) > 0:
                # Here you would call the actual payment detail view
                messagebox.showinfo("Payment Details", 
                                   f"Date: {values[0]}\nStudent: {values[1]}\nClass: {values[2]}\nFee: {values[3]}\nAmount: {values[4]}")

    def show_about(self):
        """Show about dialog"""
        about_window = tk.Toplevel(self.root)
        about_window.title("About")
        about_window.geometry("400x300")
        about_window.resizable(False, False)
        
        ttk.Label(about_window, 
                 text="School Fee Management System\n\nVersion 1.0\n\n© 2023",
                 font=('Arial', 11),
                 justify=tk.CENTER).pack(pady=20)
        
        ttk.Button(about_window, 
                  text="Close", 
                  command=about_window.destroy).pack(pady=10)

    def show_error_message(self, message):
        """Show error message to user"""
        messagebox.showerror("Error", message)
        self.update_status(f"Error: {message}")

    def show_fatal_error(self, message):
        """Show fatal error message and exit"""
        messagebox.showerror("Fatal Error", message)
        self.root.destroy()

if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = SchoolFeeSystemGUI(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Fatal Error", f"Application failed to start: {str(e)}")