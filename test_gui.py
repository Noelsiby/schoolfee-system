import unittest
from tkinter import Tk
from modules.fee_manager import FeeManager
from modules.database import Database

class TestFeeManager(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Tk()
        cls.root.withdraw()  # Hide the main window
        cls.db = Database(":memory:")
        cls.fee_manager = FeeManager(cls.root)
        cls.fee_manager.db = cls.db
        
    def test_student_loading(self):
        """Test that students load correctly"""
        # Add test data
        self.db.execute_query(
            "INSERT INTO students (admission_number, full_name, class, section) "
            "VALUES (?, ?, ?, ?)",
            ("TEST001", "Test Student", "Class 1", "A")
        )
        
        # Test loading
        students = self.db.fetch_all(
            "SELECT admission_number, full_name, class, section "
            "FROM students WHERE class=? AND section=?",
            ("Class 1", "A")
        )
        self.assertEqual(len(students), 1)
        self.assertEqual(students[0][1], "Test Student")

if __name__ == '__main__':
    unittest.main()