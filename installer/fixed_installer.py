#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro Installer - FIXED VERSION
Advanced installer with GUI for full program or server-only installation
"""

import os 
import sys
import shutil
import subprocess
import threading
import platform
import json
import tempfile
from pathlib import Path
import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import tkinter.font as tkFont

class InstallerGUI:
    """Main installer GUI class"""

    def __init__(self, root):
        self.root = root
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

        # Set default installation path
        default_path = self.get_default_install_path()
        self.install_path.set(default_path)

        # Create UI
        self.create_ui()

        # Center window
        self.center_window()

        # Initialize navigation after UI is created
        self.root.after(100, self.update_navigation)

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

    def create_ui(self):
        """Create the main UI"""
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Title
        title_label = tk.Label(main_frame,
                               text="Remote Time/Date Setter Pro Installer",
                               font=self.fonts['title'],
                               bg=self.colors['bg_primary'],
                               fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 10))

        # Create notebook for installation steps
        self.notebook = ttk.Notebook(main_frame, height=350)
        self.notebook.pack(fill=tk.X, expand=False, pady=(0, 15))

        # Create tabs
        self.create_welcome_tab()
        self.create_installation_type_tab()
        self.create_options_tab()
        self.create_path_tab()
        self.create_dependencies_tab()
        self.create_installation_tab()
        self.create_completion_tab()

        # Navigation buttons frame
        nav_container = tk.Frame(main_frame, bg=self.colors['bg_primary'])
        nav_container.pack(fill=tk.X, side=tk.BOTTOM, pady=(0, 5))

        # Navigation frame with visible background and proper height
        nav_frame = tk.Frame(nav_container, bg='#374151', height=80, relief=tk.RAISED, bd=3)
        nav_frame.pack(fill=tk.X)
        nav_frame.pack_propagate(False)

        # Navigation label
        nav_label = tk.Label(nav_frame, text="NAVIGATION CONTROLS",
                             font=('Arial', 9, 'bold'), bg='#374151', fg='white')
        nav_label.pack(pady=(5, 0))

        # Button container
        button_frame = tk.Frame(nav_frame, bg='#374151')
        button_frame.pack(fill=tk.X, pady=(5, 10), padx=20)

        # Create buttons with proper positioning and visibility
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

        # Status indicator
        self.nav_status = tk.Label(nav_frame, text="Ready - Step 1 of 7", 
                                  font=('Arial', 8), bg='#374151', fg='#d1d5db')
        self.nav_status.pack(side=tk.BOTTOM, pady=(0, 5))

        # Update navigation
        self.update_navigation()

        # Start with first tab selected
        self.notebook.select(0)

    def create_welcome_tab(self):
        """Create welcome tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Welcome")

        welcome_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        welcome_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        icon_label = tk.Label(welcome_frame, text="⏰",
                              font=tkFont.Font(size=48),
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['accent'])
        icon_label.pack(pady=(0, 15))

        welcome_text = """Welcome to Remote Time/Date Setter Pro Installer!

This installer will set up Remote Time/Date Setter Pro on your system.
Choose between:
• Full Installation - Complete GUI application
• Server Only - Lightweight server component
The installer handles all dependencies automatically."""

        text_label = tk.Label(welcome_frame, text=welcome_text,
                              font=self.fonts['body'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'],
                              justify=tk.CENTER, wraplength=500) 
        text_label.pack(pady=10)

        system_info = f"System: {platform.system()} | Python: {sys.version.split()[0]}"
        info_label = tk.Label(welcome_frame, text=system_info,
                              font=tkFont.Font(family='Arial', size=8),
                              bg=self.colors['bg_primary'],
                              fg=self.colors['text_secondary'],
                              relief=tk.SUNKEN, padx=8, pady=3)
        info_label.pack(pady=(15, 0))

    def create_installation_type_tab(self):
        """Create installation type selection tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Type")

        content_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        title_label = tk.Label(content_frame, text="Choose Installation Type",
                              font=self.fonts['heading'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 15))

        type_frame = tk.Frame(content_frame, bg=self.colors['bg_secondary'])
        type_frame.pack(fill=tk.X, pady=10)

        # Full installation
        full_frame = tk.Frame(type_frame, bg=self.colors['bg_primary'], relief=tk.RAISED, bd=2)
        full_frame.pack(fill=tk.X, pady=8, padx=5, ipady=12)

        tk.Radiobutton(full_frame, text="Full Installation (Recommended)",
                      variable=self.install_type, value="full",
                      font=self.fonts['heading'],
                      bg=self.colors['bg_primary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, padx=15)

        full_desc = "Complete GUI app • Network scanner • System tray • Shortcuts"
        tk.Label(full_frame, text=full_desc,
                font=self.fonts['body'],
                bg=self.colors['bg_primary'],
                fg=self.colors['text_secondary'],
                justify=tk.LEFT).pack(anchor=tk.W, padx=30, pady=(3, 0))

        # Server only
        server_frame = tk.Frame(type_frame, bg=self.colors['bg_primary'], relief=tk.RAISED, bd=2)
        server_frame.pack(fill=tk.X, pady=8, padx=5, ipady=12)

        tk.Radiobutton(server_frame, text="Server Only",
                       variable=self.install_type, value="server",
                       font=self.fonts['heading'],
                       bg=self.colors['bg_primary'],
                       fg=self.colors['text_primary']).pack(anchor=tk.W, padx=15)

        server_desc = "Lightweight server • GUI interface • System tray • Minimal resources"
        tk.Label(server_frame, text=server_desc,
                font=self.fonts['body'],
                bg=self.colors['bg_primary'],
                fg=self.colors['text_secondary'],
                justify=tk.LEFT).pack(anchor=tk.W, padx=30, pady=(3, 0))

    def create_options_tab(self):
        """Create installation options tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Options")

        content_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        title_label = tk.Label(content_frame, text="Installation Options",
                              font=self.fonts['heading'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 15))

        options_frame = tk.Frame(content_frame, bg=self.colors['bg_secondary'])
        options_frame.pack(fill=tk.X)

        tk.Checkbutton(options_frame, text="Create desktop shortcuts",
                      variable=self.create_shortcuts,
                      font=self.fonts['body'],
                      bg=self.colors['bg_secondary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, pady=5)
        
        tk.Checkbutton(options_frame, text="Start with Windows",
                      variable=self.auto_start,
                      font=self.fonts['body'],
                      bg=self.colors['bg_secondary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, pady=5)
        
        tk.Checkbutton(options_frame, text="Install Python dependencies",
                      variable=self.install_dependencies,
                      font=self.fonts['body'],
                      bg=self.colors['bg_secondary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, pady=5)

        if platform.system() != "Windows":
            tk.Checkbutton(options_frame, text="Add to system PATH",
                          variable=self.add_to_path,
                          font=self.fonts['body'],
                          bg=self.colors['bg_secondary'],
                          fg=self.colors['text_primary']).pack(anchor=tk.W, pady=5)

    def create_path_tab(self):
        """Create installation path tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Path")
        
        content_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        title_label = tk.Label(content_frame, text="Installation Location",
                              font=self.fonts['heading'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 15))
        
        path_frame = tk.Frame(content_frame, bg=self.colors['bg_secondary'])
        path_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(path_frame, text="Installation Path:",
                font=self.fonts['body'],
                bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(anchor=tk.W, pady=(0, 5))
        
        path_entry_frame = tk.Frame(path_frame, bg=self.colors['bg_secondary'])
        path_entry_frame.pack(fill=tk.X)
        
        self.path_entry = tk.Entry(path_entry_frame, textvariable=self.install_path,
                                  font=self.fonts['body'], width=40)
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        browse_btn = tk.Button(path_entry_frame, text="Browse...",
                              command=self.browse_path,
                              font=self.fonts['body'],
                              bg=self.colors['accent'],
                              fg='white', relief=tk.RAISED, padx=15, pady=5)
        browse_btn.pack(side=tk.RIGHT, padx=(10, 0))

        self.space_label = tk.Label(content_frame, text="Checking available space...",
                                   font=self.fonts['body'],
                                   bg=self.colors['bg_secondary'],
                                   fg=self.colors['text_secondary'])
        self.space_label.pack(pady=(15, 0))
        
        self.root.after(500, self.update_space_info)

    def create_dependencies_tab(self):
        """Create dependencies check tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Dependencies")
        
        content_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        title_label = tk.Label(content_frame, text="Dependencies Check",
                              font=self.fonts['heading'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 10))
        
        deps_frame = tk.Frame(content_frame, bg=self.colors['bg_secondary'])
        deps_frame.pack(fill=tk.BOTH, expand=True)
        
        self.deps_tree = ttk.Treeview(deps_frame, columns=('status', 'version'), show='tree headings', height=8)
        self.deps_tree.heading('#0', text='Dependency')
        self.deps_tree.heading('status', text='Status')
        self.deps_tree.heading('version', text='Version')
        self.deps_tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        check_btn = tk.Button(deps_frame, text="Check Dependencies",
                             command=self.check_dependencies,
                             font=self.fonts['button'],
                             bg=self.colors['accent'],
                             fg='white', relief=tk.RAISED, padx=20, pady=8)
        check_btn.pack(pady=5)
        
        self.root.after(1000, self.check_dependencies)

    def create_installation_tab(self):
        """Create installation progress tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Install")
        
        content_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        title_label = tk.Label(content_frame, text="Install Application",
                              font=self.fonts['heading'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 10))

        self.install_summary = tk.Label(content_frame, text="",
                                       font=self.fonts['body'],
                                       bg=self.colors['bg_secondary'],
                                       fg=self.colors['text_secondary'],
                                       justify=tk.LEFT)
        self.install_summary.pack(pady=(0, 10))

        install_button_frame = tk.Frame(content_frame, bg=self.colors['bg_secondary'])
        install_button_frame.pack(pady=10)

        self.install_btn = tk.Button(install_button_frame, text="Start Installation",
                                    command=self.start_installation,
                                    font=('Arial', 12, 'bold'),
                                    bg=self.colors['success'],
                                    fg='white',
                                    relief=tk.RAISED, bd=3,
                                    padx=30, pady=12)
        self.install_btn.pack()
        
        self.progress = ttk.Progressbar(content_frame, mode='determinate', length=300)
        self.progress.pack(pady=(15, 5))
        
        self.status_label = tk.Label(content_frame, text="Ready to install...",
                                    font=self.fonts['body'],
                                    bg=self.colors['bg_secondary'],
                                    fg=self.colors['text_primary'])
        self.status_label.pack(pady=5)

        log_frame = tk.Frame(content_frame, bg=self.colors['bg_secondary'])
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        tk.Label(log_frame, text="Installation Log:",
                font=self.fonts['body'],
                bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(anchor=tk.W)
        
        self.log_text = tk.Text(log_frame, height=6, width=60,
                               font=tkFont.Font(family='Consolas', size=8),
                               bg=self.colors['bg_primary'],
                               fg=self.colors['text_primary'])
        self.log_text.pack(fill=tk.BOTH, expand=True, pady=(3, 0))
        
        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)

        self.root.after(100, self.update_install_summary)

    def create_completion_tab(self):
        """Create installation completion tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Complete")
        
        content_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        success_icon = tk.Label(content_frame, text="✅",
                               font=tkFont.Font(size=48),
                               bg=self.colors['bg_secondary'],
                               fg=self.colors['success'])
        success_icon.pack(pady=(0, 10))
        
        self.completion_label = tk.Label(content_frame, text="Installation Complete!",
                                        font=self.fonts['heading'],
                                        bg=self.colors['bg_secondary'],
                                        fg=self.colors['text_primary'])
        self.completion_label.pack(pady=(0, 10))  

        self.summary_label = tk.Label(content_frame, text="",
                                     font=self.fonts['body'],
                                     bg=self.colors['bg_secondary'],
                                     fg=self.colors['text_secondary'],
                                     justify=tk.LEFT)
        self.summary_label.pack(pady=10)
        
        action_frame = tk.Frame(content_frame, bg=self.colors['bg_secondary'])
        action_frame.pack(pady=15)
        
        self.launch_btn = tk.Button(action_frame, text="Launch Application",
                                   command=self.launch_application,
                                   font=self.fonts['button'],
                                   bg=self.colors['success'],
                                   fg='white', relief=tk.RAISED, padx=15, pady=8)
        self.launch_btn.pack(side=tk.LEFT, padx=10)
        
        self.finish_btn = tk.Button(action_frame, text="Finish",
                                   command=self.finish_installation,
                                   font=self.fonts['button'],
                                   bg=self.colors['accent'],
                                   fg='white', relief=tk.RAISED, padx=15, pady=8)
        self.finish_btn.pack(side=tk.LEFT, padx=10)

    def update_install_summary(self):
        """Update installation summary display"""
        try:
            if hasattr(self, 'install_summary'):
                install_type = "Full Installation" if self.install_type.get() == "full" else "Server Only"
                summary_text = f"""Installation Summary:
Type: {install_type}
Path: {self.install_path.get()}
Shortcuts: {'Yes' if self.create_shortcuts.get() else 'No'}
Dependencies: {'Yes' if self.install_dependencies.get() else 'No'}
Auto-start: {'Yes' if self.auto_start.get() else 'No'}"""
                
                self.install_summary.config(text=summary_text)
        except Exception as e:
            print(f"Error updating install summary: {e}")

    def browse_path(self):
        """Browse for installation path"""
        path = filedialog.askdirectory(initialdir=os.path.dirname(self.install_path.get()))
        if path:
            self.install_path.set(os.path.join(path, "Remote Time Setter Pro"))
            self.update_space_info()
            if hasattr(self, 'install_summary'):
                self.update_install_summary()

    def update_space_info(self):
        """Update space requirement information"""
        try:
            path = self.install_path.get()
            parent_dir = os.path.dirname(path)
            
            if os.path.exists(parent_dir):
                if platform.system() == "Windows":
                    total, used, free = shutil.disk_usage(parent_dir)
                    available_mb = free / (1024 * 1024)
                else:
                    statvfs = os.statvfs(parent_dir)
                    available_space = statvfs.f_frsize * statvfs.f_bavail
                    available_mb = available_space / (1024 * 1024)

                required_mb = 50 if self.install_type.get() == "server" else 150
                
                if available_mb > required_mb:
                    self.space_label.config(
                        text=f"Available: {available_mb:.0f} MB | Required: {required_mb} MB ✅",
                        fg=self.colors['success']
                    )
                else:
                    self.space_label.config(
                        text=f"Available: {available_mb:.0f} MB | Required: {required_mb} MB ❌",
                        fg=self.colors['error']
                    )
            else:
                self.space_label.config(text="Invalid path selected", fg=self.colors['error'])
                
        except Exception as e:
            self.space_label.config(text=f"Could not check space: {str(e)[:50]}...",
                                   fg=self.colors['warning'])

    def check_dependencies(self):
        """Check system dependencies"""
        self.deps_tree.delete(*self.deps_tree.get_children())

        dependencies = [
            ("Python", "Runtime"),
            ("tkinter", "GUI Framework"),
            ("pip", "Package Manager"),
        ]

        # Both full and server installations need system tray dependencies
        dependencies.extend([
            ("pystray", "System Tray"),
            ("Pillow", "Image Processing"),
        ])

        for dep_name, description in dependencies:
            try:
                if dep_name == "Python":
                    status = "✅ Available"
                    version = sys.version.split()[0]
                elif dep_name == "tkinter":
                    import tkinter
                    status = "✅ Available"
                    version = "Built-in"
                elif dep_name == "pip":
                    status = "✅ Available"
                    version = "Available"
                elif dep_name == "pystray":
                    import pystray
                    status = "✅ Available"
                    version = getattr(pystray, '__version__', 'Installed')
                elif dep_name == "Pillow":
                    import PIL
                    status = "✅ Available"
                    version = PIL.__version__
                else:
                    status = "❓ Unknown"
                    version = "N/A"
                        
            except ImportError:
                status = "❌ Missing"
                version = "Will install"
            except Exception as e:
                status = "⚠️ Error"
                version = "Check failed"
            
            self.deps_tree.insert('', 'end', text=dep_name, values=(status, version))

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

    def prev_tab(self):
        """Go to previous tab"""
        try:
            current = self.notebook.index(self.notebook.select())
            if current > 0:
                self.notebook.select(current - 1)
            self.update_navigation()
        except Exception as e:
            print(f"Error in prev_tab: {e}")
            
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
    
    def start_installation(self):
        """Start the installation process"""
        if self.installation_complete:
            self.next_tab()
            return

        if hasattr(self, 'install_btn'):
            self.install_btn.config(state=tk.DISABLED, text="Installing...")

        if hasattr(self, 'log_text'):
            self.log_text.delete(1.0, tk.END)
            
        self.prev_btn.config(state=tk.DISABLED)
        self.next_btn.config(state=tk.DISABLED)
        
        self.installation_thread = threading.Thread(target=self.install_application)
        self.installation_thread.daemon = True
        self.installation_thread.start()

    def install_application(self):
        """Main installation logic"""
        try:
            self.update_progress(0, "Starting installation...")
            self.log_message("Starting Remote Time/Date Setter Pro installation")

            install_dir = self.install_path.get()
            self.log_message(f"Creating installation directory: {install_dir}")
            os.makedirs(install_dir, exist_ok=True)
            self.log_message(f"Created installation directory: {install_dir}")

            self.update_progress(20, "Copying application files...")
            self.copy_application_files(install_dir)

            if self.install_dependencies.get():
                self.update_progress(40, "Installing Python dependencies...")
                self.install_python_dependencies()
            else:
                self.log_message("Skipping Python dependencies installation")
            
            if self.create_shortcuts.get():
                self.update_progress(60, "Creating shortcuts...")
                self.create_application_shortcuts(install_dir)
            else:
                self.log_message("Skipping shortcut creation")
            
            if self.auto_start.get():
                self.update_progress(80, "Setting up auto-start...")
                self.setup_auto_start(install_dir)
            else:
                self.log_message("Skipping auto-start setup")

            if self.add_to_path.get():
                self.update_progress(90, "Adding to system PATH...")
                self.add_to_system_path(install_dir)
            else:
                self.log_message("Skipping PATH addition")

            self.update_progress(100, "Installation complete!")
            self.log_message("Installation completed successfully!")

            self.root.after(0, self.update_completion_tab)

        except Exception as e:
            self.log_message(f"Installation failed: {str(e)}")
            self.update_progress(0, f"Installation failed: {str(e)}")
            messagebox.showerror("Installation Error", f"Installation failed: {str(e)}")
        finally:
            self.root.after(0, self.enable_navigation)

    def copy_application_files(self, install_dir):
        """Copy application files to installation directory"""
        try:
            self.log_message("Starting file copy operation...")
            
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.log_message(f"Source directory: {current_dir}")
            
            install_type = self.install_type.get()
            is_server_only = (install_type == "server")
            
            self.log_message(f"Installation type: {'Server Only' if is_server_only else 'Full Installation'}")
            
            # Define essential files (always needed)
            essential_files = [
                "config.py",
                "timeserver.py", 
                "requirements.txt",
                "README.md"
            ]
            
            # Full installation files
            full_installation_files = [
                "main.py",
                "timesettergui.py",
                "timeclient.py",
                "ntptimesync.py",
                "ntpclient.py", 
                "networkscanner.py",
                "getremote.py"
            ]
            
            # Support files (try to copy for both)
            support_files = [
                "create_shortcuts.py",
                "uninstall_shortcuts.py",
                "icon.ico",
                "icon.png"
            ]
            
            # Determine files to copy
            files_to_copy = essential_files.copy()
            
            if not is_server_only:
                files_to_copy.extend(full_installation_files)
                self.log_message("Full installation: copying all components")
            else:
                self.log_message("Server installation: copying essential components only")
                files_to_copy.extend(support_files)
            
            files_to_copy.extend(support_files)
            
            # Copy files
            copied_count = 0
            skipped_count = 0
            
            for file_name in files_to_copy:
                src_path = os.path.join(current_dir, file_name)
                dst_path = os.path.join(install_dir, file_name)
                
                if os.path.exists(src_path):
                    try:
                        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
                        shutil.copy2(src_path, dst_path)
                        file_size = os.path.getsize(src_path)
                        self.log_message(f"Copied {file_name} ({file_size:,} bytes)")
                        copied_count += 1
                        
                    except Exception as e:
                        self.log_message(f"Failed to copy {file_name}: {e}")
                        skipped_count += 1
                else:
                    if file_name in essential_files:
                        self.log_message(f"Missing essential file: {file_name}")
                        skipped_count += 1
            
            # Copy directories if they exist
            directories_to_copy = []
            
            if not is_server_only:
                directories_to_copy.extend([
                    "gui_components",
                    "assets",
                    "docs"
                ])
            else:
                directories_to_copy.extend([
                    "gui_components" 
                ])
            
            for dir_name in directories_to_copy:
                src_dir = os.path.join(current_dir, dir_name)
                dst_dir = os.path.join(install_dir, dir_name)
                
                if os.path.exists(src_dir) and os.path.isdir(src_dir):
                    try:
                        shutil.copytree(src_dir, dst_dir, dirs_exist_ok=True)
                        file_count = sum([len(files) for r, d, files in os.walk(dst_dir)])
                        self.log_message(f"Copied directory {dir_name}/ ({file_count} files)")
                        copied_count += file_count
                        
                    except Exception as e:
                        self.log_message(f"Failed to copy directory {dir_name}: {e}")
                        skipped_count += 1
            
            # Create installation-specific files
            if is_server_only:
                self.log_message("Creating server-specific files...")
                self.create_gui_server_launcher(install_dir)
                self.create_server_config(install_dir)
                self.create_server_startup_scripts(install_dir)
                copied_count += 3
            
            # Create installation info and uninstaller
            self.create_installation_info(install_dir)
            self.create_uninstaller(install_dir)
            copied_count += 2
            
            self.log_message(f"File copy complete: {copied_count} items copied, {skipped_count} skipped")
            
            if copied_count == 0:
                raise Exception("No files were copied! Check source directory.")
            
            self.validate_installation(install_dir, is_server_only)
            self.log_message("Application files copied successfully")
            
        except Exception as e:
            self.log_message(f"Error copying files: {e}")
            raise

    def create_gui_server_launcher(self, install_dir):
        """Create the GUI server launcher file with system tray support"""
        try:
            launcher_content = '''#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro - GUI Server Launcher with System Tray
Professional GUI interface for server-only installations
"""

from gui_components.ui_setup import UISetupMixin

import sys
import os
import signal
import threading
import time
import logging
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import tkinter.font as tkFont
from datetime import datetime
import subprocess
import platform

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False
    print("System tray not available - install pystray and Pillow for tray support")

try:
    from timeserver import TimeServer
    from config import SERVER_PORT
except ImportError as e:
    print(f"Error importing modules: {e}")
    sys.exit(1)

class ServerLauncherGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Remote Time/Date Setter Pro - Server")
        self.root.minsize(480, 660)
        self.root.resizable(False, False)
        
        self.server = None
        self.server_thread = None
        self.running = False
        self.start_time = None
        self.connection_count = 0
        
        self.tray_icon = None
        self.minimize_to_tray = True
        self.show_tray_notifications = True

        # set windows
        self.set_window_icon()

        self.colors = {
            'bg_primary': "#98BCD6",
            'bg_secondary': '#BBDEFB',
            'bg_tertiary': "#BBDEFB",
            'accent': '#00d4ff',
            'success': '#4caf50',
            'error': '#f44336',
            'warning': '#ff9800',
            'text_primary': "#020202",
            'text_secondary': "#424242"
        } 
        
        self.root.configure(bg=self.colors['bg_primary'])
        self.setup_logging()
        self.create_gui()
        
        if TRAY_AVAILABLE:
            self.setup_system_tray()
        
        self.setup_signal_handlers()
        self.update_status_display()
        self.set_window_icon()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        if TRAY_AVAILABLE:
            self.root.bind("<Unmap>", self.on_minimize)
    
    def setup_logging(self):
        log_dir = os.path.join(current_dir, "logs")
        os.makedirs(log_dir, exist_ok=True)
        self.log_file = os.path.join(log_dir, "server_gui.log")
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def create_gui(self):
        main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        self.create_title_section(main_frame)
        self.create_status_section(main_frame)
        self.create_controls_section(main_frame)
        
        if TRAY_AVAILABLE:
            self.create_tray_options_section(main_frame)
        
      #  self.create_statistics_section(main_frame)
        self.create_log_section(main_frame)
      #  self.create_footer_section(main_frame)
    
    def create_title_section(self, parent):
        title_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(title_frame, 
                              text="Remote Time Server Pro",
                              font=tkFont.Font(family='Segoe UI', size=20, weight='bold'),
                              bg=self.colors['bg_primary'],
                              fg=self.colors['text_primary'])
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame,
                                 text="Professional Network Time Synchronization Server",
                                 font=tkFont.Font(family='Segoe UI', size=10),
                                 bg=self.colors['bg_primary'],
                                 fg=self.colors['text_secondary'])
        subtitle_label.pack(pady=(5, 0))
    
    def create_status_section(self, parent):
        status_frame = tk.Frame(parent, bg=self.colors['bg_tertiary'], relief=tk.RAISED, bd=2)
        status_frame.pack(fill=tk.X, pady=(0, 15), ipady=15)
        
        status_header = tk.Label(status_frame,
                               text="Server Status",
                               font=tkFont.Font(family='Segoe UI', size=12, weight='bold'),
                               bg=self.colors['bg_tertiary'],
                               fg=self.colors['text_primary'])
        status_header.pack(pady=(0, 10))
        
        indicators_frame = tk.Frame(status_frame, bg=self.colors['bg_tertiary'])
        indicators_frame.pack(fill=tk.X, padx=20)
        
        self.create_status_row(indicators_frame, "Status:", "● STOPPED", 'status_indicator', self.colors['error'])
        self.create_status_row(indicators_frame, "Port:", f"{SERVER_PORT}", 'port_label', self.colors['text_primary'])
        self.create_status_row(indicators_frame, "Uptime:", "00:00:00", 'uptime_label', self.colors['text_primary'])
    
    def create_status_row(self, parent, label_text, value_text, attr_name, color):
        row = tk.Frame(parent, bg=self.colors['bg_tertiary'])
        row.pack(fill=tk.X, pady=5)
        
        tk.Label(row, text=label_text, 
                font=tkFont.Font(family='Segoe UI', size=10, weight='bold'),
                bg=self.colors['bg_tertiary'], fg=self.colors['text_secondary']).pack(side=tk.LEFT)
        
        label = tk.Label(row, text=value_text,
                        font=tkFont.Font(family='Segoe UI', size=10, weight='bold'),
                        bg=self.colors['bg_tertiary'], fg=color)
        label.pack(side=tk.LEFT, padx=(10, 0))
        
        setattr(self, attr_name, label)
    
    def create_controls_section(self, parent):
        controls_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        controls_frame.pack(fill=tk.X, pady=(0, 15))
        
        button_frame = tk.Frame(controls_frame, bg=self.colors['bg_primary'])
        button_frame.pack()
        
        self.start_button = tk.Button(button_frame, text="Start Server",
                                    command=self.start_server,
                                    font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                                    bg=self.colors['success'], fg='white',
                                    relief=tk.RAISED, bd=3, padx=20, pady=10)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(button_frame, text="Stop Server",
                                   command=self.stop_server,
                                   font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                                   bg=self.colors['error'], fg='white',
                                   relief=tk.RAISED, bd=3, padx=20, pady=10,
                                   state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.restart_button = tk.Button(button_frame, text="Restart",
                                      command=self.restart_server,
                                      font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                                      bg=self.colors['warning'], fg='white',
                                      relief=tk.RAISED, bd=3, padx=20, pady=10,
                                      state=tk.DISABLED)
        self.restart_button.pack(side=tk.LEFT, padx=5)
        
        if TRAY_AVAILABLE:
            self.minimize_button = tk.Button(button_frame, text="Minimize to Tray",
                                           command=self.minimize_to_tray_now,
                                           font=tkFont.Font(family='Segoe UI', size=10),
                                           bg=self.colors['accent'], fg='white',
                                           relief=tk.RAISED, bd=2, padx=15, pady=8)
            self.minimize_button.pack(side=tk.RIGHT, padx=5)
    
    def create_tray_options_section(self, parent):
        if not TRAY_AVAILABLE:
            return
            
        tray_frame = tk.Frame(parent, bg=self.colors['bg_secondary'], relief=tk.RAISED, bd=2)
        tray_frame.pack(fill=tk.X, pady=(0, 15), ipady=8)
        
        tray_header = tk.Label(tray_frame,
                              text="System Tray Options",
                              font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        tray_header.pack(pady=(0, 8))
        
        options_frame = tk.Frame(tray_frame, bg=self.colors['bg_secondary'])
        options_frame.pack(fill=tk.X, padx=20)
        
        self.minimize_to_tray_var = tk.BooleanVar(value=True)
        minimize_check = tk.Checkbutton(options_frame,
                                       text="Minimize to tray when window is closed",
                                       variable=self.minimize_to_tray_var,
                                       command=self.toggle_minimize_to_tray,
                                       font=tkFont.Font(family='Segoe UI', size=9),
                                       bg=self.colors['bg_secondary'],
                                       fg=self.colors['text_primary'],
                                       selectcolor=self.colors['bg_tertiary'])
        minimize_check.pack(anchor=tk.W, pady=2)
        
        self.show_notifications_var = tk.BooleanVar(value=True)
        notifications_check = tk.Checkbutton(options_frame,
                                            text="Show tray notifications",
                                            variable=self.show_notifications_var,
                                            command=self.toggle_notifications,
                                            font=tkFont.Font(family='Segoe UI', size=9),
                                            bg=self.colors['bg_secondary'],
                                            fg=self.colors['text_primary'],
                                            selectcolor=self.colors['bg_tertiary'])
        notifications_check.pack(anchor=tk.W, pady=2)
    
    def create_log_section(self, parent):
        log_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        log_header_frame = tk.Frame(log_frame, bg=self.colors['bg_primary'])
        log_header_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(log_header_frame, text="Server Logs",
                font=tkFont.Font(family='Segoe UI', size=12, weight='bold'),
                bg=self.colors['bg_primary'], fg=self.colors['text_primary']).pack(side=tk.LEFT)
        
        log_controls = tk.Frame(log_header_frame, bg=self.colors['bg_primary'])
        log_controls.pack(side=tk.RIGHT)
        
        tk.Button(log_controls, text="Clear", command=self.clear_logs,
                 font=tkFont.Font(family='Segoe UI', size=8),
                 bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                 relief=tk.RAISED, bd=2, padx=8, pady=3).pack(side=tk.LEFT, padx=2)
        
        tk.Button(log_controls, text="Save", command=self.save_logs,
                 font=tkFont.Font(family='Segoe UI', size=8),
                 bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                 relief=tk.RAISED, bd=2, padx=8, pady=3).pack(side=tk.LEFT, padx=2)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                 height=8,
                                                 font=tkFont.Font(family='Consolas', size=9),
                                                 bg=self.colors['bg_secondary'],
                                                 fg=self.colors['text_primary'],
                                                 relief=tk.SUNKEN, bd=2)
        self.log_text.pack(fill=tk.BOTH, expand=True)
    
    
    def setup_system_tray(self):
        if not TRAY_AVAILABLE:
            return
        
        try:
            icon_image = self.create_tray_icon()
            
            menu_items = [
                pystray.MenuItem("Show", self.show_window, default=True),
                pystray.MenuItem("Start Server", self.start_server_from_tray, 
                               enabled=lambda item: not self.running),
                pystray.MenuItem("Stop Server", self.stop_server_from_tray,
                               enabled=lambda item: self.running),
                pystray.MenuItem("Restart Server", self.restart_server_from_tray,
                               enabled=lambda item: self.running),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Exit", self.quit_application)
            ]
            
            self.tray_icon = pystray.Icon(
                "RemoteTimeServerPro",
                icon_image,
                "Remote Time Server Pro",
                menu=pystray.Menu(*menu_items)
            )
            
            self.tray_thread = threading.Thread(target=self.run_tray, daemon=True)
            self.tray_thread.start()
            
        except Exception as e:
            print(f"Failed to initialize system tray: {e}")
    
    def create_tray_icon(self):
        size = 64
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        center = size // 2
        radius = size // 2 - 8
        
        draw.ellipse([center - radius, center - radius, 
                     center + radius, center + radius], 
                    fill=(26, 26, 46, 255), outline=(0, 212, 255, 255), width=3)
        
        hour_length = radius * 0.5
        draw.line([center, center, 
                  center + hour_length * 0.5, center - hour_length * 0.8], 
                 fill=(255, 255, 255, 255), width=3)
        
        minute_length = radius * 0.7
        draw.line([center, center,
                  center + minute_length * 0.8, center - minute_length * 0.6], 
                 fill=(255, 255, 255, 255), width=2)
        
        draw.ellipse([center - 3, center - 3, center + 3, center + 3], 
                    fill=(0, 212, 255, 255))
        
        return image
    
    def run_tray(self):
        if self.tray_icon:
            self.tray_icon.run()
    
    def start_server(self):
        try:
            self.log_message("Starting time server...", "INFO")
            
            self.server = TimeServer(SERVER_PORT)
            self.server_thread = threading.Thread(target=self._server_worker)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            self.running = True
            self.start_time = datetime.now()
            
            self.status_indicator.config(text="● RUNNING", fg=self.colors['success'])
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            self.restart_button.config(state=tk.NORMAL)
            
            self.log_message(f"Server started successfully on port {SERVER_PORT}", "SUCCESS")
            
            if TRAY_AVAILABLE and self.show_tray_notifications:
                self.tray_icon.notify("Server Started", f"Time server running on port {SERVER_PORT}")
            
        except Exception as e:
            self.log_message(f"Failed to start server: {e}", "ERROR")
            messagebox.showerror("Server Error", f"Failed to start server: {str(e)}")
    
    def stop_server(self):
        try:
            self.log_message("Stopping server...", "INFO")
            
            self.running = False
            if self.server:
                self.server.stop_server()
            
            self.status_indicator.config(text="● STOPPED", fg=self.colors['error'])
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            self.restart_button.config(state=tk.DISABLED)
            
            self.start_time = None
            self.log_message("Server stopped successfully", "INFO")
            
        except Exception as e:
            self.log_message(f"Error stopping server: {e}", "ERROR")
    
    def restart_server(self):
        self.log_message("Restarting server...", "INFO")
        self.stop_server()
        self.root.after(1000, self.start_server)
    
    def _server_worker(self):
        try:
            self.server.start_server()
        except Exception as e:
            self.log_message(f"Server error: {e}", "ERROR")
            self.root.after(0, self._server_error_callback)
    
    def _server_error_callback(self):
        self.running = False
        self.status_indicator.config(text="● ERROR", fg=self.colors['error'])
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.restart_button.config(state=tk.DISABLED)
    
    def update_status_display(self):
        if self.running and self.start_time:
            uptime = datetime.now() - self.start_time
            hours, remainder = divmod(int(uptime.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)
            self.uptime_label.config(text=f"{hours:02d}:{minutes:02d}:{seconds:02d}")
        
        self.root.after(1000, self.update_status_display)
    
    def log_message(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
        try:
            self.logger.info(f"{level}: {message}")
        except:
            pass
    
    def clear_logs(self):
        self.log_text.delete(1.0, tk.END)
        self.log_message("Logs cleared", "INFO")
    
    def save_logs(self):
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".log",
                filetypes=[("Log files", "*.log"), ("Text files", "*.txt")],
                title="Save Server Logs"
            )
            
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.log_text.get(1.0, tk.END))
                self.log_message(f"Logs saved to {filename}", "INFO")
        except Exception as e:
            self.log_message(f"Error saving logs: {e}", "ERROR")
    
    def show_window(self, icon=None, item=None):
        try:
            self.root.after(0, self._show_window_main_thread)
        except:
            pass
    
    def _show_window_main_thread(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def hide_window(self):
        self.root.withdraw()
    
    def minimize_to_tray_now(self):
        if TRAY_AVAILABLE:
            self.hide_window()
            if self.show_tray_notifications:
                self.tray_icon.notify("Minimized to Tray", "Server running in background")
    
    def on_minimize(self, event):
        if event.widget == self.root and self.minimize_to_tray and TRAY_AVAILABLE:
            self.root.after(100, self.hide_window)
    
    def toggle_minimize_to_tray(self):
        self.minimize_to_tray = self.minimize_to_tray_var.get()
        self.log_message(f"Minimize to tray: {'Enabled' if self.minimize_to_tray else 'Disabled'}", "INFO")
    
    def toggle_notifications(self):
        self.show_tray_notifications = self.show_notifications_var.get()
        self.log_message(f"Tray notifications: {'Enabled' if self.show_tray_notifications else 'Disabled'}", "INFO")
    
    def start_server_from_tray(self, icon=None, item=None):
        self.root.after(0, self.start_server)
    
    def stop_server_from_tray(self, icon=None, item=None):
        self.root.after(0, self.stop_server)
    
    def restart_server_from_tray(self, icon=None, item=None):
        self.root.after(0, self.restart_server)
    
    def quit_application(self, icon=None, item=None):
        try:
            if self.running:
                self.stop_server()
                time.sleep(0.5)
            
            if self.tray_icon:
                self.tray_icon.stop()
            
            self.root.after(0, self.root.destroy)
        except:
            os._exit(0)
    
    def set_window_icon(self):
        try:
            icon_path = os.path.join(current_dir, "icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except:
            pass
    
    def setup_signal_handlers(self):
        def signal_handler(signum, frame):
            self.log_message(f"Received signal {signum}, shutting down...", "INFO")
            self.quit_application()
        
        try:
            signal.signal(signal.SIGINT, signal_handler)
            signal.signal(signal.SIGTERM, signal_handler)
        except:
            pass
    
    def on_closing(self):
        if self.minimize_to_tray and TRAY_AVAILABLE:
            self.hide_window()
            if not hasattr(self, '_shown_tray_message'):
                if self.show_tray_notifications:
                    self.tray_icon.notify("Minimized to Tray", "Server running in background")
                self._shown_tray_message = True
        else:
            if self.running:
                if messagebox.askyesno("Quit", "Server is running. Stop server and quit?"):
                    self.quit_application()
            else:
                self.quit_application()

def main():
    global TRAY_AVAILABLE
    
    if len(sys.argv) > 1:
        if sys.argv[1] in ['--help', '-h']:
            print("""Remote Time/Date Setter Pro - Server
Usage: python server_launcher.py [options]
Options:
  --help, -h      Show this help
  --console, -c   Console mode
  --version, -v   Show version
  --no-tray       Disable system tray""")
            return
        elif sys.argv[1] in ['--version', '-v']:
            print("Remote Time/Date Setter Pro Server v1.0.0")
            return
        elif sys.argv[1] in ['--console', '-c']:
            print("Starting server in console mode...")
            try:
                server = TimeServer(SERVER_PORT)
                print(f"Server listening on port {SERVER_PORT}")
                server.start_server()
            except KeyboardInterrupt:
                print("Server stopped")
            return
        elif sys.argv[1] == '--no-tray':
            TRAY_AVAILABLE = False
    
    root = tk.Tk()
    app = ServerLauncherGUI(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        if app.running:
            app.stop_server()
        if hasattr(app, 'tray_icon') and app.tray_icon:
            app.tray_icon.stop()

if __name__ == "__main__":
    main()
'''
        
            launcher_path = os.path.join(install_dir, "server_launcher.py")
            with open(launcher_path, 'w', encoding='utf-8') as f:
                f.write(launcher_content)
            
            if platform.system() != "Windows":
                os.chmod(launcher_path, 0o755)
            
            self.log_message("Created GUI server launcher with system tray support")
            
        except Exception as e:
            self.log_message(f"Failed to create GUI server launcher: {e}")
            raise

    def create_server_config(self, install_dir):
        """Create server-specific configuration file"""
        try:
            config_content = {
                "server_mode": True,
                "installation_type": "server",
                "installation_date": datetime.datetime.now().isoformat(),
                "installation_path": install_dir,
                "server_settings": {
                    "port": 50908,
                    "bind_address": "0.0.0.0",
                    "max_connections": 10,
                    "timeout": 30,
                    "log_level": "INFO"
                },
                "features": {
                    "gui": True,
                    "system_tray": True,
                    "network_scanner": False,
                    "auto_start": self.auto_start.get()
                }
            }
            
            config_path = os.path.join(install_dir, "server_config.json")
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config_content, f, indent=2)
            
            self.log_message("Created server configuration file")
            
        except Exception as e:
            self.log_message(f"Failed to create server config: {e}")

    def create_server_startup_scripts(self, install_dir):
        """Create platform-specific startup scripts"""
        try:
            if platform.system() == "Windows":
                # Windows batch script
                batch_content = f'''@echo off
echo Starting Remote Time/Date Setter Pro Server...
cd /d "{install_dir}"
python server_launcher.py
if errorlevel 1 (
    echo Failed to start server
    pause
)
'''
                batch_path = os.path.join(install_dir, "start_server.bat")
                with open(batch_path, 'w', encoding='utf-8') as f:
                    f.write(batch_content)
                self.log_message("Created Windows startup script")
            else:
                # Unix shell script
                shell_content = f'''#!/bin/bash
echo "Starting Remote Time/Date Setter Pro Server..."
cd "{install_dir}"
python3 server_launcher.py
'''
                script_path = os.path.join(install_dir, "start_server.sh")
                with open(script_path, 'w', encoding='utf-8') as f:
                    f.write(shell_content)
                os.chmod(script_path, 0o755)
                self.log_message("Created Unix startup script")
                
        except Exception as e:
            self.log_message(f"Failed to create startup scripts: {e}")

    def install_python_dependencies(self):
        """Install Python dependencies"""
        try:
            self.log_message("Installing Python dependencies...")
            
            # Dependencies for both installation types
            dependencies = [
                "pystray>=0.19.5",
                "Pillow>=10.0.0"
            ]
            
            if platform.system() == "Windows":
                dependencies.extend([
                    "pywin32>=306",
                    "winshell>=0.6"
                ])
            
            successful_installs = 0
            failed_installs = 0
            
            for dependency in dependencies:
                try:
                    self.log_message(f"Installing {dependency}...")
                    
                    result = subprocess.run(
                        [sys.executable, "-m", "pip", "install", dependency, "--upgrade"],
                        capture_output=True,
                        text=True,
                        timeout=120
                    )
                    
                    if result.returncode == 0:
                        self.log_message(f"Successfully installed {dependency}")
                        successful_installs += 1
                    else:
                        self.log_message(f"Failed to install {dependency}")
                        failed_installs += 1
                        
                except subprocess.TimeoutExpired:
                    self.log_message(f"Timeout installing {dependency}")
                    failed_installs += 1
                except Exception as e:
                    self.log_message(f"Error installing {dependency}: {e}")
                    failed_installs += 1
            
            self.create_requirements_file()
            
            total_attempts = successful_installs + failed_installs
            self.log_message(f"Dependency installation complete: {successful_installs}/{total_attempts} successful")
            
            if failed_installs > 0:
                self.log_message("Some dependencies failed to install")
                
        except Exception as e:
            self.log_message(f"Error during dependency installation: {e}")
            raise

    def create_requirements_file(self):
        """Create requirements.txt file in installation directory"""
        try:
            install_dir = self.install_path.get()
            requirements_path = os.path.join(install_dir, "requirements.txt")
            
            requirements = [
                "# Remote Time/Date Setter Pro - Requirements",
                "# Generated by installer",
                "",
                "# System tray and GUI support",
                "pystray>=0.19.5",
                "Pillow>=10.0.0"
            ]
            
            if platform.system() == "Windows":
                requirements.extend([
                    "",
                    "# Windows-specific dependencies",
                    "pywin32>=306",
                    "winshell>=0.6"
                ])
            
            with open(requirements_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(requirements))
            
            self.log_message("Created requirements.txt")
            
        except Exception as e:
            self.log_message(f"Failed to create requirements.txt: {e}")

    def create_application_shortcuts(self, install_dir):
        """Create desktop and start menu shortcuts"""
        try:
            self.log_message("Creating application shortcuts...")
            
            system = platform.system()
            
            if system == "Windows":
                self.create_windows_shortcuts(install_dir)
            else:
                self.log_message(f"Shortcut creation not implemented for {system}")
                
        except Exception as e:
            self.log_message(f"Error creating shortcuts: {e}")

    def create_windows_shortcuts(self, install_dir):
        """Create Windows shortcuts"""
        try:
            try:
                import winshell
                from win32com.client import Dispatch
            except ImportError:
                self.log_message("Windows shortcut modules not available")
                return
            
            shell = Dispatch('WScript.Shell')
            desktop = winshell.desktop()
            programs = winshell.programs()
            
            if self.install_type.get() == "server":
                script_name = "server_launcher.py"
                app_name = "Remote Time Setter Pro (Server)"
            else:
                script_name = "main.py"
                app_name = "Remote Time Setter Pro"
            
            script_path = os.path.join(install_dir, script_name)
            icon_path = os.path.join(install_dir, "icon.ico")
            
            # Desktop shortcut
            desktop_shortcut = os.path.join(desktop, f"{app_name}.lnk")
            shortcut = shell.CreateShortCut(desktop_shortcut)
            shortcut.Targetpath = sys.executable
            shortcut.Arguments = f'"{script_path}"'
            shortcut.WorkingDirectory = install_dir
            shortcut.IconLocation = icon_path if os.path.exists(icon_path) else sys.executable
            shortcut.Description = f"{app_name} - Network Time Synchronization Tool"
            shortcut.save()
            
            self.log_message(f"Created desktop shortcut: {app_name}.lnk")
            
            # Start menu folder
            start_menu_folder = os.path.join(programs, "Remote Time Setter Pro")
            os.makedirs(start_menu_folder, exist_ok=True)
            
            # Start menu shortcut
            start_menu_shortcut = os.path.join(start_menu_folder, f"{app_name}.lnk")
            shortcut = shell.CreateShortCut(start_menu_shortcut)
            shortcut.Targetpath = sys.executable
            shortcut.Arguments = f'"{script_path}"'
            shortcut.WorkingDirectory = install_dir
            shortcut.IconLocation = icon_path if os.path.exists(icon_path) else sys.executable
            shortcut.Description = f"{app_name} - Network Time Synchronization Tool"
            shortcut.save()
            
            self.log_message(f"Created start menu shortcuts")
            
        except Exception as e:
            self.log_message(f"Failed to create Windows shortcuts: {e}")

    def setup_auto_start(self, install_dir):
        """Setup application to start automatically"""
        try:
            self.log_message("Setting up auto-start...")
            
            if platform.system() == "Windows":
                self.setup_windows_auto_start(install_dir)
            else:
                self.log_message(f"Auto-start not implemented for {platform.system()}")
                
        except Exception as e:
            self.log_message(f"Error setting up auto-start: {e}")

    def setup_windows_auto_start(self, install_dir):
        """Setup Windows auto-start via registry"""
        try:
            import winreg
            
            if self.install_type.get() == "server":
                script_path = os.path.join(install_dir, "server_launcher.py")
                app_name = "RemoteTimeSetterProServer"
            else:
                script_path = os.path.join(install_dir, "main.py")
                app_name = "RemoteTimeSetterPro"
            
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                               r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run", 
                               0, winreg.KEY_SET_VALUE)
            
            command = f'"{sys.executable}" "{script_path}"'
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, command)
            winreg.CloseKey(key)
            
            self.log_message("Added to Windows startup registry")
            
        except Exception as e:
            self.log_message(f"Failed to setup Windows auto-start: {e}")

    def add_to_system_path(self, install_dir):
        """Add installation directory to system PATH"""
        try:
            self.log_message("Adding to system PATH...")
            
            if platform.system() == "Windows":
                self.log_message("Windows PATH modification requires administrator privileges - skipped")
            else:
                shell_profiles = [
                    os.path.expanduser("~/.bashrc"),
                    os.path.expanduser("~/.bash_profile"), 
                    os.path.expanduser("~/.zshrc"),
                    os.path.expanduser("~/.profile")
                ]
                
                path_line = f'export PATH="{install_dir}:$PATH"'
                
                for profile in shell_profiles:
                    if os.path.exists(profile):
                        try:
                            with open(profile, 'r', encoding='utf-8') as f:
                                content = f.read()
                            
                            if install_dir not in content:
                                with open(profile, 'a', encoding='utf-8') as f:
                                    f.write(f'\n# Added by Remote Time Setter Pro installer\n')
                                    f.write(f'{path_line}\n')
                                
                                self.log_message(f"Added to PATH in {profile}")
                                break
                            else:
                                self.log_message(f"Already in PATH via {profile}")
                                break
                                
                        except Exception as e:
                            self.log_message(f"Could not modify {profile}: {e}")
                            continue
                    
        except Exception as e:
            self.log_message(f"Error adding to PATH: {e}")

    def create_installation_info(self, install_dir):
        """Create installation information file"""
        try:
            install_info = {
                "application": "Remote Time/Date Setter Pro",
                "version": "1.0.0",
                "installation_type": self.install_type.get(),
                "installation_date": datetime.datetime.now().isoformat(),
                "installation_path": install_dir,
                "installer_version": "1.0.0",
                "system_info": {
                    "platform": platform.system(),
                    "platform_release": platform.release(),
                    "python_version": sys.version.split()[0],
                    "architecture": platform.machine()
                },
                "installation_options": {
                    "create_shortcuts": self.create_shortcuts.get(),
                    "auto_start": self.auto_start.get(),
                    "install_dependencies": self.install_dependencies.get(),
                    "add_to_path": self.add_to_path.get()
                }
            }
            
            info_path = os.path.join(install_dir, "installation_info.json")
            with open(info_path, 'w', encoding='utf-8') as f:
                json.dump(install_info, f, indent=2)
            
            self.log_message("Created installation info file")
            
        except Exception as e:
            self.log_message(f"Failed to create installation info: {e}")

    def create_uninstaller(self, install_location):
        """Create an uninstaller script"""
        try:
            uninstaller_content = f'''#!/usr/bin/env python3
"""
Uninstaller for Remote Time/Date Setter Pro
"""
import os
import shutil
import platform

def uninstall():
    install_dir = r"{install_location}"
    
    print("Uninstalling Remote Time/Date Setter Pro...")
    
    if platform.system() == "Windows":
        try:
            import winshell
            desktop = winshell.desktop()
            shortcut_path = os.path.join(desktop, "Remote Time Setter Pro.lnk")
            if os.path.exists(shortcut_path):
                os.remove(shortcut_path)
                print("Removed desktop shortcut")
            
            programs = winshell.programs()
            start_menu_folder = os.path.join(programs, "Remote Time Setter Pro")
            if os.path.exists(start_menu_folder):
                shutil.rmtree(start_menu_folder)
                print("Removed start menu shortcuts")
        except:
            pass
    
    if os.path.exists(install_dir):
        try:
            shutil.rmtree(install_dir)
            print("Removed installation directory")
        except Exception as e:
            print(f"Error removing directory: {e}")
            return False
    
    print("Uninstallation complete!")
    return True

if __name__ == "__main__":
    uninstall()
    input("Press Enter to exit...")
'''
        
            uninstaller_path = os.path.join(install_location, "uninstaller.py")
            with open(uninstaller_path, 'w', encoding='utf-8') as f:
                f.write(uninstaller_content)
            
            if platform.system() == "Windows":
                batch_content = f'''@echo off
cd /d "{install_location}"
python uninstaller.py
pause
'''
                batch_path = os.path.join(install_location, "uninstall.bat")
                with open(batch_path, 'w', encoding='utf-8') as f:
                    f.write(batch_content)
            
            self.log_message("Created uninstaller")
            return True
                
        except Exception as e:
            self.log_message(f"Error creating uninstaller: {e}")
            return False

    def validate_installation(self, install_dir, is_server_only):
        """Validate that essential files are present after installation"""
        try:
            self.log_message("Validating installation...")
            
            essential_files = ["config.py", "timeserver.py"]
            
            if is_server_only:
                essential_files.append("server_launcher.py")
                validation_type = "server-only"
            else:
                essential_files.extend(["main.py", "timesettergui.py"])
                validation_type = "full"
            
            missing_files = []
            for file_name in essential_files:
                file_path = os.path.join(install_dir, file_name)
                if not os.path.exists(file_path):
                    missing_files.append(file_name)
            
            if missing_files:
                self.log_message(f"Missing essential files for {validation_type} installation:")
                for file_name in missing_files:
                    self.log_message(f"   - {file_name}")
                
                if "server_launcher.py" in missing_files and is_server_only:
                    raise Exception("Critical error: server_launcher.py was not created")
            else:
                self.log_message(f"All essential files present for {validation_type} installation")
                
        except Exception as e:
            self.log_message(f"Validation error: {e}")
            if "Critical error" in str(e):
                raise

    def update_status(self, message):
        """Update the status label"""
        if hasattr(self, 'status_label'):
            self.status_label.config(text=message)
            self.root.update()
        else:
            print(message)

    def update_progress(self, value, status):
        """Update progress bar and status"""
        self.root.after(0, lambda: self.progress.config(value=value))
        self.root.after(0, lambda: self.status_label.config(text=status))
    
    def log_message(self, message):
        """Add message to installation log"""
        log_entry = f"[INFO] {message}\n"
        self.root.after(0, lambda: self.log_text.insert(tk.END, log_entry))
        self.root.after(0, lambda: self.log_text.see(tk.END))

    def update_completion_tab(self):
        """Update completion tab with installation results"""
        install_type = "Full Installation" if self.install_type.get() == "full" else "Server Only"
        
        summary = f"""Installation Type: {install_type}
Installation Path: {self.install_path.get()}
Shortcuts Created: {'Yes' if self.create_shortcuts.get() else 'No'}
Auto-start: {'Yes' if self.auto_start.get() else 'No'}
Dependencies: {'Installed' if self.install_dependencies.get() else 'Skipped'}

Remote Time/Date Setter Pro has been successfully installed!"""
        
        self.summary_label.config(text=summary)
        self.installation_complete = True

        if hasattr(self, 'install_btn'):
            self.install_btn.config(state=tk.DISABLED, text="Installation Complete", 
                                   bg=self.colors['success'])

        if hasattr(self, 'status_label'):
            self.status_label.config(text="Installation completed successfully!")
        
        self.notebook.select(self.notebook.index("end") - 1)
        self.update_navigation()

    def enable_navigation(self):
        """Re-enable navigation buttons"""
        try:
            self.prev_btn.config(state=tk.NORMAL)
            self.next_btn.config(state=tk.NORMAL)

            if hasattr(self, 'install_btn') and not self.installation_complete:
                self.install_btn.config(state=tk.NORMAL, text="Start Installation")
            
            self.update_navigation()
        except Exception as e:
            print(f"Error enabling navigation: {e}")

    def launch_application(self):
        """Launch the installed application based on installation type"""
        try:
            install_dir = self.install_path.get()
            install_type = self.install_type.get()
        
            if install_type == "server":
                script_path = os.path.join(install_dir, "server_launcher.py")
                script_name = "Server Launcher"
            else:
                script_path = os.path.join(install_dir, "main.py")
                script_name = "Main Application"
        
            if os.path.exists(script_path):
                subprocess.Popen([sys.executable, script_path], cwd=install_dir)
                self.log_message(f"Launched {script_name} from {script_path}")
            
                if install_type == "server":
                    messagebox.showinfo("Server Launched", 
                                   "Time server has been started!\n\n"
                                   "The server will run in a GUI window with system tray support.\n"
                                   "Other computers can now connect to set their time.")
                else:
                    messagebox.showinfo("Application Launched", 
                                   "Remote Time/Date Setter Pro has been launched!\n\n"
                                   "You can now use all features including GUI, "
                                   "network scanning, and system tray.")
            else:
                error_msg = f"Application files not found!\n\nExpected: {script_path}"
                messagebox.showerror("Launch Error", error_msg)
                self.log_message(f"Launch failed: {script_path} not found")
        
        except Exception as e:
            error_msg = f"Could not launch application: {str(e)}"
            messagebox.showerror("Launch Error", error_msg)
            self.log_message(f"Launch error: {e}")

    def finish_installation(self):
        """Finish installation and close installer"""
        self.root.quit()
        self.root.destroy()

    def cancel_installation(self):
        """Cancel installation"""
        if messagebox.askyesno("Cancel Installation", "Are you sure you want to cancel the installation?"):
            self.installation_cancelled = True
            self.root.quit()
            self.root.destroy()

    def on_window_resize(self, event):
        """Handle window resize to ensure navigation stays visible"""
        if event.widget == self.root:
            width = self.root.winfo_width()
            height = self.root.winfo_height()
            
            min_height = 550
            if height < min_height:
                self.root.geometry(f"{width}x{min_height}")

    # Add these methods to the InstallerGUI class in fixed_installer.py

def create_icons_and_register_system(self, install_dir):
    """Comprehensive icon creation and system registration"""
    try:
        self.update_progress(65, "Creating application icons...")
        self.log_message("Creating comprehensive icon system...")
        
        # 1. Create taskbar icons
        success_icons = self.create_comprehensive_icons(install_dir)
        if success_icons:
            self.log_message("Taskbar icons created successfully")
        else:
            self.log_message("Warning: Some icon creation failed")
        
        # 2. Register with Task Manager (Windows only)
        if platform.system() == "Windows":
            self.update_progress(70, "Registering with Task Manager...")
            success_task_manager = self.register_with_task_manager(install_dir)
            if success_task_manager:
                self.log_message("Applications registered with Task Manager")
            else:
                self.log_message("Warning: Task Manager registration partially failed")
        
        # 3. Set up system integration
        self.update_progress(75, "Setting up system integration...")
        self.setup_system_integration(install_dir)
        
        return True
        
    except Exception as e:
        self.log_message(f"Error in icon and system registration: {e}")
        return False

def create_comprehensive_icons(self, install_dir):
    """Create all necessary icons for the applications"""
    try:
        from PIL import Image, ImageDraw
        import math
        
        # Create base icons in multiple sizes
        sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
        
        # Create main application icon (blue clock)
        main_icon_base = self.create_main_app_icon(256)
        
        # Create server icon (green server)
        server_icon_base = self.create_server_app_icon(256)
        
        created_files = []
        
        # Save main application icons
        if platform.system() == "Windows":
            # Create ICO file with multiple sizes
            ico_path = os.path.join(install_dir, "app_icon.ico")
            main_icon_base.save(ico_path, format='ICO', sizes=sizes)
            created_files.append(ico_path)
            self.log_message(f"Created main app ICO: {ico_path}")
        
        # Save individual PNG files
        for width, height in sizes:
            resized = main_icon_base.resize((width, height), Image.Resampling.LANCZOS)
            png_path = os.path.join(install_dir, f"icon_{width}x{height}.png")
            resized.save(png_path, format='PNG')
            created_files.append(png_path)
        
        # Save server icons
        if platform.system() == "Windows":
            server_ico_path = os.path.join(install_dir, "server_icon.ico")
            server_icon_base.save(server_ico_path, format='ICO', sizes=sizes)
            created_files.append(server_ico_path)
            self.log_message(f"Created server ICO: {server_ico_path}")
        
        for width, height in sizes:
            server_resized = server_icon_base.resize((width, height), Image.Resampling.LANCZOS)
            server_png_path = os.path.join(install_dir, f"server_icon_{width}x{height}.png")
            server_resized.save(server_png_path, format='PNG')
            created_files.append(server_png_path)
        
        self.log_message(f"Created {len(created_files)} icon files")
        return len(created_files) > 0
        
    except Exception as e:
        self.log_message(f"Error creating icons: {e}")
        return False

def create_main_app_icon(self, size):
    """Create the main application icon (blue clock)"""
    from PIL import Image, ImageDraw
    import math
    
    image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    center = size // 2
    radius = size // 2 - size // 8
    
    # Clock face (blue theme)
    draw.ellipse([center - radius, center - radius, center + radius, center + radius], 
                fill=(25, 118, 210, 255), outline=(13, 71, 161, 255), width=max(1, size // 32))
    
    # Inner white face
    inner_radius = radius - size // 16
    draw.ellipse([center - inner_radius, center - inner_radius, 
                 center + inner_radius, center + inner_radius], 
                fill=(255, 255, 255, 255))
    
    # Clock hands
    hand_width = max(1, size // 32)
    
    # Hour hand (2 o'clock)
    hour_length = inner_radius * 0.5
    hour_angle = math.radians(-60)
    hour_x = center + hour_length * math.sin(hour_angle)
    hour_y = center - hour_length * math.cos(hour_angle)
    draw.line([center, center, hour_x, hour_y], fill=(37, 99, 235, 255), width=hand_width * 2)
    
    # Minute hand (3 o'clock)
    minute_length = inner_radius * 0.75
    minute_angle = math.radians(90)
    minute_x = center + minute_length * math.sin(minute_angle)
    minute_y = center - minute_length * math.cos(minute_angle)
    draw.line([center, center, minute_x, minute_y], fill=(37, 99, 235, 255), width=hand_width)
    
    # Hour markers
    for hour in range(12):
        angle = math.radians(hour * 30 - 90)
        outer_x = center + (inner_radius - 8) * math.cos(angle)
        outer_y = center + (inner_radius - 8) * math.sin(angle)
        inner_x = center + (inner_radius - 15) * math.cos(angle)
        inner_y = center + (inner_radius - 15) * math.sin(angle)
        
        width = hand_width * 2 if hour % 3 == 0 else hand_width
        draw.line([inner_x, inner_y, outer_x, outer_y], fill=(37, 99, 235, 255), width=width)
    
    # Center dot
    dot_radius = max(2, size // 32)
    draw.ellipse([center - dot_radius, center - dot_radius, 
                 center + dot_radius, center + dot_radius], 
                fill=(37, 99, 235, 255))
    
    return image

def create_server_app_icon(self, size):
    """Create the server application icon (green server)"""
    from PIL import Image, ImageDraw
    
    image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    center = size // 2
    radius = size // 2 - size // 8
    
    # Server background (green theme)
    draw.ellipse([center - radius, center - radius, center + radius, center + radius], 
                fill=(46, 125, 50, 255), outline=(27, 94, 32, 255), width=max(1, size // 32))
    
    # Inner light background
    inner_radius = radius - size // 16
    draw.ellipse([center - inner_radius, center - inner_radius, 
                 center + inner_radius, center + inner_radius], 
                fill=(200, 230, 201, 255))
    
    # Server rack
    rack_width = inner_radius * 1.2
    rack_height = inner_radius * 1.0
    box_height = rack_height // 3
    box_width = rack_width * 0.7
    
    for i in range(3):
        box_y = center - rack_height // 2 + i * (box_height + size // 48)
        box_x = center - box_width // 2
        
        # Server box
        draw.rectangle([box_x, box_y, box_x + box_width, box_y + box_height], 
                      fill=(76, 175, 80, 255), outline=(46, 125, 50, 255), width=1)
        
        # LED indicators
        led_size = max(1, size // 48)
        for j in range(2):
            led_x = box_x + box_width - led_size * (3 + j * 2)
            led_y = box_y + box_height // 2 - led_size // 2
            color = (255, 193, 7, 255) if j == 0 else (244, 67, 54, 255)
            draw.ellipse([led_x, led_y, led_x + led_size, led_y + led_size], fill=color)
    
    return image

def register_with_task_manager(self, install_dir):
    """Register applications with Windows Task Manager"""
    try:
        if platform.system() != "Windows":
            return False
        
        import winreg
        success_count = 0
        
        # Register main application
        try:
            self.register_main_app_task_manager(install_dir)
            success_count += 1
            self.log_message("Main application registered with Task Manager")
        except Exception as e:
            self.log_message(f"Failed to register main app: {e}")
        
        # Register server application  
        try:
            self.register_server_app_task_manager(install_dir)
            success_count += 1
            self.log_message("Server application registered with Task Manager")
        except Exception as e:
            self.log_message(f"Failed to register server app: {e}")
        
        return success_count > 0
        
    except Exception as e:
        self.log_message(f"Task Manager registration error: {e}")
        return False

def register_main_app_task_manager(self, install_dir):
    """Register main application with Task Manager"""
    import winreg
    
    # Application path registration
    app_key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\RemoteTimeSetterPro.exe"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, app_key) as key:
        python_exe = sys.executable
        main_script = os.path.join(install_dir, "main.py")
        cmd_line = f'"{python_exe}" "{main_script}"'
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, cmd_line)
        winreg.SetValueEx(key, "Path", 0, winreg.REG_SZ, install_dir)
    
    # Uninstall registration
    uninstall_key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\RemoteTimeSetterPro"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, uninstall_key) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, "Remote Time/Date Setter Pro")
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, "1.0.0")
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, "HashcomGhana")
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, install_dir)
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, 
                         os.path.join(install_dir, "app_icon.ico"))
        winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, 
                         os.path.join(install_dir, "uninstall.bat"))
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)
    
    # Task Manager friendly name
    app_info_key = r"SOFTWARE\Classes\Applications\RemoteTimeSetterPro.exe"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, app_info_key) as key:
        winreg.SetValueEx(key, "FriendlyAppName", 0, winreg.REG_SZ, 
                         "Remote Time/Date Setter Pro")
        winreg.SetValueEx(key, "ApplicationDescription", 0, winreg.REG_SZ, 
                         "Network Time Synchronization - Full Application")

def register_server_app_task_manager(self, install_dir):
    """Register server application with Task Manager"""
    import winreg
    
    # Server application path
    app_key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\RemoteTimeSetterServer.exe"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, app_key) as key:
        python_exe = sys.executable
        server_script = os.path.join(install_dir, "server_launcher.py")
        cmd_line = f'"{python_exe}" "{server_script}"'
        winreg.SetValueEx(key, "", 0, winreg.REG_SZ, cmd_line)
        winreg.SetValueEx(key, "Path", 0, winreg.REG_SZ, install_dir)
    
    # Server uninstall entry
    uninstall_key = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\RemoteTimeSetterServer"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, uninstall_key) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, "Remote Time Setter Pro Server")
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, "1.0.0")
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, "HashcomGhana")
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, install_dir)
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, 
                         os.path.join(install_dir, "server_icon.ico"))
        winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, 
                         os.path.join(install_dir, "uninstall.bat"))
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)
    
    # Task Manager friendly name
    app_info_key = r"SOFTWARE\Classes\Applications\RemoteTimeSetterServer.exe"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, app_info_key) as key:
        winreg.SetValueEx(key, "FriendlyAppName", 0, winreg.REG_SZ, 
                         "Remote Time Setter Pro Server")
        winreg.SetValueEx(key, "ApplicationDescription", 0, winreg.REG_SZ, 
                         "Network Time Synchronization Server - Service Mode")

