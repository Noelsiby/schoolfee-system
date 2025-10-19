import tkinter as tk
from tkinter import messagebox
import traceback
import logging
import sqlite3

class ErrorHandler:
    def __init__(self, app):
        self.app = app
        self.setup_logging()
        
    def setup_logging(self):
        """Configure logging system"""
        logging.basicConfig(
            filename='school_fee_system.log',
            level=logging.ERROR,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
    
    def handle(self, error, context=None):
        """Handle application errors"""
        error_msg = str(error)
        error_trace = traceback.format_exc()
        
        # Log the error
        logging.error(f"Context: {context}\nError: {error_msg}\nTraceback:\n{error_trace}")
        
        # Show user-friendly message
        if isinstance(error, ValueError):
            messagebox.showerror("Validation Error", error_msg)
        elif isinstance(error, (sqlite3.Error, IOError)):
            messagebox.showerror("Database Error", 
                               "A database error occurred. Please try again or contact support.")
        else:
            messagebox.showerror("System Error", 
                               "An unexpected error occurred. The technical team has been notified.")
        
        # Update status bar if available
        if hasattr(self.app, 'update_status'):
            self.app.update_status(f"Error: {error_msg[:50]}...")