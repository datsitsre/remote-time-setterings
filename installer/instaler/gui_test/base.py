#!/usr/bin/env python3
"""Base GUI configuration and setup for the installer"""

import tkinter as tk
from tkinter import ttk
import tkinter.font as tkFont
import platform
import sys
import os
from tkinter import PhotoImage

class InstallerGUIBase:
    """Base class for installer GUI configuration"""
    
    def __init__(self, root):
        self.root = root

         # CRITICAL: Set icon FIRST, before any other window configuration
        #self.set_window_icon()
        self.root.title("Remote Time/Date Setter Pro - Installer")
        self.root.geometry("700x600")
        self.root.minsize(650, 550)
        self.root.resizable(True, True)
        
        # Installation settings
        self.install_path = tk.StringVar()
        self.install_type = tk.StringVar(value="full")
        self.create_shortcuts = tk.BooleanVar(value=True)
        self.auto_start = tk.BooleanVar(value=False)
        self.install_dependencies = tk.BooleanVar(value=True)
        self.add_to_path = tk.BooleanVar(value=False)
        
        # Colors and styling
        self.colors = {
            'bg_primary': '#f0f4f8',
            'bg_secondary': '#ffffff',
            'accent': '#2563eb',
            'success': '#10b981',
            'error': '#ef4444',
            'warning': '#f59e0b',
            'text_primary': '#1f2937',
            'text_secondary': '#6b7280',
            'border': '#e5e7eb'
        }
        
        self.root.configure(bg=self.colors['bg_primary'])
        
        # Fonts
        self.fonts = {
            'title': tkFont.Font(family='Segoe UI', size=12, weight='bold'),
            'heading': tkFont.Font(family='Segoe UI', size=11, weight='bold'),
            'body': tkFont.Font(family='Segoe UI', size=9),
            'button': tkFont.Font(family='Segoe UI', size=10, weight='bold')
        }
        
        # Installation state
        self.installation_cancelled = False
        self.installation_complete = False
        self.installation_thread = None
        
    def get_default_install_path(self):
        """Get default installation path based on platform"""
        system = platform.system()
        if system == "Windows":
            program_files = os.environ.get('PROGRAMFILES', 'C:\\Program Files')
            return os.path.join(program_files, 'Remote Time Setter Pro')
        elif system == "Darwin":
            return "/Applications/Remote Time Setter Pro"
        else:  # Linux
            return os.path.expanduser("~/Applications/Remote Time Setter Pro")
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (self.root.winfo_width() // 2)
        y = (self.root.winfo_screenheight() // 2) - (self.root.winfo_height() // 2)
        self.root.geometry(f"+{x}+{y}")
    
    def create_navigation(self, parent):
        """Create navigation controls"""
        nav_container = tk.Frame(parent, bg=self.colors['bg_primary'])
        nav_container.pack(fill=tk.X, side=tk.BOTTOM, pady=(0, 5))
        
        nav_frame = tk.Frame(nav_container, bg='#374151', height=80, relief=tk.RAISED, bd=3)
        nav_frame.pack(fill=tk.X)
        nav_frame.pack_propagate(False)
        
        nav_label = tk.Label(nav_frame, text="NAVIGATION CONTROLS",
                             font=('Arial', 9, 'bold'), bg='#374151', fg='white')
        nav_label.pack(pady=(5, 0))
        
        button_frame = tk.Frame(nav_frame, bg='#374151')
        button_frame.pack(fill=tk.X, pady=(5, 10), padx=20)
        
        self.prev_btn = tk.Button(button_frame, text="← Previous",
                                  command=self.prev_tab,
                                  font=('Arial', 10, 'bold'),
                                  bg='white', fg='#1f2937',
                                  relief=tk.RAISED, bd=3, padx=20, pady=8,
                                  state=tk.DISABLED)
        self.prev_btn.pack(side=tk.LEFT)
        
        self.next_btn = tk.Button(button_frame, text="Next →",
                                  command=self.next_tab,
                                  font=('Arial', 10, 'bold'),
                                  bg='#2563eb', fg='white',
                                  relief=tk.RAISED, bd=3, padx=20, pady=8,
                                  state=tk.NORMAL)
        self.next_btn.pack(side=tk.RIGHT)
        
        self.cancel_btn = tk.Button(button_frame, text="Cancel", 
                                   command=self.cancel_installation,
                                   font=('Arial', 10, 'bold'),
                                   bg='#ef4444', fg='white',
                                   relief=tk.RAISED, bd=3, padx=20, pady=8)
        self.cancel_btn.pack(side=tk.RIGHT, padx=(0, 15))
        
        self.nav_status = tk.Label(nav_frame, text="Ready - Step 1 of 7", 
                                  font=('Arial', 8), bg='#374151', fg='#d1d5db')
        self.nav_status.pack(side=tk.BOTTOM, pady=(0, 5))
    
    def update_navigation(self):
        """Update navigation button states"""
        try:
            current = self.notebook.index(self.notebook.select())
            max_tab = self.notebook.index("end") - 1
            
            if current == 0:
                self.prev_btn.config(state=tk.DISABLED)
            else:
                self.prev_btn.config(state=tk.NORMAL)
            
            if current == max_tab:
                self.next_btn.config(text="Finish", command=self.finish_installation)
            else:
                self.next_btn.config(text="Next →", command=self.next_tab)
                
            self.nav_status.config(text=f"Step {current + 1} of {max_tab + 1}")
        except Exception as e:
            print(f"Error updating navigation: {e}")
    
    def prev_tab(self):
        """Go to previous tab"""
        try:
            current = self.notebook.index(self.notebook.select())
            if current > 0:
                self.notebook.select(current - 1)
            self.update_navigation()
        except Exception as e:
            print(f"Error in prev_tab: {e}")
    
    def next_tab(self):
        """Go to next tab""" 
        try:
            current = self.notebook.index(self.notebook.select())
            max_tab = self.notebook.index("end") - 1
            
            if current < max_tab:
                self.notebook.select(current + 1)
                if current + 1 == 5:  # Install tab
                    self.update_install_summary()
                    
            self.update_navigation()
        except Exception as e:
            print(f"Error in next_tab: {e}")
    
    def cancel_installation(self):
        """Cancel installation"""
        from tkinter import messagebox
        if messagebox.askyesno("Cancel Installation", "Are you sure you want to cancel the installation?"):
            self.installation_cancelled = True
            self.root.quit()
            self.root.destroy()
    
    def finish_installation(self):
        """Finish installation and close installer"""
        self.root.quit()
        self.root.destroy()