def setup_system_integration(self, install_dir):
    """Set up additional system integration"""
    try:
        # Create process identification wrappers
        self.create_process_wrappers(install_dir)
        
        # Create desktop integration files
        self.create_desktop_integration(install_dir)
        
        self.log_message("System integration setup completed")
        
    except Exception as e:
        self.log_message(f"System integration setup error: {e}")

def create_process_wrappers(self, install_dir):
    """Create wrapper scripts for better process identification"""
    try:
        # Main application wrapper
        main_wrapper = f'''@echo off
title Remote Time/Date Setter Pro - Main Application
cd /d "{install_dir}"
python main.py %*
'''
        main_wrapper_path = os.path.join(install_dir, "RemoteTimeSetterPro.bat")
        with open(main_wrapper_path, 'w', encoding='utf-8') as f:
            f.write(main_wrapper)
        
        # Server wrapper
        server_wrapper = f'''@echo off
title Remote Time Setter Pro Server - Service Mode  
cd /d "{install_dir}"
python server_launcher.py %*
'''
        server_wrapper_path = os.path.join(install_dir, "RemoteTimeSetterServer.bat")
        with open(server_wrapper_path, 'w', encoding='utf-8') as f:
            f.write(server_wrapper)
        
        self.log_message("Process wrapper scripts created")
        
    except Exception as e:
        self.log_message(f"Error creating process wrappers: {e}")

