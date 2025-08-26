#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro Installer - Enhanced Version
Features:
1. Window icon creation for GUI launcher
2. Taskbar icon support for full and server programs
3. Task manager registration for both programs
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

class EnhancedInstallerGUI:
    """Enhanced installer with icon and registration features"""

    def __init__(self, root):
        self.root = root
        self.root.title("Remote Time/Date Setter Pro - Enhanced Installer")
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
        self.register_in_task_manager = tk.BooleanVar(value=True)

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
        self.center_window()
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
                               text="Remote Time/Date Setter Pro - Enhanced Installer",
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

        self.update_navigation()
        self.notebook.select(0)

    def create_welcome_tab(self):
        """Create welcome tab with enhanced features list"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Welcome")

        welcome_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        welcome_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        icon_label = tk.Label(welcome_frame, text="⏰",
                              font=tkFont.Font(size=48),
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['accent'])
        icon_label.pack(pady=(0, 15))

        welcome_text = """Welcome to Remote Time/Date Setter Pro Enhanced Installer!

This installer will set up Remote Time/Date Setter Pro with enhanced features:
• Full Installation - Complete GUI application with system tray
• Server Only - Professional server GUI with system tray support
• Automatic icon generation for all components
• Task Manager registration for easy service management
• Enhanced shortcuts with proper icons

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

        tk.Radiobutton(full_frame, text="🖥️ Full Installation (Recommended)",
                      variable=self.install_type, value="full",
                      font=self.fonts['heading'],
                      bg=self.colors['bg_primary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, padx=15)

        full_desc = "Complete GUI • Network scanner • System tray • Task manager integration"
        tk.Label(full_frame, text=full_desc,
                font=self.fonts['body'],
                bg=self.colors['bg_primary'],
                fg=self.colors['text_secondary'],
                justify=tk.LEFT).pack(anchor=tk.W, padx=30, pady=(3, 0))

        # Server only
        server_frame = tk.Frame(type_frame, bg=self.colors['bg_primary'], relief=tk.RAISED, bd=2)
        server_frame.pack(fill=tk.X, pady=8, padx=5, ipady=12)

        tk.Radiobutton(server_frame, text="🖧 Server Only",
                       variable=self.install_type, value="server",
                       font=self.fonts['heading'],
                       bg=self.colors['bg_primary'],
                       fg=self.colors['text_primary']).pack(anchor=tk.W, padx=15)

        server_desc = "Professional server GUI • System tray • Task manager integration • Minimal resources"
        tk.Label(server_frame, text=server_desc,
                font=self.fonts['body'],
                bg=self.colors['bg_primary'],
                fg=self.colors['text_secondary'],
                justify=tk.LEFT).pack(anchor=tk.W, padx=30, pady=(3, 0))

    def create_options_tab(self):
        """Create installation options tab with enhanced options"""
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

        tk.Checkbutton(options_frame, text="Create desktop shortcuts with icons",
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

        tk.Checkbutton(options_frame, text="Register in Task Manager (Windows Services)",
                      variable=self.register_in_task_manager,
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

        check_btn = tk.Button(deps_frame, text="🔧 Check Dependencies",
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

        self.install_btn = tk.Button(install_button_frame, text="🚀 Start Enhanced Installation",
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
        
        self.completion_label = tk.Label(content_frame, text="Enhanced Installation Complete!",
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
        
        self.launch_btn = tk.Button(action_frame, text="🚀 Launch Application",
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
                summary_text = f"""Enhanced Installation Summary:
Type: {install_type}
Path: {self.install_path.get()}
Shortcuts: {'Yes (with icons)' if self.create_shortcuts.get() else 'No'}
Dependencies: {'Yes' if self.install_dependencies.get() else 'No'}
Auto-start: {'Yes' if self.auto_start.get() else 'No'}
Task Manager: {'Yes' if self.register_in_task_manager.get() else 'No'}"""
                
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

                required_mb = 75 if self.install_type.get() == "server" else 200
                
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
            ("pystray", "System Tray"),
            ("Pillow", "Image Processing"),
        ]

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
        """Start the enhanced installation process"""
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
        """Main enhanced installation logic"""
        try:
            self.update_progress(0, "Starting enhanced installation...")
            self.log_message("Starting Remote Time/Date Setter Pro Enhanced Installation")

            install_dir = self.install_path.get()
            self.log_message(f"Creating installation directory: {install_dir}")
            os.makedirs(install_dir, exist_ok=True)

            # 1. Create window icons first
            self.update_progress(10, "Creating application icons...")
            self.create_application_icons(install_dir)

            # 2. Copy application files
            self.update_progress(25, "Copying application files...")
            self.copy_application_files(install_dir)

            # 3. Install dependencies
            if self.install_dependencies.get():
                self.update_progress(40, "Installing Python dependencies...")
                self.install_python_dependencies()
            else:
                self.log_message("Skipping Python dependencies installation")
            
            # 4. Create enhanced GUI launcher
            self.update_progress(55, "Creating enhanced GUI launcher...")
            self.create_enhanced_gui_launcher(install_dir)
            
            # 5. Create shortcuts with icons
            if self.create_shortcuts.get():
                self.update_progress(70, "Creating shortcuts with icons...")
                self.create_application_shortcuts(install_dir)
            else:
                self.log_message("Skipping shortcut creation")
            
            # 6. Register in task manager
            if self.register_in_task_manager.get():
                self.update_progress(80, "Registering in Task Manager...")
                self.register_in_task_manager_func(install_dir)
            else:
                self.log_message("Skipping Task Manager registration")
            
            # 7. Setup auto-start
            if self.auto_start.get():
                self.update_progress(90, "Setting up auto-start...")
                self.setup_auto_start(install_dir)
            else:
                self.log_message("Skipping auto-start setup")

            # 8. Add to PATH
            if self.add_to_path.get():
                self.update_progress(95, "Adding to system PATH...")
                self.add_to_system_path(install_dir)
            else:
                self.log_message("Skipping PATH addition")

            # 9. Finalize
            self.update_progress(100, "Enhanced installation complete!")
            self.log_message("🎉 Enhanced installation completed successfully!")
            self.log_message("Features installed:")
            self.log_message("  ✓ Application icons created")
            self.log_message("  ✓ Enhanced GUI launcher with system tray")
            if self.register_in_task_manager.get():
                self.log_message("  ✓ Task Manager registration")
            self.log_message("  ✓ Professional shortcuts with icons")

            self.root.after(0, self.update_completion_tab)

        except Exception as e:
            self.log_message(f"❌ Enhanced installation failed: {str(e)}")
            self.update_progress(0, f"Installation failed: {str(e)}")
            messagebox.showerror("Installation Error", f"Enhanced installation failed: {str(e)}")
        finally:
            self.root.after(0, self.enable_navigation)

    def create_application_icons(self, install_dir):
        """Create professional application icons for window and taskbar"""
        try:
            self.log_message("🎨 Creating application icons...")
            
            # Import PIL for better icon creation
            try:
                from PIL import Image, ImageDraw, ImageFont
                PIL_AVAILABLE = True
            except ImportError:
                PIL_AVAILABLE = False
                self.log_message("⚠️ PIL not available, using basic icon creation")
            
            if PIL_AVAILABLE:
                self.create_professional_icons_pil(install_dir)
            else:
                self.create_basic_icons_tkinter(install_dir)
                
            self.log_message("✅ Application icons created successfully")
            
        except Exception as e:
            self.log_message(f"❌ Error creating icons: {e}")
            # Don't fail installation for icon creation issues
            
    def create_professional_icons_pil(self, install_dir):
        """Create professional icons using PIL"""
        from PIL import Image, ImageDraw
        import math
        
        # Create different sizes for different purposes
        sizes = [
            (16, 16),    # Small taskbar icon
            (32, 32),    # Medium taskbar icon
            (48, 48),    # Large taskbar icon
            (64, 64),    # High DPI taskbar icon
            (128, 128),  # High resolution icon
            (256, 256)   # Maximum resolution icon
        ]
        
        for size in sizes:
            width, height = size
            
            # Create image with transparency
            image = Image.new('RGBA', (width, height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)
            
            # Clock face design
            center_x, center_y = width // 2, height // 2
            radius = min(width, height) // 2 - 4
            
            # Outer circle (clock face) - blue gradient effect
            outer_color = (37, 99, 235, 255)  # Blue
            inner_color = (59, 130, 246, 255)  # Lighter blue
            
            # Draw filled circle
            draw.ellipse(
                [center_x - radius, center_y - radius, 
                 center_x + radius, center_y + radius],
                fill=outer_color,
                outline=(30, 64, 175, 255),
                width=max(1, width // 32)
            )
            
            # Inner highlight circle
            inner_radius = radius - max(2, width // 16)
            draw.ellipse(
                [center_x - inner_radius, center_y - inner_radius,
                 center_x + inner_radius, center_y + inner_radius],
                fill=inner_color,
                outline=(96, 165, 250, 255),
                width=1
            )
            
            # Clock hands
            hand_width = max(1, width // 20)
            
            # Hour hand (pointing to ~10 o'clock)
            hour_length = radius * 0.5
            hour_x = center_x + hour_length * math.cos(math.radians(300))  # 10 o'clock
            hour_y = center_y + hour_length * math.sin(math.radians(300))
            draw.line([center_x, center_y, hour_x, hour_y], 
                     fill=(255, 255, 255, 255), width=hand_width + 1)
            
            # Minute hand (pointing to ~2 o'clock) 
            minute_length = radius * 0.75
            minute_x = center_x + minute_length * math.cos(math.radians(60))  # 2 o'clock
            minute_y = center_y + minute_length * math.sin(math.radians(60))
            draw.line([center_x, center_y, minute_x, minute_y], 
                     fill=(255, 255, 255, 255), width=hand_width)
            
            # Hour markers
            marker_length = radius // 8
            for hour in range(12):
                angle = hour * 30 - 90  # Start from 12 o'clock
                outer_x = center_x + (radius - 2) * math.cos(math.radians(angle))
                outer_y = center_y + (radius - 2) * math.sin(math.radians(angle))
                inner_x = center_x + (radius - marker_length - 2) * math.cos(math.radians(angle))
                inner_y = center_y + (radius - marker_length - 2) * math.sin(math.radians(angle))
                
                marker_width = 2 if hour % 3 == 0 else 1  # Thicker for 12, 3, 6, 9
                draw.line([inner_x, inner_y, outer_x, outer_y], 
                         fill=(255, 255, 255, 255), width=marker_width)
            
            # Center dot
            dot_radius = max(2, width // 32)
            draw.ellipse(
                [center_x - dot_radius, center_y - dot_radius,
                 center_x + dot_radius, center_y + dot_radius],
                fill=(255, 255, 255, 255)
            )
            
            # Save PNG version
            png_path = os.path.join(install_dir, f"icon_{width}x{height}.png")
            image.save(png_path, 'PNG')
        
        # Create Windows ICO file with multiple sizes
        if platform.system() == "Windows":
            ico_path = os.path.join(install_dir, "icon.ico")
            
            # Collect all images for ICO
            images = []
            for size in sizes:
                width, height = size
                png_path = os.path.join(install_dir, f"icon_{width}x{height}.png")
                if os.path.exists(png_path):
                    images.append(Image.open(png_path))
            
            # Save as ICO
            if images:
                images[0].save(ico_path, format='ICO', sizes=[img.size for img in images])
                self.log_message(f"✅ Created Windows ICO file with {len(images)} sizes")
        
        # Create main icon.png (256x256 for primary use)
        main_icon_path = os.path.join(install_dir, "icon.png")
        if os.path.exists(os.path.join(install_dir, "icon_256x256.png")):
            shutil.copy2(os.path.join(install_dir, "icon_256x256.png"), main_icon_path)

    def create_basic_icons_tkinter(self, install_dir):
        """Create basic icons using tkinter (fallback)"""
        import tkinter as tk
        from tkinter import PhotoImage
        import math
        
        # Create temporary root window
        temp_root = tk.Tk()
        temp_root.withdraw()
        
        # Create a basic 64x64 icon
        size = 64
        icon = PhotoImage(width=size, height=size)
        
        # Fill background
        for x in range(size):
            for y in range(size):
                icon.put("#f0f4f8", (x, y))
        
        # Draw simple clock design
        center_x, center_y = size // 2, size // 2
        radius = size // 2 - 4
        
        def put_pixel(img, x, y, color):
            if 0 <= x < size and 0 <= y < size:
                img.put(color, (x, y))
        
        # Draw filled circle
        for x in range(size):
            for y in range(size):
                dx = x - center_x
                dy = y - center_y
                if dx*dx + dy*dy <= radius*radius:
                    put_pixel(icon, x, y, "#2563eb")
        
        # Draw circle outline
        for angle in range(360):
            x = int(center_x + radius * math.cos(math.radians(angle)))
            y = int(center_y + radius * math.sin(math.radians(angle)))
            put_pixel(icon, x, y, "#1d4ed8")
        
        # Draw clock hands
        # Hour hand
        for i in range(int(radius * 0.6)):
            x = int(center_x + i * math.cos(math.radians(300)) * 0.6)
            y = int(center_y + i * math.sin(math.radians(300)) * 0.6)
            put_pixel(icon, x, y, "#ffffff")
            put_pixel(icon, x+1, y, "#ffffff")
        
        # Minute hand
        for i in range(int(radius * 0.8)):
            x = int(center_x + i * math.cos(math.radians(60)) * 0.8)
            y = int(center_y + i * math.sin(math.radians(60)) * 0.8)
            put_pixel(icon, x, y, "#ffffff")
        
        # Save as PNG
        png_path = os.path.join(install_dir, "icon.png")
        icon.write(png_path, format="png")
        
        # Create ICO for Windows
        if platform.system() == "Windows":
            ico_path = os.path.join(install_dir, "icon.ico")
            icon.write(ico_path, format="png")  # Basic fallback
        
        temp_root.destroy()
        self.log_message("✅ Created basic icon files")

    def create_enhanced_gui_launcher(self, install_dir):
        """Create enhanced GUI launcher with window icon support"""
        try:
            self.log_message("🖥️ Creating enhanced GUI launcher...")
            
            if self.install_type.get() == "server":
                launcher_content = self.get_enhanced_server_launcher_content(install_dir)
                launcher_path = os.path.join(install_dir, "server_launcher.py")
            else:
                launcher_content = self.get_enhanced_full_launcher_content(install_dir)
                launcher_path = os.path.join(install_dir, "main_enhanced.py")
            
            with open(launcher_path, 'w', encoding='utf-8') as f:
                f.write(launcher_content)
            
            if platform.system() != "Windows":
                os.chmod(launcher_path, 0o755)
            
            self.log_message("✅ Enhanced GUI launcher created with icon support")
            
        except Exception as e:
            self.log_message(f"❌ Failed to create enhanced GUI launcher: {e}")
            raise

    def get_enhanced_server_launcher_content(self, install_dir):
        """Get enhanced server launcher content with window icon"""
        return f'''#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro - Enhanced Server Launcher
Professional GUI interface with window icons and taskbar integration
"""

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

# Add current directory to path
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
    print(f"Error importing modules: {{e}}")
    sys.exit(1)

class EnhancedServerLauncherGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Remote Time/Date Setter Pro - Enhanced Server")
        self.root.minsize(500, 700)
        self.root.resizable(True, True)
        
        # Set window icon with fallback
        self.set_window_icon()
        
        self.server = None
        self.server_thread = None
        self.running = False
        self.start_time = None
        self.connection_count = 0
        
        self.tray_icon = None
        self.minimize_to_tray = True
        self.show_tray_notifications = True

        self.colors = {{
            'bg_primary': "#f0f4f8",
            'bg_secondary': '#ffffff',
            'bg_tertiary': "#e2e8f0",
            'accent': '#2563eb',
            'success': '#10b981',
            'error': '#ef4444',
            'warning': '#f59e0b',
            'text_primary': "#1f2937",
            'text_secondary': "#6b7280"
        }}
        
        self.root.configure(bg=self.colors['bg_primary'])
        
        # Configure window icon in taskbar
        if platform.system() == "Windows":
            try:
                self.root.iconbitmap(default=os.path.join(current_dir, "icon.ico"))
            except:
                pass
        
        self.setup_logging()
        self.create_gui()
        
        if TRAY_AVAILABLE:
            self.setup_system_tray()
        
        self.setup_signal_handlers()
        self.update_status_display()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        if TRAY_AVAILABLE:
            self.root.bind("<Unmap>", self.on_minimize)
    
    def set_window_icon(self):
        """Set window icon with multiple fallback options"""
        icon_files = [
            os.path.join(current_dir, "icon.ico"),
            os.path.join(current_dir, "icon.png"),
            os.path.join(current_dir, "icon_64x64.png"),
            os.path.join(current_dir, "icon_32x32.png")
        ]
        
        for icon_file in icon_files:
            if os.path.exists(icon_file):
                try:
                    if icon_file.endswith('.ico') and platform.system() == "Windows":
                        self.root.iconbitmap(icon_file)
                        break
                    elif icon_file.endswith('.png'):
                        # Convert PNG to PhotoImage for non-Windows or fallback
                        try:
                            from PIL import Image, ImageTk
                            pil_image = Image.open(icon_file)
                            pil_image = pil_image.resize((32, 32), Image.Resampling.LANCZOS)
                            photo_icon = ImageTk.PhotoImage(pil_image)
                            self.root.iconphoto(True, photo_icon)
                            # Keep a reference to prevent garbage collection
                            self.icon_reference = photo_icon
                            break
                        except ImportError:
                            # Fallback to tkinter PhotoImage
                            try:
                                icon = tk.PhotoImage(file=icon_file)
                                self.root.iconphoto(True, icon)
                                self.icon_reference = icon
                                break
                            except:
                                continue
                except Exception as e:
                    print(f"Could not set icon {{icon_file}}: {{e}}")
                    continue
    
    def setup_logging(self):
        log_dir = os.path.join(current_dir, "logs")
        os.makedirs(log_dir, exist_ok=True)
        self.log_file = os.path.join(log_dir, "enhanced_server.log")
        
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
        
        # Title section with icon
        title_frame = tk.Frame(main_frame, bg=self.colors['bg_primary'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Try to add icon to title
        try:
            icon_path = os.path.join(current_dir, "icon_32x32.png")
            if os.path.exists(icon_path):
                from PIL import Image, ImageTk
                pil_image = Image.open(icon_path)
                pil_image = pil_image.resize((24, 24), Image.Resampling.LANCZOS)
                title_icon = ImageTk.PhotoImage(pil_image)
                
                title_icon_label = tk.Label(title_frame, image=title_icon, bg=self.colors['bg_primary'])
                title_icon_label.pack(side=tk.LEFT, padx=(0, 10))
                title_icon_label.image = title_icon  # Keep reference
        except:
            pass
        
        title_label = tk.Label(title_frame, 
                              text="Enhanced Remote Time Server Pro",
                              font=tkFont.Font(family='Segoe UI', size=18, weight='bold'),
                              bg=self.colors['bg_primary'],
                              fg=self.colors['text_primary'])
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = tk.Label(main_frame,
                                 text="Professional Network Time Synchronization Server with Icons",
                                 font=tkFont.Font(family='Segoe UI', size=10),
                                 bg=self.colors['bg_primary'],
                                 fg=self.colors['text_secondary'])
        subtitle_label.pack(pady=(0, 15))
        
        # Status section
        self.create_status_section(main_frame)
        
        # Controls section
        self.create_controls_section(main_frame)
        
        # Tray options
        if TRAY_AVAILABLE:
            self.create_tray_options_section(main_frame)
        
        # Log section
        self.create_log_section(main_frame)
    
    def create_status_section(self, parent):
        status_frame = tk.Frame(parent, bg=self.colors['bg_secondary'], relief=tk.RAISED, bd=2)
        status_frame.pack(fill=tk.X, pady=(0, 15), ipady=15)
        
        status_header = tk.Label(status_frame,
                               text="🖥️ Server Status",
                               font=tkFont.Font(family='Segoe UI', size=12, weight='bold'),
                               bg=self.colors['bg_secondary'],
                               fg=self.colors['text_primary'])
        status_header.pack(pady=(0, 10))
        
        indicators_frame = tk.Frame(status_frame, bg=self.colors['bg_secondary'])
        indicators_frame.pack(fill=tk.X, padx=20)
        
        self.create_status_row(indicators_frame, "Status:", "● STOPPED", 'status_indicator', self.colors['error'])
        self.create_status_row(indicators_frame, "Port:", f"{{SERVER_PORT}}", 'port_label', self.colors['text_primary'])
        self.create_status_row(indicators_frame, "Uptime:", "00:00:00", 'uptime_label', self.colors['text_primary'])
    
    def create_status_row(self, parent, label_text, value_text, attr_name, color):
        row = tk.Frame(parent, bg=self.colors['bg_secondary'])
        row.pack(fill=tk.X, pady=5)
        
        tk.Label(row, text=label_text, 
                font=tkFont.Font(family='Segoe UI', size=10, weight='bold'),
                bg=self.colors['bg_secondary'], fg=self.colors['text_secondary']).pack(side=tk.LEFT)
        
        label = tk.Label(row, text=value_text,
                        font=tkFont.Font(family='Segoe UI', size=10, weight='bold'),
                        bg=self.colors['bg_secondary'], fg=color)
        label.pack(side=tk.LEFT, padx=(10, 0))
        
        setattr(self, attr_name, label)
    
    def create_controls_section(self, parent):
        controls_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        controls_frame.pack(fill=tk.X, pady=(0, 15))
        
        button_frame = tk.Frame(controls_frame, bg=self.colors['bg_primary'])
        button_frame.pack()
        
        self.start_button = tk.Button(button_frame, text="🚀 Start Server",
                                    command=self.start_server,
                                    font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                                    bg=self.colors['success'], fg='white',
                                    relief=tk.RAISED, bd=3, padx=20, pady=10)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(button_frame, text="⏹️ Stop Server",
                                   command=self.stop_server,
                                   font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                                   bg=self.colors['error'], fg='white',
                                   relief=tk.RAISED, bd=3, padx=20, pady=10,
                                   state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        if TRAY_AVAILABLE:
            self.minimize_button = tk.Button(button_frame, text="📍 Minimize to Tray",
                                           command=self.minimize_to_tray_now,
                                           font=tkFont.Font(family='Segoe UI', size=10),
                                           bg=self.colors['accent'], fg='white',
                                           relief=tk.RAISED, bd=2, padx=15, pady=8)
            self.minimize_button.pack(side=tk.RIGHT, padx=5)
    
    def create_tray_options_section(self, parent):
        if not TRAY_AVAILABLE:
            return
            
        tray_frame = tk.Frame(parent, bg=self.colors['bg_tertiary'], relief=tk.RAISED, bd=2)
        tray_frame.pack(fill=tk.X, pady=(0, 15), ipady=8)
        
        tray_header = tk.Label(tray_frame,
                              text="🔧 System Tray Options",
                              font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                              bg=self.colors['bg_tertiary'],
                              fg=self.colors['text_primary'])
        tray_header.pack(pady=(0, 8))
        
        options_frame = tk.Frame(tray_frame, bg=self.colors['bg_tertiary'])
        options_frame.pack(fill=tk.X, padx=20)
        
        self.minimize_to_tray_var = tk.BooleanVar(value=True)
        minimize_check = tk.Checkbutton(options_frame,
                                       text="Minimize to tray when window is closed",
                                       variable=self.minimize_to_tray_var,
                                       command=self.toggle_minimize_to_tray,
                                       font=tkFont.Font(family='Segoe UI', size=9),
                                       bg=self.colors['bg_tertiary'],
                                       fg=self.colors['text_primary'],
                                       selectcolor=self.colors['bg_secondary'])
        minimize_check.pack(anchor=tk.W, pady=2)
        
        self.show_notifications_var = tk.BooleanVar(value=True)
        notifications_check = tk.Checkbutton(options_frame,
                                            text="Show tray notifications",
                                            variable=self.show_notifications_var,
                                            command=self.toggle_notifications,
                                            font=tkFont.Font(family='Segoe UI', size=9),
                                            bg=self.colors['bg_tertiary'],
                                            fg=self.colors['text_primary'],
                                            selectcolor=self.colors['bg_secondary'])
        notifications_check.pack(anchor=tk.W, pady=2)
    
    def create_log_section(self, parent):
        log_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        log_header_frame = tk.Frame(log_frame, bg=self.colors['bg_primary'])
        log_header_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(log_header_frame, text="📋 Server Logs",
                font=tkFont.Font(family='Segoe UI', size=12, weight='bold'),
                bg=self.colors['bg_primary'], fg=self.colors['text_primary']).pack(side=tk.LEFT)
        
        log_controls = tk.Frame(log_header_frame, bg=self.colors['bg_primary'])
        log_controls.pack(side=tk.RIGHT)
        
        tk.Button(log_controls, text="🗑️ Clear", command=self.clear_logs,
                 font=tkFont.Font(family='Segoe UI', size=8),
                 bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                 relief=tk.RAISED, bd=2, padx=8, pady=3).pack(side=tk.LEFT, padx=2)
        
        tk.Button(log_controls, text="💾 Save", command=self.save_logs,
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
            # Try to use created icon, fallback to generated
            icon_path = os.path.join(current_dir, "icon_32x32.png")
            if os.path.exists(icon_path):
                try:
                    icon_image = Image.open(icon_path)
                    icon_image = icon_image.resize((32, 32), Image.Resampling.LANCZOS)
                except:
                    icon_image = self.create_tray_icon()
            else:
                icon_image = self.create_tray_icon()
            
            menu_items = [
                pystray.MenuItem("🖥️ Show", self.show_window, default=True),
                pystray.MenuItem("🚀 Start Server", self.start_server_from_tray, 
                               enabled=lambda item: not self.running),
                pystray.MenuItem("⏹️ Stop Server", self.stop_server_from_tray,
                               enabled=lambda item: self.running),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("❌ Exit", self.quit_application)
            ]
            
            self.tray_icon = pystray.Icon(
                "EnhancedRemoteTimeServerPro",
                icon_image,
                "Enhanced Remote Time Server Pro",
                menu=pystray.Menu(*menu_items)
            )
            
            self.tray_thread = threading.Thread(target=self.run_tray, daemon=True)
            self.tray_thread.start()
            
        except Exception as e:
            print(f"Failed to initialize system tray: {e}")
    
    def create_tray_icon(self):
        """Create a fallback tray icon"""
        size = 32
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Simple clock design
        center = size // 2
        radius = size // 2 - 4
        
        # Clock face
        draw.ellipse([center - radius, center - radius, 
                     center + radius, center + radius], 
                    fill=(37, 99, 235, 255), outline=(30, 64, 175, 255), width=2)
        
        # Clock hands
        draw.line([center, center, center + 6, center - 8], fill=(255, 255, 255, 255), width=2)
        draw.line([center, center, center + 8, center - 4], fill=(255, 255, 255, 255), width=1)
        
        return image
    
    def run_tray(self):
        if self.tray_icon:
            self.tray_icon.run()
    
    # Additional methods for server operation
    def start_server(self):
        try:
            self.log_message("Starting enhanced time server...", "INFO")
            
            self.server = TimeServer(SERVER_PORT)
            self.server_thread = threading.Thread(target=self._server_worker)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            self.running = True
            self.start_time = datetime.now()
            
            self.status_indicator.config(text="● RUNNING", fg=self.colors['success'])
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            
            self.log_message(f"Enhanced server started on port {SERVER_PORT}", "SUCCESS")
            
            if TRAY_AVAILABLE and self.show_tray_notifications:
                self.tray_icon.notify("Server Started", f"Enhanced time server running on port {SERVER_PORT}")
            
        except Exception as e:
            self.log_message(f"Failed to start server: {e}", "ERROR")
            messagebox.showerror("Server Error", f"Failed to start server: {str(e)}")
    
    def stop_server(self):
        try:
            self.log_message("Stopping enhanced server...", "INFO")
            
            self.running = False
            if self.server:
                self.server.stop_server()
            
            self.status_indicator.config(text="● STOPPED", fg=self.colors['error'])
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            
            self.start_time = None
            self.log_message("Enhanced server stopped successfully", "INFO")
            
        except Exception as e:
            self.log_message(f"Error stopping server: {e}", "ERROR")
    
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
                title="Save Enhanced Server Logs"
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
                self.tray_icon.notify("Minimized to Tray", "Enhanced server running in background")
    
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
                    self.tray_icon.notify("Minimized to Tray", "Enhanced server running in background")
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
            print("""Enhanced Remote Time/Date Setter Pro - Server
Usage: python server_launcher.py [options]
Options:
  --help, -h      Show this help
  --console, -c   Console mode
  --version, -v   Show version
  --no-tray       Disable system tray""")
            return
        elif sys.argv[1] in ['--version', '-v']:
            print("Enhanced Remote Time/Date Setter Pro Server v1.0.0")
            return
        elif sys.argv[1] in ['--console', '-c']:
            print("Starting enhanced server in console mode...")
            try:
                server = TimeServer(SERVER_PORT)
                print(f"Enhanced server listening on port {SERVER_PORT}")
                server.start_server()
            except KeyboardInterrupt:
                print("Enhanced server stopped")
            return
        elif sys.argv[1] == '--no-tray':
            TRAY_AVAILABLE = False
    
    root = tk.Tk()
    app = EnhancedServerLauncherGUI(root)
    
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