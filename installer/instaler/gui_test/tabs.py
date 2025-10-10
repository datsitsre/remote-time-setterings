"""Tab creation and management for the installer GUI"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import tkinter.font as tkFont
import platform
import sys
import os
import shutil

class TabsMixin:
    """Mixin class for creating installer tabs"""
    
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
        
        # Create navigation
        self.create_navigation(main_frame)
        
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
- Full Installation - Complete GUI application
- Server Only - Lightweight server component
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
        
        self.deps_tree = ttk.Treeview(deps_frame, columns=('status', 'version'), 
                                      show='tree headings', height=8)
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