def create_desktop_integration(self, install_dir):
    """Create desktop integration files"""
    try:
        integration_info = {
            "application": "Remote Time/Date Setter Pro",
            "version": "1.0.0",
            "icons_created": [
                "app_icon.ico", "server_icon.ico",
                "icon_16x16.png", "icon_32x32.png", "icon_48x48.png",
                "icon_64x64.png", "icon_128x128.png", "icon_256x256.png"
            ],
            "wrappers_created": [
                "RemoteTimeSetterPro.bat",
                "RemoteTimeSetterServer.bat"
            ],
            "task_manager_registered": platform.system() == "Windows"
        }
        
        integration_path = os.path.join(install_dir, "system_integration.json")
        with open(integration_path, 'w', encoding='utf-8') as f:
            import json
            json.dump(integration_info, f, indent=2)
        
        self.log_message("Desktop integration files created")
        
    except Exception as e:
        self.log_message(f"Error creating desktop integration: {e}")

    # Modify the install_application method to include the new functionality
    def install_application_with_icons(self):
        """Enhanced installation logic with icons and system registration"""
        try:
            self.update_progress(0, "Starting installation...")
            self.log_message("Starting Remote Time/Date Setter Pro installation")

            install_dir = self.install_path.get()
            os.makedirs(install_dir, exist_ok=True)

            self.update_progress(20, "Copying application files...")
            self.copy_application_files(install_dir)

            if self.install_dependencies.get():
                self.update_progress(40, "Installing Python dependencies...")
                self.install_python_dependencies()

    

def main():
    """Main function to run the installer"""
    root = tk.Tk()
    app = InstallerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()