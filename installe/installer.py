#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro Installer - Enhanced Windows Edition
Advanced installer with GUI icon support and Windows registry integration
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
import math

class InstallerGUI:
    """Main installer GUI class with enhanced Windows support"""

    def __init__(self, root):
        self.root = root
        self.root.title("Remote Time/Date Setter Pro - Installer")
        self.root.geometry("700x600")
        self.root.minsize(650, 550)
        self.root.resizable(True, True)

        # Set window icon immediately
        self.set_window_icon()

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
        self.center_window()
        self.root.after(100, self.update_navigation)

    def set_window_icon(self):
        """Set window icon - create icon programmatically if needed"""
        try:
            # Try to find existing icon
            current_dir = os.path.dirname(os.path.abspath(__file__))
            icon_path = os.path.join(current_dir, "icon.ico")
            
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
                return True
            
            # Create icon programmatically using tkinter
            self.create_installer_icon()
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
                return True
            
        except Exception as e:
            print(f"Could not set window icon: {e}")
            return False

    def create_installer_icon(self):
        """Create installer icon using tkinter PhotoImage and save as ICO"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            
            # Create temporary hidden window
            temp_root = tk.Tk()
            temp_root.withdraw()
            
            # Create 32x32 icon
            size = 32
            icon = tk.PhotoImage(width=size, height=size)
            
            # Fill background
            for x in range(size):
                for y in range(size):
                    icon.put("#f0f4f8", (x, y))
            
            # Draw installer icon (gear/cog)
            center_x, center_y = size // 2, size // 2
            radius = size // 3
            
            def put_pixel(img, x, y, color):
                if 0 <= x < size and 0 <= y < size:
                    img.put(color, (x, y))
            
            # Draw filled circle (gear center)
            for x in range(size):
                for y in range(size):
                    dx = x - center_x
                    dy = y - center_y
                    if dx*dx + dy*dy <= (radius//2)*(radius//2):
                        put_pixel(icon, x, y, "#2563eb")
            
            # Draw gear teeth (simplified)
            teeth_angles = [0, 45, 90, 135, 180, 225, 270, 315]
            for angle in teeth_angles:
                x = int(center_x + radius * math.cos(math.radians(angle)))
                y = int(center_y + radius * math.sin(math.radians(angle)))
                for i in range(-1, 2):
                    for j in range(-1, 2):
                        put_pixel(icon, x + i, y + j, "#2563eb")
            
            # Save as PNG first
            png_path = os.path.join(current_dir, "installer_icon.png")
            icon.write(png_path, format="png")
            
            # Convert to ICO if PIL is available
            try:
                from PIL import Image
                img = Image.open(png_path)
                ico_path = os.path.join(current_dir, "icon.ico")
                img.save(ico_path, format='ICO', sizes=[(32, 32), (16, 16)])
                print("Created installer icon")
            except ImportError:
                # Fallback: rename PNG to ICO (basic)
                ico_path = os.path.join(current_dir, "icon.ico")
                shutil.copy2(png_path, ico_path)
            
            temp_root.destroy()
            return True
            
        except Exception as e:
            print(f"Error creating installer icon: {e}")
            return False

    def get_default_install_path(self):
        """Get default installation path based on platform"""
        system = platform.system()
        if system == "Windows":
            program_files = os.environ.get('PROGRAMFILES', 'C:\\Program Files')
            return os.path.join(program_files, 'Remote Time Setter Pro')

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

        # Navigation frame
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

        # Create buttons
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

        self.update_navigation()
        self.notebook.select(0)

    # ... (include all other existing UI creation methods from the original code)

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

    def create_application_icon_during_install(self, install_dir):
        """Create application icon files during installation"""
        try:
            self.log_message("Creating application icons...")
            
            # Create temporary hidden window
            temp_root = tk.Tk()
            temp_root.withdraw()
            
            # Create 64x64 icon
            size = 64
            icon = tk.PhotoImage(width=size, height=size)
            
            # Fill with background
            for x in range(size):
                for y in range(size):
                    icon.put("#E3F2FD", (x, y))
            
            # Draw clock face
            center_x, center_y = size // 2, size // 2
            radius = size // 2 - 8
            
            def put_pixel(img, x, y, color):
                if 0 <= x < size and 0 <= y < size:
                    img.put(color, (x, y))
            
            # Draw filled circle (clock face)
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
                        put_pixel(icon, x + i, y + j, "#0958CE")
            
            # Draw clock hands
            # Hour hand
            hour_length = radius * 0.5
            for t in range(int(hour_length)):
                x = int(center_x + t * 0.5)
                y = int(center_y - t * 0.8) 
                for i in range(-2, 3):
                    for j in range(-2, 3):
                        put_pixel(icon, x + i, y + j, "#0958CE")
            
            # Minute hand
            minute_length = radius * 0.7
            for t in range(int(minute_length)):
                x = int(center_x + t * 0.8)
                y = int(center_y - t * 0.6)
                for i in range(-1, 2):
                    for j in range(-1, 2):
                        put_pixel(icon, x + i, y + j, "#0958CE")
            
            # Center dot
            for i in range(-3, 4):
                for j in range(-3, 4):
                    if i*i + j*j <= 9:
                        put_pixel(icon, center_x + i, center_y + j, "#0958CE")
            
            # Save PNG
            png_path = os.path.join(install_dir, "icon.png")
            icon.write(png_path, format="png")
            
            # Create ICO for Windows
            if platform.system() == "Windows":
                ico_path = os.path.join(install_dir, "icon.ico")
                try:
                    from PIL import Image
                    img = Image.open(png_path)
                    img.save(ico_path, format='ICO', sizes=[(64, 64), (32, 32), (16, 16)])
                    self.log_message("Created multi-size ICO file")
                except ImportError:
                    # Fallback: copy PNG as ICO
                    shutil.copy2(png_path, ico_path)
                    self.log_message("Created basic ICO file (install Pillow for better icons)")
            
            temp_root.destroy()
            self.log_message("Application icons created successfully")
            return True
            
        except Exception as e:
            self.log_message(f"Error creating application icons: {e}")
            return False


    def copy_application_files(self, install_dir):
        """Copy application files with improved error handling and logging"""
        try:
            self.log_message("Starting file copy operation...")
            
            # Get the source directory (where installer is located)
            current_dir = os.path.dirname(os.path.abspath(__file__))
            self.log_message(f"Source directory: {current_dir}")
            
            # List all files in source directory for debugging
            try:
                source_files = os.listdir(current_dir)
                self.log_message(f"Available source files: {len(source_files)} files found")
                for f in source_files[:10]:  # Show first 10 files
                    self.log_message(f"  - {f}")
                if len(source_files) > 10:
                    self.log_message(f"  ... and {len(source_files) - 10} more files")
            except Exception as e:
                self.log_message(f"Could not list source directory: {e}")
            
            # Define files to copy based on installation type
            install_type = self.install_type.get()
            is_server_only = (install_type == "server")
            
            self.log_message(f"Installation type: {'Server Only' if is_server_only else 'Full Installation'}")
            
            # Essential files (always needed)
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
            
            # Support files
            support_files = [
                "create_shortcuts.py",
                "uninstall_shortcuts.py",
                "installer.py"  # Include installer for reference
            ]
            
            # Determine which files to copy
            files_to_copy = essential_files.copy()
            
            if not is_server_only:
                files_to_copy.extend(full_installation_files)
                self.log_message("Full installation: copying all components")
            else:
                self.log_message("Server installation: copying essential components only")
                files_to_copy.extend(support_files)
            
            # Always include support files
            files_to_copy.extend(support_files)
            
            self.log_message(f"Files to copy: {files_to_copy}")
            
            # Copy individual files
            copied_count = 0
            skipped_count = 0
            
            for file_name in files_to_copy:
                src_path = os.path.join(current_dir, file_name)
                dst_path = os.path.join(install_dir, file_name)
                
                if os.path.exists(src_path):
                    try:
                        # Ensure destination directory exists
                        dst_parent = os.path.dirname(dst_path)
                        if dst_parent != install_dir:
                            os.makedirs(dst_parent, exist_ok=True)
                        
                        # Copy the file with metadata preservation
                        shutil.copy2(src_path, dst_path)
                        
                        # Verify the copy was successful
                        if os.path.exists(dst_path):
                            src_size = os.path.getsize(src_path)
                            dst_size = os.path.getsize(dst_path)
                            if src_size == dst_size:
                                self.log_message(f"✓ Copied {file_name} ({src_size:,} bytes)")
                                copied_count += 1
                            else:
                                self.log_message(f"⚠ Size mismatch for {file_name}: {src_size} vs {dst_size}")
                                skipped_count += 1
                        else:
                            self.log_message(f"✗ Failed to verify copy of {file_name}")
                            skipped_count += 1
                        
                    except Exception as e:
                        self.log_message(f"✗ Failed to copy {file_name}: {e}")
                        skipped_count += 1
                else:
                    if file_name in essential_files:
                        self.log_message(f"⚠ Missing essential file: {file_name}")
                    else:
                        self.log_message(f"- Optional file not found: {file_name}")
                    skipped_count += 1
            
            # Copy directories recursively
            directories_to_copy = []
            
            if not is_server_only:
                directories_to_copy.extend([
                    "gui_components",
                    "assets", 
                    "docs",
                    "templates"
                ])
            else:
                # Server installation still needs GUI components for the launcher
                directories_to_copy.extend([
                    "gui_components"
                ])
            
            # Always try to copy these directories if they exist
            directories_to_copy.extend([
                "config",
                "scripts", 
                "examples"
            ])
            
            for dir_name in directories_to_copy:
                src_dir = os.path.join(current_dir, dir_name)
                dst_dir = os.path.join(install_dir, dir_name)
                
                if os.path.exists(src_dir) and os.path.isdir(src_dir):
                    try:
                        shutil.copytree(src_dir, dst_dir, dirs_exist_ok=True)
                        
                        # Count files in the copied directory
                        file_count = 0
                        for root, dirs, files in os.walk(dst_dir):
                            file_count += len(files)
                        
                        self.log_message(f"✓ Copied directory {dir_name}/ ({file_count} files)")
                        copied_count += file_count
                        
                    except Exception as e:
                        self.log_message(f"✗ Failed to copy directory {dir_name}: {e}")
                        skipped_count += 1
                else:
                    self.log_message(f"- Directory not found: {dir_name}")
            
            # Create server-specific files if needed
            if is_server_only:
                self.log_message("Creating server-specific files...")
                try:
                    self.create_server_launcher(install_dir)
                    self.create_server_config(install_dir)
                    copied_count += 2
                except Exception as e:
                    self.log_message(f"Failed to create server files: {e}")
                    skipped_count += 1
            
            # Create uninstaller
            try:
                self.create_uninstaller(install_dir)
                copied_count += 1
            except Exception as e:
                self.log_message(f"Failed to create uninstaller: {e}")
                skipped_count += 1
            
            # Log final summary
            self.log_message(f"File copy summary: {copied_count} files/items copied, {skipped_count} skipped")
            
            if copied_count == 0:
                raise Exception("No files were copied! Check source directory and permissions.")
            
            # Verify essential files are present
            self.verify_installation(install_dir, is_server_only)
            
            self.log_message("✓ Application files copied successfully")
            
        except Exception as e:
            self.log_message(f"✗ Error in copy operation: {e}")
            raise

    
    def verify_installation(self, install_dir, is_server_only):
        """Verify that essential files were copied"""
        try:
            self.log_message("Verifying installation...")
            
            essential_files = ["config.py", "timeserver.py"]
            
            if is_server_only:
                essential_files.append("server_launcher.py")
            else:
                essential_files.extend(["main.py", "timesettergui.py"])
            
            missing_files = []
            for file_name in essential_files:
                file_path = os.path.join(install_dir, file_name)
                if not os.path.exists(file_path):
                    missing_files.append(file_name)
                else:
                    size = os.path.getsize(file_path)
                    self.log_message(f"✓ Verified {file_name} ({size} bytes)")
            
            if missing_files:
                self.log_message(f"⚠ Missing essential files: {missing_files}")
                raise Exception(f"Essential files missing: {', '.join(missing_files)}")
            else:
                self.log_message("✓ All essential files verified")
                
        except Exception as e:
            self.log_message(f"✗ Verification failed: {e}")
            raise

    def create_gui_server_launcher(self, install_dir):
        """Create the GUI server launcher file with proper icon support"""
        try:
            launcher_content = '''#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro - GUI Server Launcher
Professional GUI interface for server-only installations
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
import math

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

        # Set window icon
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
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        if TRAY_AVAILABLE:
            self.root.bind("<Unmap>", self.on_minimize)
    
    def set_window_icon(self):
        """Set window icon for server launcher"""
        try:
            icon_path = os.path.join(current_dir, "icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
                return
            
            # Create icon if it doesn't exist
            self.create_server_icon()
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Could not set window icon: {e}")
    
    def create_server_icon(self):
        """Create server-specific icon"""
        try:
            temp_root = tk.Tk()
            temp_root.withdraw()
            
            size = 32
            icon = tk.PhotoImage(width=size, height=size)
            
            # Server-themed icon (different from main app)
            for x in range(size):
                for y in range(size):
                    icon.put("#98BCD6", (x, y))
            
            center_x, center_y = size // 2, size // 2
            
            def put_pixel(img, x, y, color):
                if 0 <= x < size and 0 <= y < size:
                    img.put(color, (x, y))
            
            # Draw server tower
            tower_width = 8
            tower_height = 20
            start_x = center_x - tower_width // 2
            start_y = center_y - tower_height // 2
            
            # Tower body
            for x in range(tower_width):
                for y in range(tower_height):
                    put_pixel(icon, start_x + x, start_y + y, "#4caf50")
            
            # Server indicator lights
            for i in range(3):
                light_y = start_y + 4 + i * 4
                put_pixel(icon, start_x + 2, light_y, "#00d4ff")
                put_pixel(icon, start_x + tower_width - 3, light_y, "#00d4ff")
            
            # Save icon
            png_path = os.path.join(current_dir, "server_icon.png") 
            icon.write(png_path, format="png")
            
            # Convert to ICO
            ico_path = os.path.join(current_dir, "icon.ico")
            try:
                from PIL import Image
                img = Image.open(png_path)
                img.save(ico_path, format='ICO', sizes=[(32, 32), (16, 16)])
            except ImportError:
                shutil.copy2(png_path, ico_path)
            
            temp_root.destroy()
            
        except Exception as e:
            print(f"Error creating server icon: {e}")
    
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
        
        self.create_log_section(main_frame)
    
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
        
        # Draw server tower for tray
        tower_width = 16
        tower_height = 40
        left = center - tower_width // 2
        top = center - tower_height // 2
        
        # Tower body
        draw.rectangle([left, top, left + tower_width, top + tower_height], 
                      fill=(76, 175, 80, 255), outline=(33, 150, 243, 255), width=2)
        
        # Server lights
        for i in range(4):
            light_y = top + 8 + i * 8
            draw.ellipse([left + 3, light_y, left + 7, light_y + 4], 
                        fill=(0, 212, 255, 255))
            draw.ellipse([left + tower_width - 7, light_y, left + tower_width - 3, light_y + 4], 
                        fill=(0, 212, 255, 255))
        
        return image
    
    def run_tray(self):
        if self.tray_icon:
            self.tray_icon.run()
    
    # ... (include remaining server methods from original code)
    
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
            
            self.log_message("Created GUI server launcher with enhanced icon support")
            
        except Exception as e:
            self.log_message(f"Failed to create GUI server launcher: {e}")
            raise

    def register_windows_application(self, install_dir):
        """Register application in Windows registry for Task Manager and Add/Remove Programs"""
        if platform.system() != "Windows":
            return
        
        try:
            import winreg
            
            install_type = self.install_type.get()
            app_name = "Remote Time Setter Pro"
            if install_type == "server":
                app_name += " (Server)"
                app_key = "RemoteTimeSetterProServer"
                display_name = "Remote Time/Date Setter Pro - Server Edition"
            else:
                app_key = "RemoteTimeSetterPro"
                display_name = "Remote Time/Date Setter Pro"
            
            # Register in Add/Remove Programs
            uninstall_key = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{app_key}"
            
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, uninstall_key) as key:
                winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, display_name)
                winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, "1.0.0")
                winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, "Remote Time Setter Pro")
                winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, install_dir)
                
                # Uninstaller
                uninstaller = os.path.join(install_dir, "uninstall.bat")
                winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'"{uninstaller}"')
                
                # Icon
                icon_path = os.path.join(install_dir, "icon.ico")
                if os.path.exists(icon_path):
                    winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, icon_path)
                
                # Size estimate
                estimated_size = 150 if install_type == "full" else 50
                winreg.SetValueEx(key, "EstimatedSize", 0, winreg.REG_DWORD, estimated_size * 1024)
                
                # No modify/repair
                winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
                winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)
            
            # Register application for Task Manager process identification
            app_paths_key = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{app_key}.exe"
            
            main_script = "server_launcher.py" if install_type == "server" else "main.py"
            script_path = os.path.join(install_dir, main_script)
            
            # Create a batch file that mimics an executable for Task Manager
            exe_batch = os.path.join(install_dir, f"{app_key}.exe.bat")
            with open(exe_batch, 'w', encoding='utf-8') as f:
                f.write(f'@echo off\n')
                f.write(f'cd /d "{install_dir}"\n')
                f.write(f'python "{script_path}"\n')
            
            with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, app_paths_key) as key:
                winreg.SetValueEx(key, "", 0, winreg.REG_SZ, exe_batch)
                winreg.SetValueEx(key, "Path", 0, winreg.REG_SZ, install_dir)
            
            self.log_message("Registered application in Windows registry")
            self.log_message(f"Added to Add/Remove Programs: {display_name}")
            
        except PermissionError:
            self.log_message("Warning: Registry registration requires administrator privileges")
            self.log_message("Application installed but not registered in Add/Remove Programs")
        except Exception as e:
            self.log_message(f"Warning: Could not register application: {e}")
   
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

    # ... Include remaining methods from the original installer code ...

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
        """Create Windows shortcuts with proper icons"""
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

    # Include all other required methods from the original installer...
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
                
            # Remove from registry
            try:
                import winreg
                # Remove from Add/Remove Programs
                try:
                    winreg.DeleteKey(winreg.HKEY_LOCAL_MACHINE, 
                                   r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\RemoteTimeSetterPro")
                    print("Removed from Add/Remove Programs")
                except:
                    pass
                
                # Remove startup entries
                try:
                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                                       r"SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run", 
                                       0, winreg.KEY_SET_VALUE)
                    winreg.DeleteValue(key, "RemoteTimeSetterPro")
                    winreg.CloseKey(key)
                    print("Removed startup entry")
                except:
                    pass
            except:
                print("Could not clean registry (may require admin privileges)")
                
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

def main():
    """Main function to run the installer"""
    root = tk.Tk()
    app = InstallerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()