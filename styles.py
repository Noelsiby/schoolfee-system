from tkinter import ttk
import tkinter as tk

def configure_styles():
    style = ttk.Style()
    style.theme_use('clam')
    
    # Base styles
    style.configure('.', font=('Arial', 10))
    style.configure('TFrame', background='#f0f0f0')
    style.configure('TLabel', background='#f0f0f0')
    style.configure('TButton', padding=5)
    
    # Custom styles
    style.configure('Header.TLabel', 
                   font=('Arial', 12, 'bold'),
                   foreground='#333333')
    style.configure('Card.TFrame', 
                   relief=tk.RIDGE, 
                   borderwidth=2,
                   padding=10)
    style.configure('Error.TLabel',
                   foreground='red',
                   font=('Arial', 10, 'bold'))
    style.configure('Status.TFrame',
                   background='#e0e0e0',
                   relief=tk.SUNKEN)
    
    # Button styles
    button_colors = {
        'primary': ('#4CAF50', '#45a049'),
        'secondary': ('#2196F3', '#0b7dda'),
        'danger': ('#f44336', '#d32f2f')
    }
    
    for name, (bg, active_bg) in button_colors.items():
        style.configure(f'{name.capitalize()}.TButton',
                      foreground='white',
                      background=bg)
        style.map(f'{name.capitalize()}.TButton',
                 background=[('active', active_bg)])
    
    return style