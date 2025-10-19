import tkinter as tk
from tkinter import ttk
from .styles import configure_styles  # If both files are in the same module

class BaseWindow:
    def __init__(self, parent, title, size="800x600"):
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry(size)
        self.window.minsize(600, 400)
        
        # Configure grid for responsive layout
        self.window.grid_columnconfigure(0, weight=1)
        self.window.grid_rowconfigure(0, weight=1)
        
        # Main container
        self.container = ttk.Frame(self.window)
        self.container.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.container.grid_columnconfigure(0, weight=1)
        
        # Apply styles
        self.style = configure_styles()
        
    def create_form_field(self, parent, label, row, widget_type="entry", **kwargs):
        """Helper method to create consistent form fields"""
        ttk.Label(parent, text=label).grid(row=row, column=0, padx=5, pady=5, sticky="e")
        
        if widget_type == "entry":
            widget = ttk.Entry(parent, **kwargs)
        elif widget_type == "combobox":
            widget = ttk.Combobox(parent, state="readonly", **kwargs)
        elif widget_type == "text":
            widget = tk.Text(parent, **kwargs)
            
        widget.grid(row=row, column=1, padx=5, pady=5, sticky="ew")
        return widget