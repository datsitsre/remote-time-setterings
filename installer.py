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
import zipfile
import urllib.request
import tempfile
from pathlib import Path
import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import tkinter.font as tkFont

class InstallerGUI:
    """Main installer GUI class - FIXED"""

    def __init__(self, root):
        self.root = root
        self.root.title("Remote Time/Date Setter Pro - Installer")
        self.root.geometry("700x600")  # FIXED: Proper size
        self.root.minsize(650, 550)    # FIXED: Reasonable minimum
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

        # Installation state - FIXED: Correct attribute name
        self.installation_cancelled = False
        self.installation_complete = False  # FIXED: Was "installation_completed"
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
        
        # Debug: Print navigation button info
        self.root.after(200, self.debug_navigation)
        
        # Force update display
        self.root.update_idletasks()

        # Bind resize event to ensure navigation stays visible
        self.root.bind('<Configure>', self.on_window_resize)

        # Log initial message 
        #self.log("Remote Time/Date Setter Pro Installer started")
        #self.log(f"Default installation path: {self.get_default_install_path}")

    def get_default_install_path(self):
        """Get default installation path based on platform"""
        system = platform.system()
        if system == "Windows":
            program_files = os.environ.get('PROGRAMFILES', 'C:\\Program Files')
            return os.path.join(program_files, 'Remote Time Setter Pro')
        elif system == "Darwin":
            return "/Applications/Remote Time Setter Pro"  # FIXED: Was incorrect
        else:  # Linux
            return os.path.expanduser("~/Applications/Remote Time Setter Pro")

    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (self.root.winfo_width() // 2)
        y = (self.root.winfo_screenheight() // 2) - (self.root.winfo_height() // 2)
        self.root.geometry(f"+{x}+{y}")

    def create_ui(self):
        """Create the main UI - FIXED LAYOUT"""
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Title
        title_label = tk.Label(main_frame,
                               text="🛠️ Remote Time/Date Setter Pro Installer",
                               font=self.fonts['title'],
                               bg=self.colors['bg_primary'],
                               fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 10))

        # Create notebook for installation steps - FIXED: Proper height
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

        # FIXED: Navigation buttons frame - PROPER LAYOUT
        nav_container = tk.Frame(main_frame, bg=self.colors['bg_primary'])
        nav_container.pack(fill=tk.X, side=tk.BOTTOM, pady=(0, 5))

        # Navigation frame with visible background and proper height
        nav_frame = tk.Frame(nav_container, bg='#374151', height=80, relief=tk.RAISED, bd=3)
        nav_frame.pack(fill=tk.X)
        nav_frame.pack_propagate(False)  # FIXED: Keep fixed height

        # Navigation label - FIXED: Visible
        nav_label = tk.Label(nav_frame, text="🧭 NAVIGATION CONTROLS",
                             font=('Arial', 9, 'bold'), bg='#374151', fg='white')
        nav_label.pack(pady=(5, 0))

        # Button container - FIXED: Proper layout
        button_frame = tk.Frame(nav_frame, bg='#374151')
        button_frame.pack(fill=tk.X, pady=(5, 10), padx=20)

        # FIXED: Create buttons with proper positioning and visibility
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

        # Status indicator - FIXED: Visible
        self.nav_status = tk.Label(nav_frame, text="Ready - Step 1 of 7", 
                                  font=('Arial', 8), bg='#374151', fg='#d1d5db')
        self.nav_status.pack(side=tk.BOTTOM, pady=(0, 5))

        # Update navigation
        self.update_navigation()

        # Start with first tab selected
        self.notebook.select(0)

        print("✅ Navigation bar created successfully!")
        print(f"   Navigation frame height: 80px")
        print(f"   Buttons: Previous, Next, Cancel")
        print(f"   Background: Dark (#374151) for visibility")

    def create_welcome_tab(self):
        """Create welcome tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Welcome")

        # Welcome content
        welcome_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        welcome_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        # Logo/Icon placeholder
        icon_label = tk.Label(welcome_frame, text="⏰",
                              font=tkFont.Font(size=48),
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['accent'])
        icon_label.pack(pady=(0, 15))

        # Welcome text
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

        # System info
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

        # Title
        title_label = tk.Label(content_frame, text="Choose Installation Type",
                              font=self.fonts['heading'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 15))

        # Installation type options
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

        full_desc = "Complete GUI app • Network scanner • System tray • Shortcuts"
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

        server_desc = "Lightweight server • Command-line • Minimal resources"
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

        # Title
        title_label = tk.Label(content_frame, text="Installation Options",
                              font=self.fonts['heading'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 15))

        # Options frame
        options_frame = tk.Frame(content_frame, bg=self.colors['bg_secondary'])
        options_frame.pack(fill=tk.X)

        # Checkboxes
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
        
        # Title
        title_label = tk.Label(content_frame, text="Installation Location",
                              font=self.fonts['heading'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 15))
        
        # Path selection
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

        # Space requirements
        self.space_label = tk.Label(content_frame, text="Checking available space...",
                                   font=self.fonts['body'],
                                   bg=self.colors['bg_secondary'],
                                   fg=self.colors['text_secondary'])
        self.space_label.pack(pady=(15, 0))
        
        # Update space info
        self.root.after(500, self.update_space_info)

    def create_dependencies_tab(self):
        """Create dependencies check tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Dependencies")
        
        content_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Title
        title_label = tk.Label(content_frame, text="Dependencies Check",
                              font=self.fonts['heading'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 10))
        
        # Dependencies list
        deps_frame = tk.Frame(content_frame, bg=self.colors['bg_secondary'])
        deps_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create treeview for dependencies
        self.deps_tree = ttk.Treeview(deps_frame, columns=('status', 'version'), show='tree headings', height=8)
        self.deps_tree.heading('#0', text='Dependency')
        self.deps_tree.heading('status', text='Status')
        self.deps_tree.heading('version', text='Version')
        self.deps_tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Check button
        check_btn = tk.Button(deps_frame, text="🔍 Check Dependencies",
                             command=self.check_dependencies,
                             font=self.fonts['button'],
                             bg=self.colors['accent'],
                             fg='white', relief=tk.RAISED, padx=20, pady=8)
        check_btn.pack(pady=5)
        
        # Auto-check dependencies
        self.root.after(1000, self.check_dependencies)

    def create_installation_tab(self):
        """Create installation progress tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Install")
        
        content_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Title
        title_label = tk.Label(content_frame, text="Install Application",
                              font=self.fonts['heading'],
                              bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 10))

        # Installation summary
        self.install_summary = tk.Label(content_frame, text="",
                                       font=self.fonts['body'],
                                       bg=self.colors['bg_secondary'],
                                       fg=self.colors['text_secondary'],
                                       justify=tk.LEFT)
        self.install_summary.pack(pady=(0, 10))

        # Install button - PROMINENT
        install_button_frame = tk.Frame(content_frame, bg=self.colors['bg_secondary'])
        install_button_frame.pack(pady=10)

        self.install_btn = tk.Button(install_button_frame, text="🚀 Start Installation",
                                    command=self.start_installation,
                                    font=('Arial', 12, 'bold'),
                                    bg=self.colors['success'],
                                    fg='white',
                                    relief=tk.RAISED, bd=3,
                                    padx=30, pady=12)
        self.install_btn.pack()
        
        # Progress bar
        self.progress = ttk.Progressbar(content_frame, mode='determinate', length=300)
        self.progress.pack(pady=(15, 5))
        
        # Status label
        self.status_label = tk.Label(content_frame, text="Ready to install...",
                                    font=self.fonts['body'],
                                    bg=self.colors['bg_secondary'],
                                    fg=self.colors['text_primary'])
        self.status_label.pack(pady=5)

        # Log text area - compact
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
        
        # Scrollbar for log
        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)

        # Update summary when tab is shown
        self.root.after(100, self.update_install_summary)

    def create_completion_tab(self):
        """Create installation completion tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="Complete")
        
        content_frame = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Success icon
        success_icon = tk.Label(content_frame, text="✅",
                               font=tkFont.Font(size=48),
                               bg=self.colors['bg_secondary'],
                               fg=self.colors['success'])
        success_icon.pack(pady=(0, 10))
        
        # Completion message
        self.completion_label = tk.Label(content_frame, text="Installation Complete!",
                                        font=self.fonts['heading'],
                                        bg=self.colors['bg_secondary'],
                                        fg=self.colors['text_primary'])
        self.completion_label.pack(pady=(0, 10))  

        # Summary
        self.summary_label = tk.Label(content_frame, text="",
                                     font=self.fonts['body'],
                                     bg=self.colors['bg_secondary'],
                                     fg=self.colors['text_secondary'],
                                     justify=tk.LEFT)
        self.summary_label.pack(pady=10)
        
        # Action buttons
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

    # FIXED: All missing methods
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
                # Get available space
                if platform.system() == "Windows":
                    import shutil
                    total, used, free = shutil.disk_usage(parent_dir)
                    available_mb = free / (1024 * 1024)
                else:
                    statvfs = os.statvfs(parent_dir)
                    available_space = statvfs.f_frsize * statvfs.f_bavail
                    available_mb = available_space / (1024 * 1024)

                # Estimate required space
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

        if self.install_type.get() == "full":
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
                else:
                    # Try to import optional modules
                    if dep_name == "pystray":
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
                # Update summary when entering install tab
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
            
            # Previous button
            if current == 0:
                self.prev_btn.config(state=tk.DISABLED)
            else:
                self.prev_btn.config(state=tk.NORMAL)
            
            # Next button
            if current == max_tab:
                self.next_btn.config(text="Finish", command=self.finish_installation)
            else:
                self.next_btn.config(text="Next →", command=self.next_tab)

            # Update status
            self.nav_status.config(text=f"Step {current + 1} of {max_tab + 1}")
                
        except Exception as e:
            print(f"Error updating navigation: {e}")
    
    def start_installation(self):
        """Start the installation process"""
        if self.installation_complete:
            self.next_tab()
            return

        # Disable install button during installation
        if hasattr(self, 'install_btn'):
            self.install_btn.config(state=tk.DISABLED, text="Installing...")

        # Clear log
        if hasattr(self, 'log_text'):
            self.log_text.delete(1.0, tk.END)
            
        # Disable navigation during installation
        self.prev_btn.config(state=tk.DISABLED)
        self.next_btn.config(state=tk.DISABLED)
        
        # Start installation in separate thread
        self.installation_thread = threading.Thread(target=self.install_application)
        self.installation_thread.daemon = True
        self.installation_thread.start()

    def install_application(self):
        """Main installation logic"""
        try:
            self.update_progress(0, "Starting installation...")
            self.log_message("Starting Remote Time/Date Setter Pro installation")

            # Create installation directory
            install_dir = self.install_path.get()
            self.log_message(f"Creating installation directory: {install_dir}")
            os.makedirs(install_dir, exist_ok=True)
            self.log_message(f"✅ Created installation directory: {install_dir}")

            # Copy application files
            self.update_progress(20, "Copying application files...")
            self.copy_application_files(install_dir)

            # Install dependencies
            if self.install_dependencies.get():
                self.update_progress(40, "Installing Python dependencies...")
                self.install_python_dependencies()
            else:
                self.log_message("Skipping Python dependencies installation")
            
            # Create shortcuts
            if self.create_shortcuts.get():
                self.update_progress(60, "Creating shortcuts...")
                self.create_application_shortcuts(install_dir)
            else:
                self.log_message("Skipping shortcut creation")

                
            # After copying files, create icon
            self.update_status("Creating application icon...")
            self.create_icon_during_install(install_dir)
    
            # Then create shortcuts using the icon
            self.update_status("Creating shortcuts...")
            self.create_shortcuts_with_icon(install_dir)
            
            # Setup auto-start
            if self.auto_start.get():
                self.update_progress(80, "Setting up auto-start...")
                self.setup_auto_start(install_dir)
            else:
                self.log_message("Skipping auto-start setup")

            # Add to PATH
            if self.add_to_path.get():
                self.update_progress(90, "Adding to system PATH...")
                self.add_to_system_path(install_dir)
            else:
                self.log_message("Skipping PATH addition")

            # Finalize installation
            self.update_progress(100, "Installation complete!")
            self.log_message("🎉 Installation completed successfully!")

            # Update completion tab
            self.root.after(0, self.update_completion_tab)

        except Exception as e:
            self.log_message(f"❌ Installation failed: {str(e)}")
            self.update_progress(0, f"Installation failed: {str(e)}")
            messagebox.showerror("Installation Error", f"Installation failed: {str(e)}")
        finally:
            # Re-enable navigation
            self.root.after(0, self.enable_navigation)

    def update_status(self, message):
        """Update the status label with the given message"""
        if hasattr(self, 'status_label'):
            self.status_label.config(text=message)
            self.root.update()  # Force GUI update
        else:
            print(message)  # Fallback to console if GUI not ready
        
    def copy_application_files(self, install_dir):
        """Copy application files to installation directory"""
        try:
            self.log_message("📁 Starting file copy operation...")
            
            # Get current directory (where installer is located)
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.log_message(f"Source directory: {current_dir}")
            
            # Define files to copy based on installation type
            essential_files = [
                "main.py",
                "config.py", 
                "timeserver.py",
                "timeclient.py",
                "ntptimesync.py",
                "ntpclient.py",
                "networkscanner.py",
                "requirements.txt",
                "README.md"
                "server_launcher.py"
            ]
            
            full_installation_files = [
                "timesettergui.py",
                "create_shortcuts.py",
                "uninstall_shortcuts.py"
            ]
            
            # Icon files (various formats)
            icon_files = [
                "icon.ico",
                "icon.png", 
                "icon.jpg",
                "icon.jpeg",
                "icon.gif"
            ]
            
            # Documentation files
            documentation_files = [
                "LICENSE",
                "LICENSE.txt",
                "CHANGELOG.md",
                "INSTALL.md",
                "USER_GUIDE.md"
            ]
            
            # Configuration files
            config_files = [
                "settings.json",
                "default_config.json",
                "logging.conf"
            ]
            
            # Determine which files to copy
            files_to_copy = essential_files.copy()
            
            if self.install_type.get() == "full":
                files_to_copy.extend(full_installation_files)
                self.log_message("Full installation: copying GUI components")
            else:
                self.log_message("Server-only installation: copying essential files only")
            
            # Always try to copy icons, docs, and configs
            files_to_copy.extend(icon_files)
            files_to_copy.extend(documentation_files)
            files_to_copy.extend(config_files)
            
            # Copy individual files
            copied_count = 0
            skipped_count = 0
            
            for file_name in files_to_copy:
                src_path = os.path.join(current_dir, file_name)
                dst_path = os.path.join(install_dir, file_name)
                
                if os.path.exists(src_path):
                    try:
                        # Create destination directory if needed
                        os.makedirs(os.path.dirname(dst_path), exist_ok=True)
                        
                        # Copy file with metadata
                        shutil.copy2(src_path, dst_path)
                        file_size = os.path.getsize(src_path)
                        self.log_message(f"✅ Copied {file_name} ({file_size:,} bytes)")
                        copied_count += 1
                        
                    except Exception as e:
                        self.log_message(f"⚠️ Failed to copy {file_name}: {e}")
                        skipped_count += 1
                else:
                    # Only log missing essential files
                    if file_name in essential_files or (self.install_type.get() == "full" and file_name in full_installation_files):
                        self.log_message(f"⚠️ Missing essential file: {file_name}")
                        skipped_count += 1
            
            # Copy directories
            directories_to_copy = []
            
            if self.install_type.get() == "full":
                directories_to_copy.extend([
                    "gui_components",
                    "assets", 
                    "icons",
                    "images",
                    "templates"
                ])
            
            # Always copy these directories if they exist
            directories_to_copy.extend([
                "config",
                "scripts",
                "docs", 
                "examples"
            ])
            
            for dir_name in directories_to_copy:
                src_dir = os.path.join(current_dir, dir_name)
                dst_dir = os.path.join(install_dir, dir_name)
                
                if os.path.exists(src_dir) and os.path.isdir(src_dir):
                    try:
                        # Copy entire directory tree
                        shutil.copytree(src_dir, dst_dir, dirs_exist_ok=True)
                        
                        # Count files in directory
                        file_count = sum([len(files) for r, d, files in os.walk(dst_dir)])
                        self.log_message(f"✅ Copied directory {dir_name}/ ({file_count} files)")
                        copied_count += file_count
                        
                    except Exception as e:
                        self.log_message(f"⚠️ Failed to copy directory {dir_name}: {e}")
                        skipped_count += 1
            
            # Create server-specific files if needed
            if self.install_type.get() == "server":
                self.create_server_launcher(install_dir)
                self.create_server_config(install_dir)
                copied_count += 2
            
            # Create installation info file
            self.create_installation_info(install_dir)
            copied_count += 1
            
            # Create uninstaller
            self.create_uninstaller(install_dir)
            copied_count += 1
            
            # Log summary
            self.log_message(f"📊 File copy complete: {copied_count} files copied, {skipped_count} skipped")
            
            if copied_count == 0:
                raise Exception("No files were copied! Check source directory.")
            
            self.log_message("✅ Application files copied successfully")
            
        except Exception as e:
            self.log_message(f"❌ Error copying files: {e}")
            raise

    
    def create_server_launcher(self, install_dir):
        """Create server-only launcher script"""
        try:
            launcher_content = f'''#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro - Server Only Launcher
Generated by installer on {platform.system()}
"""

import sys
import os
import signal
import datetime

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def signal_handler(signum, frame):
    print(f"\\nReceived signal {{signum}}, shutting down server...")
    sys.exit(0)

def main():
    print("🖧 Remote Time/Date Setter Pro - Server Mode")
    print("=" * 50)
    print(f"Started: {{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}}")
    print(f"Installation: {{current_dir}}")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        # Import and run main with server mode
        from main import main as app_main
        sys.argv = [sys.argv[0], '--server']
        app_main()
    except ImportError as e:
        print(f"❌ Error: Could not import main application: {{e}}")
        print("Please ensure all required files are installed.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Server error: {{e}}")
        sys.exit(1)

if __name__ == "__main__":
    main()
'''
            
            launcher_path = os.path.join(install_dir, "server_launcher.py")
            with open(launcher_path, 'w', encoding='utf-8') as f:
                f.write(launcher_content)
            
            # Make executable on Unix-like systems
            if platform.system() != "Windows":
                os.chmod(launcher_path, 0o755)
            
            self.log_message("✅ Created server launcher script")
            
        except Exception as e:
            self.log_message(f"⚠️ Failed to create server launcher: {e}")

            
    def create_server_config(self, install_dir):
        """Create server-specific configuration file"""
        try:
            config_content = {
                "server_mode": True,
                "installation_type": "server",
                "installation_date": datetime.datetime.now().isoformat(),
                "installation_path": install_dir,
                "server_settings": {
                    "port": 12345,
                    "bind_address": "0.0.0.0",
                    "max_connections": 10,
                    "timeout": 30,
                    "log_level": "INFO"
                },
                "features": {
                    "gui": False,
                    "system_tray": False,
                    "network_scanner": False,
                    "auto_start": self.auto_start.get()
                }
            }
            
            config_path = os.path.join(install_dir, "server_config.json")
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config_content, f, indent=2)
            
            self.log_message("✅ Created server configuration file")
            
        except Exception as e:
            self.log_message(f"⚠️ Failed to create server config: {e}")


    def create_installation_info(self, install_dir):
        """Create installation information file"""
        try:
            import datetime
            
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
                    "platform_version": platform.version(),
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
            
            self.log_message("✅ Created installation info file")
            
        except Exception as e:
            self.log_message(f"⚠️ Failed to create installation info: {e}")

    
    def install_python_dependencies(self):
        """Install Python dependencies"""
        try:
            self.log_message("📦 Installing Python dependencies...")
            
            # Base dependencies (always needed)
            base_dependencies = []
            
            # Full installation dependencies
            full_dependencies = [
                "pystray>=0.19.5",
                "Pillow>=10.0.0", 
                "requests>=2.28.0"
            ]
            
            # Windows-specific dependencies
            windows_dependencies = [
                "pywin32>=306",
                "winshell>=0.6"
            ]
            
            # Determine which dependencies to install
            dependencies_to_install = base_dependencies.copy()
            
            if self.install_type.get() == "full":
                dependencies_to_install.extend(full_dependencies)
                self.log_message("Full installation: installing GUI dependencies")
                
                # Add Windows-specific dependencies
                if platform.system() == "Windows":
                    dependencies_to_install.extend(windows_dependencies)
                    self.log_message("Windows detected: adding Windows-specific dependencies")
            
            if not dependencies_to_install:
                self.log_message("No additional dependencies required")
                return
            
            # Install each dependency
            successful_installs = 0
            failed_installs = 0
            
            for dependency in dependencies_to_install:
                try:
                    self.log_message(f"Installing {dependency}...")
                    
                    # Run pip install
                    result = subprocess.run(
                        [sys.executable, "-m", "pip", "install", dependency, "--upgrade"],
                        capture_output=True,
                        text=True,
                        timeout=120  # 2 minute timeout per package
                    )
                    
                    if result.returncode == 0:
                        self.log_message(f"✅ Successfully installed {dependency}")
                        successful_installs += 1
                    else:
                        self.log_message(f"❌ Failed to install {dependency}")
                        self.log_message(f"Error: {result.stderr.strip()}")
                        failed_installs += 1
                        
                except subprocess.TimeoutExpired:
                    self.log_message(f"⏱️ Timeout installing {dependency}")
                    failed_installs += 1
                except Exception as e:
                    self.log_message(f"❌ Error installing {dependency}: {e}")
                    failed_installs += 1
            
            # Create requirements.txt in installation directory
            self.create_requirements_file()
            
            # Log summary
            total_attempts = successful_installs + failed_installs
            self.log_message(f"📊 Dependency installation complete:")
            self.log_message(f"   ✅ Successful: {successful_installs}/{total_attempts}")
            self.log_message(f"   ❌ Failed: {failed_installs}/{total_attempts}")
            
            if failed_installs > 0:
                self.log_message("⚠️ Some dependencies failed to install. The application may have limited functionality.")
            else:
                self.log_message("🎉 All dependencies installed successfully!")
                
        except Exception as e:
            self.log_message(f"❌ Error during dependency installation: {e}")
            raise

    def create_requirements_file(self):
        """Create requirements.txt file in installation directory"""
        try:
            install_dir = self.install_path.get()
            requirements_path = os.path.join(install_dir, "requirements.txt")
            
            # Base requirements
            requirements = [
                "# Remote Time/Date Setter Pro - Requirements",
                "# Generated by installer",
                "",
                "# Core dependencies"
            ]
            
            if self.install_type.get() == "full":
                requirements.extend([
                    "pystray>=0.19.5  # System tray support",
                    "Pillow>=10.0.0   # Image processing for icons",
                    "requests>=2.28.0 # HTTP requests for future features"
                ])
                
                if platform.system() == "Windows":
                    requirements.extend([
                        "",
                        "# Windows-specific dependencies",
                        "pywin32>=306     # Windows API access",
                        "winshell>=0.6    # Windows shell integration"
                    ])
            
            requirements.extend([
                "",
                "# Optional dependencies",
                "# ntplib>=0.3.4  # Alternative NTP client",
                "# psutil>=5.9.0  # System monitoring",
                "",
                "# Development dependencies (uncomment if needed)",
                "# pytest>=7.0.0",
                "# black>=22.0.0",
                "# flake8>=5.0.0"
            ])
            
            with open(requirements_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(requirements))
            
            self.log_message(f"✅ Created requirements.txt")
            
        except Exception as e:
            self.log_message(f"⚠️ Failed to create requirements.txt: {e}")

    def create_application_shortcuts(self, install_dir):
        """Create desktop and start menu shortcuts"""
        try:
            self.log_message("🔗 Creating application shortcuts...")
            
            system = platform.system()
            
            if system == "Windows":
                self.create_windows_shortcuts(install_dir)
            elif system == "Linux":
                self.create_linux_shortcuts(install_dir)
            elif system == "Darwin":
                self.create_macos_shortcuts(install_dir)
            else:
                self.log_message(f"⚠️ Shortcut creation not supported for {system}")
                
        except Exception as e:
            self.log_message(f"❌ Error creating shortcuts: {e}")
            raise

        
    def create_windows_shortcuts(self, install_dir):
        """Create Windows shortcuts"""
        try:
            # Try to import Windows-specific modules
            try:
                import winshell
                from win32com.client import Dispatch
            except ImportError:
                self.log_message("⚠️ Windows shortcut modules not available")
                self.log_message("Install pywin32 and winshell for shortcut support")
                return
            
            shell = Dispatch('WScript.Shell')
            desktop = winshell.desktop()
            programs = winshell.programs()
            
            # Determine script to launch
            if self.install_type.get() == "server":
                script_name = "server_launcher.py"
                app_name = "Remote Time Setter Pro (Server)"
            else:
                script_name = "main.py"
                app_name = "Remote Time Setter Pro"
            
            script_path = os.path.join(install_dir, script_name)
            icon_path = os.path.join(install_dir, "icon.ico")
            
            # Create desktop shortcut
            desktop_shortcut = os.path.join(desktop, f"{app_name}.lnk")
            shortcut = shell.CreateShortCut(desktop_shortcut)
            shortcut.Targetpath = sys.executable
            shortcut.Arguments = f'"{script_path}"'
            shortcut.WorkingDirectory = install_dir
            shortcut.IconLocation = icon_path if os.path.exists(icon_path) else sys.executable
            shortcut.Description = f"{app_name} - Network Time Synchronization Tool"
            shortcut.save()
            
            self.log_message(f"✅ Created desktop shortcut: {app_name}.lnk")
            
            # Create start menu folder
            start_menu_folder = os.path.join(programs, "Remote Time Setter Pro")
            os.makedirs(start_menu_folder, exist_ok=True)
            
            # Create start menu shortcut
            start_menu_shortcut = os.path.join(start_menu_folder, f"{app_name}.lnk")
            shortcut = shell.CreateShortCut(start_menu_shortcut)
            shortcut.Targetpath = sys.executable
            shortcut.Arguments = f'"{script_path}"'
            shortcut.WorkingDirectory = install_dir
            shortcut.IconLocation = icon_path if os.path.exists(icon_path) else sys.executable
            shortcut.Description = f"{app_name} - Network Time Synchronization Tool"
            shortcut.save()
            
            # Create uninstall shortcut
            uninstall_script = os.path.join(install_dir, "uninstall.bat")
            if os.path.exists(uninstall_script):
                uninstall_shortcut = os.path.join(start_menu_folder, "Uninstall.lnk")
                shortcut = shell.CreateShortCut(uninstall_shortcut)
                shortcut.Targetpath = uninstall_script
                shortcut.WorkingDirectory = install_dir
                shortcut.IconLocation = "shell32.dll,-32"
                shortcut.Description = "Uninstall Remote Time Setter Pro"
                shortcut.save()
                
                self.log_message("✅ Created uninstall shortcut")
            
            self.log_message(f"✅ Created start menu shortcuts in: {start_menu_folder}")
            
        except Exception as e:
            self.log_message(f"❌ Failed to create Windows shortcuts: {e}")

    

    def setup_auto_start(self, install_dir):
        """Setup application to start automatically"""
        try:
            self.log_message("🚀 Setting up auto-start...")
            
            system = platform.system()
            
            if system == "Windows":
                self.setup_windows_auto_start(install_dir)
            elif system == "Linux":
                self.setup_linux_auto_start(install_dir)
            elif system == "Darwin":
                self.setup_macos_auto_start(install_dir)
            else:
                self.log_message(f"⚠️ Auto-start not supported for {system}")
                
        except Exception as e:
            self.log_message(f"❌ Error setting up auto-start: {e}")

    def setup_windows_auto_start(self, install_dir):
        """Setup Windows auto-start via registry"""
        try:
            import winreg
            
            # Determine script to launch
            if self.install_type.get() == "server":
                script_path = os.path.join(install_dir, "server_launcher.py")
                app_name = "RemoteTimeSetterProServer"
            else:
                script_path = os.path.join(install_dir, "main.py")
                app_name = "RemoteTimeSetterPro"
            
            # Create registry entry
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                               r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run", 
                               0, winreg.KEY_SET_VALUE)
            
            command = f'"{sys.executable}" "{script_path}"'
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, command)
            winreg.CloseKey(key)
            
            self.log_message("✅ Added to Windows startup registry")
            
        except Exception as e:
            self.log_message(f"❌ Failed to setup Windows auto-start: {e}")

    

    

    def add_to_system_path(self, install_dir):
        """Add installation directory to system PATH"""
        try:
            self.log_message("🛤️ Adding to system PATH...")
            
            system = platform.system()
            
            if system == "Windows":
                self.log_message("⚠️ Adding to Windows PATH requires administrator privileges")
                self.log_message("PATH modification skipped for security reasons")
            else:
                # Add to user's shell profile
                shell_profiles = [
                    os.path.expanduser("~/.bashrc"),
                    os.path.expanduser("~/.bash_profile"), 
                    os.path.expanduser("~/.zshrc"),
                    os.path.expanduser("~/.profile")
                ]
                
                path_line = f'export PATH="{install_dir}:$PATH"'
                added_to_profile = False
                
                for profile in shell_profiles:
                    if os.path.exists(profile):
                        try:
                            # Check if already added
                            with open(profile, 'r', encoding='utf-8') as f:
                                content = f.read()
                            
                            if install_dir not in content:
                                with open(profile, 'a', encoding='utf-8') as f:
                                    f.write(f'\n# Added by Remote Time Setter Pro installer\n')
                                    f.write(f'{path_line}\n')
                                
                                self.log_message(f"✅ Added to PATH in {profile}")
                                added_to_profile = True
                                break
                            else:
                                self.log_message(f"Already in PATH via {profile}")
                                added_to_profile = True
                                break
                                
                        except Exception as e:
                            self.log_message(f"⚠️ Could not modify {profile}: {e}")
                            continue
                
                if not added_to_profile:
                    self.log_message("⚠️ Could not add to PATH: no suitable shell profile found")
                    
        except Exception as e:
            self.log_message(f"❌ Error adding to PATH: {e}")

            
    def create_uninstaller(self, install_location):
        """Create an uninstaller script"""
        try:
            uninstaller_content = f'''#!/usr/bin/env python3
"""
Uninstaller for Remote Time/Date Setter Pro
"""
import os
import shutil
import subprocess
import platform

def uninstall():
    install_dir = r"{install_location}"
    
    print("Uninstalling Remote Time/Date Setter Pro...")
    
    # Remove shortcuts on Windows
    if platform.system() == "Windows":
        try:
            import winshell
            # Remove desktop shortcut
            desktop = winshell.desktop()
            shortcut_path = os.path.join(desktop, "Remote Time Setter Pro.lnk")
            if os.path.exists(shortcut_path):
                os.remove(shortcut_path)
                print("[OK] Removed desktop shortcut")
            
            # Remove start menu shortcuts
            programs = winshell.programs()
            start_menu_folder = os.path.join(programs, "Remote Time Setter Pro")
            if os.path.exists(start_menu_folder):
                shutil.rmtree(start_menu_folder)
                print("[OK] Removed start menu shortcuts")
        except:
            pass
    
    # Remove installation directory
    if os.path.exists(install_dir):
        try:
            shutil.rmtree(install_dir)
            print("[OK] Removed installation directory")
        except Exception as e:
            print(f"Error removing directory: {{e}}")
            return False
    
    print("\\n[COMPLETE] Uninstallation complete!")
    return True

if __name__ == "__main__":
    uninstall()
    input("\\nPress Enter to exit...")
'''
        
                # Write uninstaller script with explicit UTF-8 encoding
            uninstaller_path = os.path.join(install_location, "uninstaller.py")
            with open(uninstaller_path, 'w', encoding='utf-8') as f:
                    f.write(uninstaller_content)
                
            # On Windows, also create a batch file for easier execution
            if platform.system() == "Windows":
                batch_content = f'''@echo off
                    cd /d "{install_location}"
                    python uninstaller.py
                    pause
                 '''
                batch_path = os.path.join(install_location, "uninstall.bat")
                with open(batch_path, 'w', encoding='utf-8') as f:
                        f.write(batch_content)
                
                return True
                
        except Exception as e:
            print(f"Error creating uninstaller: {e}")
            return False 

    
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

        # Update install button to show completion
        if hasattr(self, 'install_btn'):
            self.install_btn.config(state=tk.DISABLED, text="✅ Installation Complete", 
                                   bg=self.colors['success'])

        # Update status
        if hasattr(self, 'status_label'):
            self.status_label.config(text="Installation completed successfully!")                         
        
        # Go to completion tab
        self.notebook.select(self.notebook.index("end") - 1)
        self.update_navigation()

        
        # Add this to your installer's install() method, after copying files but before creating shortcuts

    def create_icon_during_install(self, install_location):
        """Create icon files during installation"""
        try:
            import tkinter as tk
            from tkinter import PhotoImage
            import math
            
            # Create temporary hidden window
            root = tk.Tk()
            root.withdraw()
            
            # Create 256x256 icon
            size = 256
            icon = PhotoImage(width=size, height=size)
            
            # Fill with background
            for x in range(size):
                for y in range(size):
                    icon.put("#f0f4f8", (x, y))
            
            # Draw clock face and hands (simplified version)
            center_x, center_y = size // 2, size // 2
            radius = size // 2 - 20
            
            # Helper function
            def put_pixel(img, x, y, color):
                if 0 <= x < size and 0 <= y < size:
                    img.put(color, (x, y))
            
            # Draw filled circle
            for x in range(size):
                for y in range(size):
                    dx = x - center_x
                    dy = y - center_y
                    if dx*dx + dy*dy <= radius*radius:
                        put_pixel(icon, x, y, "#ffffff")
            
            # Draw circle outline
            for angle in range(360):
                x = int(center_x + radius * math.cos(math.radians(angle)))
                y = int(center_y + radius * math.sin(math.radians(angle)))
                for i in range(-2, 3):
                    for j in range(-2, 3):
                        put_pixel(icon, x + i, y + j, "#2563eb")
            
            # Save PNG
            png_path = os.path.join(install_location, "icon.png")
            icon.write(png_path, format="png")
            
            # Create ICO for Windows
            if platform.system() == "Windows":
                ico_path = os.path.join(install_location, "icon.ico")
                # Try PIL for better ICO
                try:
                    from PIL import Image
                    img = Image.open(png_path)
                    img.save(ico_path, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
                except:
                    # Fallback: copy PNG as ICO (basic)
                    icon.write(ico_path, format="png")
            
            root.destroy()
            return True
            
        except Exception as e:
            print(f"Error creating icon: {e}")
            return False

    # Update the create_shortcuts method in installer to use the icon
    def create_shortcuts_with_icon(self, install_location):
        """Create shortcuts with proper icon"""
        try:
            if platform.system() == "Windows":
                import winshell
                from win32com.client import Dispatch
            
            # Paths
            desktop = winshell.desktop()
            programs = winshell.programs()
            icon_path = os.path.join(install_location, "icon.ico")
            main_script = os.path.join(install_location, "main.py")
            python_exe = sys.executable
            
            # Create desktop shortcut
            shell = Dispatch('WScript.Shell')
            shortcut = shell.CreateShortCut(os.path.join(desktop, "Remote Time Setter Pro.lnk"))
            shortcut.Targetpath = python_exe
            shortcut.Arguments = f'"{main_script}"'
            shortcut.WorkingDirectory = install_location
            shortcut.IconLocation = icon_path
            shortcut.Description = "Remote Time/Date Setter Pro"
            shortcut.save()
            
            # Create start menu folder and shortcut
            start_folder = os.path.join(programs, "Remote Time Setter Pro")
            if not os.path.exists(start_folder):
                os.makedirs(start_folder)
            
            shortcut = shell.CreateShortCut(os.path.join(start_folder, "Remote Time Setter Pro.lnk"))
            shortcut.Targetpath = python_exe
            shortcut.Arguments = f'"{main_script}"'
            shortcut.WorkingDirectory = install_location
            shortcut.IconLocation = icon_path
            shortcut.Description = "Remote Time/Date Setter Pro"
            shortcut.save()
            
            # Create uninstall shortcut
            uninstall_script = os.path.join(install_location, "uninstaller.py")
            if os.path.exists(uninstall_script):
                shortcut = shell.CreateShortCut(os.path.join(start_folder, "Uninstall.lnk"))
                shortcut.Targetpath = python_exe
                shortcut.Arguments = f'"{uninstall_script}"'
                shortcut.WorkingDirectory = install_location
                shortcut.IconLocation = "shell32.dll,-32"
                shortcut.Description = "Uninstall Remote Time Setter Pro"
                shortcut.save()
            
            return True
            
        except Exception as e:
            print(f"Error creating shortcuts: {e}")
            return False

    
    def enable_navigation(self):
        """Re-enable navigation buttons"""
        try:
            self.prev_btn.config(state=tk.NORMAL)
            self.next_btn.config(state=tk.NORMAL)

            # Re-enable install button if installation failed
            if hasattr(self, 'install_btn') and not self.installation_complete:
                self.install_btn.config(state=tk.NORMAL, text="🚀 Start Installation")
            
            self.update_navigation()
        except Exception as e:
            print(f"Error enabling navigation: {e}")

    def launch_application(self):
        """Launch the installed application"""
        try:
            install_dir = self.install_path.get()
            script_path = os.path.join(install_dir, "main.py")
            
            if os.path.exists(script_path):
                subprocess.Popen([sys.executable, script_path], cwd=install_dir)
                self.log_message(f"Launched application from {script_path}")
            else:
                messagebox.showwarning("Launch Error", "Application files not found!")
            
        except Exception as e:
            messagebox.showerror("Launch Error", f"Could not launch application: {e}")
    
    def finish_installation(self):
        """Finish installation and close installer"""
        self.root.quit()
        self.root.destroy()

    def debug_navigation(self):
        """Debug navigation button visibility"""
        try:
            print(f"🔍 Navigation Debug Information:")
            print(f"   Window size: {self.root.winfo_width()}x{self.root.winfo_height()}")
            print(f"   Previous button exists: {hasattr(self, 'prev_btn')}")
            print(f"   Next button exists: {hasattr(self, 'next_btn')}")
            print(f"   Cancel button exists: {hasattr(self, 'cancel_btn')}")
            
            if hasattr(self, 'next_btn'):
                print(f"   Next button visible: {self.next_btn.winfo_viewable()}")
                print(f"   Next button state: {self.next_btn.cget('state')}")
                
        except Exception as e:
            print(f"❌ Debug error: {e}")

    def on_window_resize(self, event):
        """Handle window resize to ensure navigation stays visible"""
        if event.widget == self.root:
            width = self.root.winfo_width()
            height = self.root.winfo_height()
            
            # Ensure minimum height to show navigation
            min_height = 550
            if height < min_height:
                self.root.geometry(f"{width}x{min_height}")

    def cancel_installation(self):
        """Cancel installation"""
        if messagebox.askyesno("Cancel Installation", "Are you sure you want to cancel the installation?"):
            self.installation_cancelled = True
            self.root.quit()
            self.root.destroy()

def main():
    """Main function to run the installer"""
    print("🚀 Starting Remote Time/Date Setter Pro Installer")
    print("✅ Navigation bar will be visible at the bottom")
    print("🎯 Look for the dark navigation area with white text")
    
    root = tk.Tk()
    app = InstallerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()