import sqlite3
from datetime import datetime, timedelta

class Database:
    def __init__(self, db_name="school_fee_system.db"):
        self.db_name = db_name
        self.initialize_database()

    def initialize_database(self):
        """Initialize database tables with all enhancements"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Students table with all needed fields
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                admission_number TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                father_name TEXT,
                mother_name TEXT,
                gender TEXT,
                class TEXT NOT NULL,
                section TEXT NOT NULL,
                dob TEXT,
                contact_number TEXT,
                address TEXT,
                bus_route TEXT DEFAULT 'None',
                needs_tuition INTEGER DEFAULT 0,
                status TEXT DEFAULT 'Active',
                admission_date TEXT DEFAULT CURRENT_DATE
            )''')
            
            # Add indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_students_class ON students(class)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_students_section ON students(section)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_students_status ON students(status)')
            
            # Fee structure table
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS fee_structure (
                fee_id INTEGER PRIMARY KEY AUTOINCREMENT,
                fee_type TEXT NOT NULL,  -- School, Bus, Tuition, etc.
                class TEXT NOT NULL,      -- Class this applies to (or 'All')
                section TEXT NOT NULL,     -- Section this applies to (or 'All')
                fee_name TEXT NOT NULL,
                amount REAL NOT NULL,
                due_day INTEGER NOT NULL,  -- Day of month when due
                late_fee_amount REAL DEFAULT 0,
                late_fee_grace_days INTEGER DEFAULT 0,
                discount_type TEXT,       -- Percentage or Fixed
                discount_value REAL DEFAULT 0,
                frequency TEXT NOT NULL,  -- Monthly, Quarterly, Yearly
                status TEXT DEFAULT 'Active'
            )''')
            
            # Fee payments table
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS fee_payments (
                payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                receipt_number TEXT NOT NULL UNIQUE,
                student_id INTEGER NOT NULL,
                fee_id INTEGER NOT NULL,
                month TEXT NOT NULL,       -- YYYY-MM format
                amount_paid REAL NOT NULL,
                original_amount REAL NOT NULL,
                discount_amount REAL DEFAULT 0,
                late_fee_amount REAL DEFAULT 0,
                payment_date TEXT NOT NULL,
                payment_mode TEXT NOT NULL, -- Cash, Check, Card, Online
                received_by TEXT NOT NULL,
                remarks TEXT,
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
                FOREIGN KEY (fee_id) REFERENCES fee_structure(fee_id) ON DELETE CASCADE
            )''')
            
            # Pending fees table
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS pending_fees (
                pending_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                fee_id INTEGER NOT NULL,
                month TEXT NOT NULL,       -- YYYY-MM format
                original_amount REAL NOT NULL,
                due_date TEXT NOT NULL,
                status TEXT DEFAULT 'Pending', -- Pending, Overdue
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
                FOREIGN KEY (fee_id) REFERENCES fee_structure(fee_id) ON DELETE CASCADE
            )''')
            
            # Bus routes table
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS bus_routes (
                route_id INTEGER PRIMARY KEY AUTOINCREMENT,
                route_name TEXT NOT NULL UNIQUE,
                route_from TEXT NOT NULL,
                route_to TEXT NOT NULL,
                base_fee REAL NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'Active'
            )''')
            
            # Tuition fee structure table
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS tuition_fee_structure (
                tuition_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject TEXT NOT NULL,
                fee_amount REAL NOT NULL,
                frequency TEXT NOT NULL,
                discount_type TEXT,
                discount_value REAL,
                status TEXT DEFAULT 'Active',
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
            )''')
            
            # Student bus assignment table
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS student_bus_assignment (
                assignment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                route_id INTEGER NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT,
                status TEXT DEFAULT 'Active',
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
                FOREIGN KEY (route_id) REFERENCES bus_routes(route_id) ON DELETE CASCADE
            )''')
            
            # Create indexes for better performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_fee_payments_student_id ON fee_payments(student_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_fee_payments_month ON fee_payments(month)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_pending_fees_student_id ON pending_fees(student_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_pending_fees_status ON pending_fees(status)')
            
            # Insert default data if not exists
            self.insert_default_data(cursor)
            
            conn.commit()
        except sqlite3.Error as e:
            print(f"Database initialization error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def insert_default_data(self, cursor):
        """Insert default fee structures and routes if they don't exist"""
        try:
            # School fees with proper structure
            cursor.executemany('''
            INSERT OR IGNORE INTO fee_structure 
            (fee_type, class, section, fee_name, amount, due_day, late_fee_amount, 
             late_fee_grace_days, discount_type, discount_value, frequency)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', [
                ('School', '1', 'All', 'Monthly School Fee', 1000, 10, 100, 5, 'Percentage', 5, 'Monthly'),
                ('School', '2', 'All', 'Monthly School Fee', 1200, 10, 120, 5, 'Percentage', 10, 'Monthly'),
                ('School', '3', 'All', 'Monthly School Fee', 1400, 10, 140, 5, 'Percentage', 15, 'Monthly'),
                ('School', '1', 'All', 'Quarterly School Fee', 2800, 10, 280, 5, 'Percentage', 10, 'Quarterly'),
                ('School', '2', 'All', 'Quarterly School Fee', 3400, 10, 340, 5, 'Percentage', 15, 'Quarterly'),
                ('School', '3', 'All', 'Quarterly School Fee', 4000, 10, 400, 5, 'Percentage', 20, 'Quarterly'),
                ('Tuition', '1', 'All', 'Monthly Tuition Fee', 500, 10, 50, 5, 'Fixed', 50, 'Monthly'),
                ('Tuition', '2', 'All', 'Monthly Tuition Fee', 600, 10, 60, 5, 'Fixed', 60, 'Monthly'),
                ('Tuition', '3', 'All', 'Monthly Tuition Fee', 700, 10, 70, 5, 'Fixed', 70, 'Monthly'),
                ('Bus', 'All', 'All', 'Route A Monthly Bus Fee', 300, 10, 30, 5, 'None', 0, 'Monthly'),
                ('Bus', 'All', 'All', 'Route B Monthly Bus Fee', 400, 10, 40, 5, 'None', 0, 'Monthly'),
                ('Bus', 'All', 'All', 'Route C Monthly Bus Fee', 500, 10, 50, 5, 'None', 0, 'Monthly')
            ])
            
            # Insert default bus routes
            cursor.executemany('''
            INSERT OR IGNORE INTO bus_routes 
            (route_name, route_from, route_to, base_fee)
            VALUES (?, ?, ?, ?)
            ''', [
                ('Route A', 'Main Stop', 'School', 300),
                ('Route B', 'North Stop', 'School', 400),
                ('Route C', 'South Stop', 'School', 500)
            ])
        except sqlite3.Error as e:
            print(f"Error inserting default data: {e}")
            raise

    # Transaction support methods
    def begin_transaction(self):
        """Begin a database transaction"""
        conn = sqlite3.connect(self.db_name)
        conn.execute("BEGIN TRANSACTION")
        conn.close()
    
    def commit_transaction(self):
        """Commit the current transaction"""
        conn = sqlite3.connect(self.db_name)
        conn.execute("COMMIT")
        conn.close()
    
    def rollback_transaction(self):
        """Rollback the current transaction"""
        conn = sqlite3.connect(self.db_name)
        conn.execute("ROLLBACK")
        conn.close()

    # Core database methods
    def execute_query(self, query, params=()):
        """Execute a query that doesn't return results"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.rowcount
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            if conn:
                conn.rollback()
            raise
        finally:
            if conn:
                conn.close()
    
    def fetch_all(self, query, params=()):
        """Execute a query and return all results"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return []
        finally:
            if conn:
                conn.close()
    
    def fetch_one(self, query, params=()):
        """Execute a query and return first result"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchone()
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return None
        finally:
            if conn:
                conn.close()

    # Dashboard methods
    def get_dashboard_summary(self):
        """Get comprehensive summary data for dashboard"""
        try:
            summary = {
                'active_students': self.get_active_student_count(),
                'total_collection': self.get_total_collection(),
                'pending_fees': self.get_pending_fees_count(),
                'overdue_fees': self.get_overdue_fees_count(),
                'bus_students': self.get_bus_students_count(),
                'tuition_students': self.get_tuition_students_count(),
                'defaulters': self.get_fee_defaulters_count(),
                'monthly_collection': self.get_monthly_collection(),
                'monthly_pending': self.get_monthly_pending_amount()
            }
        
            # Convert all numeric values to proper types
            for key in summary:
                if isinstance(summary[key], (int, float)):
                    summary[key] = float(summary[key])
                
            return summary
        except Exception as e:
            print(f"Error getting dashboard summary: {e}")
            return {
                'active_students': 0,
                'total_collection': 0.0,
                'pending_fees': 0,
                'overdue_fees': 0,
                'bus_students': 0,
                'tuition_students': 0,
                'defaulters': 0,
                'monthly_collection': 0.0,
                'monthly_pending': 0.0
            }
    
    def get_active_student_count(self):
        """Count all active students"""
        result = self.fetch_one("SELECT COUNT(*) FROM students WHERE status='Active'")
        return result[0] if result else 0
    
    def get_total_collection(self):
        """Get total fees collected"""
        result = self.fetch_one("SELECT SUM(amount_paid) FROM fee_payments")
        return float(result[0]) if result and result[0] else 0.0
    
    def get_monthly_collection(self):
        """Get total fees collected for current month"""
        current_month = datetime.now().strftime("%Y-%m")
        result = self.fetch_one('''
            SELECT SUM(amount_paid) 
            FROM fee_payments 
            WHERE substr(month, 1, 7) = ?
        ''', (current_month,))
        return float(result[0]) if result and result[0] else 0.0
    
    def get_monthly_pending_amount(self):
        """Get total pending fees amount for current month"""
        current_month = datetime.now().strftime("%Y-%m")
        result = self.fetch_one('''
            SELECT SUM(pf.original_amount) 
            FROM pending_fees pf
            JOIN students s ON pf.student_id = s.student_id
            WHERE pf.month = ? AND pf.status = 'Pending' AND s.status = 'Active'
        ''', (current_month,))
        return float(result[0]) if result and result[0] else 0.0
    
    def get_pending_fees_count(self):
        """Count students with pending fees for current month"""
        current_month = datetime.now().strftime("%Y-%m")
        result = self.fetch_one('''
            SELECT COUNT(DISTINCT pf.student_id)
            FROM pending_fees pf
            JOIN students s ON pf.student_id = s.student_id
            WHERE pf.month = ? AND pf.status = 'Pending' AND s.status = 'Active'
        ''', (current_month,))
        return result[0] if result else 0
    
    def get_overdue_fees_count(self):
        """Count students with overdue fees"""
        current_date = datetime.now().strftime("%Y-%m-%d")
        result = self.fetch_one('''
            SELECT COUNT(DISTINCT pf.student_id)
            FROM pending_fees pf
            JOIN students s ON pf.student_id = s.student_id
            WHERE pf.status = 'Overdue' AND s.status = 'Active' AND pf.due_date < ?
        ''', (current_date,))
        return result[0] if result else 0
    
    def get_bus_students_count(self):
        """Count students using bus service"""
        result = self.fetch_one('''
            SELECT COUNT(*) 
            FROM student_bus_assignment 
            WHERE status='Active'
        ''')
        return result[0] if result else 0
    
    def get_tuition_students_count(self):
        """Count students using tuition service"""
        result = self.fetch_one('''
            SELECT COUNT(*) 
            FROM students 
            WHERE needs_tuition='Yes' AND status='Active'
        ''')
        return result[0] if result else 0
    
    def get_fee_defaulters_count(self):
        """Count students who haven't paid fees for current month"""
        current_month = datetime.now().strftime("%Y-%m")
        result = self.fetch_one('''
            SELECT COUNT(*) FROM students s
            WHERE s.status='Active' AND NOT EXISTS (
                SELECT 1 FROM fee_payments p
                WHERE p.student_id = s.student_id 
                AND substr(p.month, 1, 7) = ?
            )
        ''', (current_month,))
        return result[0] if result else 0
    
    def get_recent_payments(self, limit=10):
        """Get recent fee payments with more details"""
        return self.fetch_all('''
            SELECT 
                p.receipt_number,
                p.payment_date, 
                s.full_name, 
                s.class, 
                s.section,
                f.fee_name, 
                p.amount_paid,
                p.payment_mode,
                p.received_by
            FROM fee_payments p
            JOIN students s ON p.student_id = s.student_id
            JOIN fee_structure f ON p.fee_id = f.fee_id
            ORDER BY p.payment_date DESC 
            LIMIT ?
        ''', (limit,))
    
    # Student-related methods
    def get_students_by_class_section(self, class_name, section):
        """Get all students in specific class and section with fee status"""
        current_month = datetime.now().strftime("%Y-%m")
        return self.fetch_all('''
            SELECT 
                s.student_id, 
                s.admission_number, 
                s.full_name, 
                s.class, 
                s.section, 
                s.needs_bus, 
                s.needs_tuition, 
                s.status,
                CASE WHEN EXISTS (
                    SELECT 1 FROM pending_fees pf 
                    WHERE pf.student_id = s.student_id 
                    AND pf.month = ?
                    AND pf.status = 'Pending'
                ) THEN 1 ELSE 0 END as has_pending_fees
            FROM students s 
            WHERE s.class = ? AND s.section = ? AND s.status = 'Active'
            ORDER BY s.full_name
        ''', (current_month, class_name, section))
    
    def get_student_details(self, student_id):
        """Get complete student details"""
        return self.fetch_one('''
            SELECT * FROM students 
            WHERE student_id = ?
        ''', (student_id,))
    
    def get_student_fee_status(self, student_id, month=None):
        """Get comprehensive fee payment status for a student"""
        if month is None:
            month = datetime.now().strftime("%Y-%m")
            
        return self.fetch_all('''
            SELECT 
                f.fee_id,
                f.fee_type, 
                f.fee_name, 
                f.amount as original_amount,
                COALESCE(pf.status, 'Paid') as status,
                COALESCE(pf.due_date, 'N/A') as due_date,
                CASE 
                    WHEN p.payment_id IS NOT NULL THEN 'Paid'
                    WHEN pf.status = 'Overdue' THEN 'Overdue'
                    WHEN pf.status = 'Pending' THEN 'Pending'
                    ELSE 'Not Applicable'
                END as payment_status,
                COALESCE(p.amount_paid, 0) as amount_paid,
                COALESCE(p.discount_amount, 0) as discount_amount,
                COALESCE(p.late_fee_amount, 0) as late_fee_amount,
                COALESCE(p.payment_date, 'N/A') as payment_date,
                COALESCE(p.payment_mode, 'N/A') as payment_mode,
                COALESCE(p.receipt_number, 'N/A') as receipt_number
            FROM fee_structure f
            LEFT JOIN fee_payments p ON 
                f.fee_id = p.fee_id AND 
                p.student_id = ? AND 
                p.month = ?
            LEFT JOIN pending_fees pf ON
                f.fee_id = pf.fee_id AND
                pf.student_id = ? AND
                pf.month = ?
            WHERE 
                (f.class = (SELECT class FROM students WHERE student_id = ?) OR f.class = 'All') AND
                (
                    (f.fee_type = 'Bus' AND (SELECT needs_bus FROM students WHERE student_id = ?) = 'Yes') OR
                    (f.fee_type = 'Tuition' AND (SELECT needs_tuition FROM students WHERE student_id = ?) = 'Yes') OR
                    f.fee_type = 'School'
                ) AND
                f.status = 'Active'
            ORDER BY f.fee_type, f.fee_name
        ''', (student_id, month, student_id, month, student_id, student_id, student_id))
    
    # Fee-related methods
    def get_fee_structure(self, fee_type=None, class_name=None, section=None):
        """Get fee structure with optional filters"""
        query = '''
            SELECT 
                fs.*,
                (SELECT COUNT(DISTINCT student_id) 
                 FROM pending_fees 
                 WHERE fee_id = fs.fee_id 
                 AND status = 'Pending') as pending_count
            FROM fee_structure fs
            WHERE fs.status = 'Active'
        '''
        params = []
        
        if fee_type:
            query += " AND fs.fee_type = ?"
            params.append(fee_type)
        
        if class_name:
            query += " AND (fs.class = ? OR fs.class = 'All')"
            params.append(class_name)
            
        if section:
            query += " AND (fs.section = ? OR fs.section = 'All')"
            params.append(section)
            
        query += " ORDER BY fs.class, fs.section, fs.fee_type, fs.fee_name"
        
        return self.fetch_all(query, params)
    
    def generate_receipt_number(self):
        """Generate a unique receipt number"""
        prefix = "REC" + datetime.now().strftime("%Y%m")
        last_num = self.fetch_one('''
            SELECT receipt_number 
            FROM fee_payments 
            WHERE receipt_number LIKE ? 
            ORDER BY receipt_number DESC 
            LIMIT 1
        ''', (prefix + '%',))
        
        if last_num:
            last_num = last_num[0]
            try:
                seq = int(last_num.replace(prefix, '')) + 1
            except ValueError:
                seq = 1
        else:
            seq = 1
            
        return f"{prefix}{seq:04d}"
    
    def record_fee_payment(self, student_id, fee_id, month, amount_paid, 
                         original_amount, discount_amount, late_fee_amount,
                         payment_mode, received_by, remarks=None):
        """
        Record a new fee payment and update pending fees
        Returns receipt number
        """
        receipt_number = self.generate_receipt_number()
        
        try:
            self.begin_transaction()
            
            # Record the payment
            self.execute_query('''
                INSERT INTO fee_payments (
                    receipt_number, student_id, fee_id, month, amount_paid, 
                    original_amount, discount_amount, late_fee_amount,
                    payment_date, payment_mode, received_by, remarks
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), ?, ?, ?)
            ''', (receipt_number, student_id, fee_id, month, amount_paid, 
                 original_amount, discount_amount, late_fee_amount,
                 payment_mode, received_by, remarks))
            
            # Update pending fees status
            self.execute_query('''
                DELETE FROM pending_fees
                WHERE student_id = ? AND fee_id = ? AND month = ?
            ''', (student_id, fee_id, month))
            
            self.commit_transaction()
            return receipt_number
        except Exception as e:
            self.rollback_transaction()
            print(f"Error recording fee payment: {e}")
            raise
    
    def generate_monthly_fees(self):
        """
        Generate pending fees records for all active students for the current month
        Returns count of fees generated
        """
        current_month = datetime.now().strftime("%Y-%m")
        current_date = datetime.now().strftime("%Y-%m-%d")
        
        try:
            self.begin_transaction()
            
            # Get all applicable fees for active students
            student_fees = self.fetch_all('''
                SELECT 
                    s.student_id,
                    f.fee_id,
                    f.amount as original_amount,
                    date(?, '+' || f.due_day || ' days') as due_date
                FROM students s
                JOIN fee_structure f ON 
                    (f.class = s.class OR f.class = 'All') AND
                    (
                        (f.fee_type = 'Bus' AND s.needs_bus = 'Yes') OR
                        (f.fee_type = 'Tuition' AND s.needs_tuition = 'Yes') OR
                        f.fee_type = 'School'
                    )
                WHERE s.status = 'Active' 
                AND f.status = 'Active'
                AND NOT EXISTS (
                    SELECT 1 FROM fee_payments p
                    WHERE p.student_id = s.student_id
                    AND p.fee_id = f.fee_id
                    AND p.month = ?
                )
                AND NOT EXISTS (
                    SELECT 1 FROM pending_fees pf
                    WHERE pf.student_id = s.student_id
                    AND pf.fee_id = f.fee_id
                    AND pf.month = ?
                )
            ''', (current_month, current_month, current_month))
            
            # Insert pending fees records
            count = 0
            for fee in student_fees:
                self.execute_query('''
                    INSERT INTO pending_fees (
                        student_id, fee_id, month, original_amount, due_date
                    ) VALUES (?, ?, ?, ?, ?)
                ''', (fee[0], fee[1], current_month, fee[2], fee[3]))
                count += 1
                
            self.commit_transaction()
            return count
        except Exception as e:
            self.rollback_transaction()
            print(f"Error generating monthly fees: {e}")
            raise
    
    def get_student_pending_fees(self, student_id, month=None):
        """Get all pending fees for a student"""
        if month is None:
            month = datetime.now().strftime("%Y-%m")
            
        return self.fetch_all('''
            SELECT 
                pf.pending_id,
                f.fee_type,
                f.fee_name,
                pf.original_amount,
                pf.due_date,
                pf.status,
                CASE 
                    WHEN date(pf.due_date) < date('now') 
                    THEN round(julianday('now') - julianday(pf.due_date))
                    ELSE 0 
                END as days_overdue,
                f.late_fee_amount
            FROM pending_fees pf
            JOIN fee_structure f ON pf.fee_id = f.fee_id
            WHERE pf.student_id = ? AND pf.month = ?
            ORDER BY pf.due_date
        ''', (student_id, month))
    
    def get_overdue_fees(self):
        """Get all overdue fees across all students"""
        current_date = datetime.now().strftime("%Y-%m-%d")
        return self.fetch_all('''
            SELECT 
                pf.pending_id,
                s.student_id,
                s.full_name,
                s.class,
                s.section,
                f.fee_type,
                f.fee_name,
                pf.original_amount,
                pf.due_date,
                round(julianday(?) - julianday(pf.due_date)) as days_overdue,
                f.late_fee_amount
            FROM pending_fees pf
            JOIN students s ON pf.student_id = s.student_id
            JOIN fee_structure f ON pf.fee_id = f.fee_id
            WHERE pf.status = 'Pending' 
            AND date(pf.due_date) < date(?)
            AND s.status = 'Active'
            ORDER BY pf.due_date
        ''', (current_date, current_date))
    
    # Bus-related methods
    def get_bus_routes(self):
        """Get all active bus routes with student counts"""
        return self.fetch_all('''
            SELECT 
                br.*,
                (SELECT COUNT(*) 
                 FROM student_bus_assignment sba 
                 WHERE sba.route_id = br.route_id 
                 AND sba.status = 'Active') as student_count
            FROM bus_routes br
            WHERE br.status = 'Active'
            ORDER BY br.route_name
        ''')
    
    def get_bus_students(self, route_id=None):
        """Get students using bus service with fee payment status"""
        current_month = datetime.now().strftime("%Y-%m")
        query = '''
            SELECT 
                s.student_id, 
                s.admission_number, 
                s.full_name, 
                s.class, 
                s.section,
                br.route_name, 
                br.route_from, 
                br.route_to, 
                br.base_fee,
                CASE WHEN EXISTS (
                    SELECT 1 FROM fee_payments fp
                    JOIN fee_structure fs ON fp.fee_id = fs.fee_id
                    WHERE fp.student_id = s.student_id
                    AND fs.fee_type = 'Bus'
                    AND fp.month = ?
                ) THEN 'Paid' ELSE 'Pending' END as payment_status
            FROM students s
            JOIN student_bus_assignment sba ON s.student_id = sba.student_id
            JOIN bus_routes br ON sba.route_id = br.route_id
            WHERE sba.status = 'Active' 
            AND s.status = 'Active'
        '''
        params = [current_month]
        
        if route_id:
            query += " AND br.route_id = ?"
            params.append(route_id)
            
        query += " ORDER BY s.class, s.section, s.full_name"
        
        return self.fetch_all(query, params)
    
    def assign_student_to_bus(self, student_id, route_id):
        """Assign a student to a bus route"""
        try:
            # First deactivate any existing assignment
            self.execute_query('''
                UPDATE student_bus_assignment
                SET status = 'Inactive', end_date = date('now')
                WHERE student_id = ? AND status = 'Active'
            ''', (student_id,))
            
            # Create new assignment
            self.execute_query('''
                INSERT INTO student_bus_assignment (
                    student_id, route_id, start_date
                ) VALUES (?, ?, date('now'))
            ''', (student_id, route_id))
            
            # Update student needs_bus flag
            self.execute_query('''
                UPDATE students
                SET needs_bus = 'Yes'
                WHERE student_id = ?
            ''', (student_id,))
            
            return True
        except Exception as e:
            print(f"Error assigning student to bus: {e}")
            return False
    
    # Reporting methods
    def get_fee_collection_report(self, start_date, end_date):
        """Generate fee collection report for a date range"""
        return self.fetch_all('''
            SELECT 
                strftime('%Y-%m', p.payment_date) as month,
                f.fee_type,
                s.class,
                s.section,
                COUNT(*) as payment_count,
                SUM(p.amount_paid) as total_collected
            FROM fee_payments p
            JOIN students s ON p.student_id = s.student_id
            JOIN fee_structure f ON p.fee_id = f.fee_id
            WHERE date(p.payment_date) BETWEEN date(?) AND date(?)
            GROUP BY strftime('%Y-%m', p.payment_date), f.fee_type, s.class, s.section
            ORDER BY month, f.fee_type, s.class, s.section
        ''', (start_date, end_date))
    
    def get_fee_defaulters_report(self, month=None):
        """Generate report of students with pending fees"""
        if month is None:
            month = datetime.now().strftime("%Y-%m")
            
        return self.fetch_all('''
            SELECT 
                s.student_id,
                s.admission_number,
                s.full_name,
                s.class,
                s.section,
                COUNT(pf.pending_id) as pending_fees_count,
                SUM(pf.original_amount) as total_pending_amount
            FROM students s
            JOIN pending_fees pf ON s.student_id = pf.student_id
            WHERE pf.month = ?
            AND pf.status = 'Pending'
            AND s.status = 'Active'
            GROUP BY s.student_id, s.admission_number, s.full_name, s.class, s.section
            ORDER BY s.class, s.section, s.full_name
        ''', (month,))

    def get_pending_fees(self, month=None):
        """Get all pending fees (for all students)"""
        if month is None:
            month = datetime.now().strftime("%Y-%m")
        
        return self.fetch_all('''
            SELECT 
                pf.pending_id,
                s.student_id,
                s.full_name,
                s.class,
                s.section,
                f.fee_type,
                f.fee_name,
                pf.original_amount,
                pf.due_date,
                pf.status
            FROM pending_fees pf
            JOIN students s ON pf.student_id = s.student_id
            JOIN fee_structure f ON pf.fee_id = f.fee_id
            WHERE pf.month = ? AND pf.status = 'Pending' AND s.status = 'Active'
            ORDER BY s.class, s.section, s.full_name
        ''', (month,))