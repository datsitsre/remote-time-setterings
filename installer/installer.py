#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro Installer - Enhanced with EXE Builder
Includes executable building and desktop shortcut creation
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


class ExecutableBuilder:
    """Handles building executable with PyInstaller"""
    
    def __init__(self, gui_instance):
        self.gui = gui_instance
    
    def check_pyinstaller(self):
        """Check if PyInstaller is installed"""
        try:
            import PyInstaller
            return True
        except ImportError:
            return False
    
    def install_pyinstaller(self):
        """Install PyInstaller"""
        try:
            self.gui.log_message("Installing PyInstaller...")
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "pyinstaller"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            self.gui.log_message("✓ PyInstaller installed")
            return True
        except Exception as e:
            self.gui.log_message(f"✗ Failed to install PyInstaller: {e}")
            return False
    
    def create_spec_file(self, install_dir):
        """Create PyInstaller spec file"""
        spec_content = f"""# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['{install_dir}'],
    binaries=[],
    datas=[
        ('icon.ico', '.'),
        ('icon.png', '.'),
        ('config.py', '.'),
        ('gui_components', 'gui_components'),
    ],
    hiddenimports=[
        'PIL._tkinter_finder',
        'pystray',
        'PIL.Image',
        'PIL.ImageDraw',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='RemoteTimeSetterPro',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico',
)
"""
        
        spec_path = os.path.join(install_dir, "RemoteTimeSetterPro.spec")
        with open(spec_path, 'w') as f:
            f.write(spec_content)
        
        self.gui.log_message(f"✓ Created spec file: {spec_path}")
        return spec_path
    
    def build_executable(self, install_dir):
        """Build executable using PyInstaller"""
        try:
            self.gui.log_message("=" * 50)
            self.gui.log_message("Building executable...")
            self.gui.log_message("=" * 50)
            
            # Check/Install PyInstaller
            if not self.check_pyinstaller():
                self.gui.log_message("PyInstaller not found, installing...")
                if not self.install_pyinstaller():
                    return None
            
            # Create spec file
            spec_path = self.create_spec_file(install_dir)
            
            # Clean previous builds
            build_dir = os.path.join(install_dir, 'build')
            dist_dir = os.path.join(install_dir, 'dist')
            for folder in [build_dir, dist_dir]:
                if os.path.exists(folder):
                    shutil.rmtree(folder, ignore_errors=True)
            
            # Build command
            cmd = [
                sys.executable,
                "-m", "PyInstaller",
                "--clean",
                "--noconfirm",
                spec_path
            ]
            
            self.gui.log_message(f"Running PyInstaller...")
            self.gui.log_message(f"Command: {' '.join(cmd)}")
            
            # Run PyInstaller
            process = subprocess.Popen(
                cmd,
                cwd=install_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            
            # Stream output
            for line in process.stdout:
                line = line.strip()
                if line:
                    self.gui.log_message(f"  {line}")
            
            process.wait()
            
            if process.returncode == 0:
                exe_path = os.path.join(dist_dir, "RemoteTimeSetterPro.exe")
                if os.path.exists(exe_path):
                    exe_size = os.path.getsize(exe_path) / (1024 * 1024)
                    self.gui.log_message("=" * 50)
                    self.gui.log_message(f"✓ Executable built successfully!")
                    self.gui.log_message(f"✓ Location: {exe_path}")
                    self.gui.log_message(f"✓ Size: {exe_size:.2f} MB")
                    self.gui.log_message("=" * 50)
                    return exe_path
                else:
                    self.gui.log_message("✗ Executable not found after build")
                    return None
            else:
                self.gui.log_message(f"✗ PyInstaller failed with code {process.returncode}")
                return None
                
        except Exception as e:
            self.gui.log_message(f"✗ Build error: {e}")
            import traceback
            self.gui.log_message(traceback.format_exc())
            return None
    
    def create_desktop_shortcut(self, exe_path):
        """Create desktop shortcut to executable"""
        try:
            self.gui.log_message("Creating desktop shortcut...")
            
            if sys.platform == 'win32':
                try:
                    import winshell
                    from win32com.client import Dispatch
                except ImportError:
                    self.gui.log_message("Installing shortcut dependencies...")
                    subprocess.check_call(
                        [sys.executable, "-m", "pip", "install", "pywin32", "winshell"],
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE
                    )
                    import winshell
                    from win32com.client import Dispatch
                
                desktop = winshell.desktop()
                shortcut_path = os.path.join(desktop, "Remote Time Setter Pro.lnk")
                
                shell = Dispatch('WScript.Shell')
                shortcut = shell.CreateShortCut(shortcut_path)
                shortcut.Targetpath = exe_path
                shortcut.WorkingDirectory = os.path.dirname(exe_path)
                shortcut.IconLocation = exe_path
                shortcut.Description = "Remote Time/Date Setter Pro"
                shortcut.save()
                
                self.gui.log_message(f"✓ Desktop shortcut created: {shortcut_path}")
                return True
            else:
                self.gui.log_message("⚠ Shortcut creation only supported on Windows")
                return False
                
        except Exception as e:
            self.gui.log_message(f"✗ Shortcut creation failed: {e}")
            self.gui.log_message("You can manually create a shortcut later")
            return False


class InstallerGUI:
    """Main installer GUI class with executable building support"""

    def __init__(self, root):
        self.root = root
        self.root.title("Remote Time/Date Setter Pro - Installer")
        self.root.geometry("750x650")
        self.root.minsize(700, 600)
        self.root.resizable(True, True)

        # Installation settings
        self.install_path = tk.StringVar()
        self.install_type = tk.StringVar(value="full")
        self.create_shortcuts = tk.BooleanVar(value=True)
        self.build_executable = tk.BooleanVar(value=True)  # NEW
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
            'title': tkFont.Font(family='Segoe UI', size=14, weight='bold'),
            'heading': tkFont.Font(family='Segoe UI', size=11, weight='bold'),
            'body': tkFont.Font(family='Segoe UI', size=9),
            'button': tkFont.Font(family='Segoe UI', size=10, weight='bold'),
            'small': tkFont.Font(family='Segoe UI', size=8)
        }

        # Installation state
        self.installation_cancelled = False
        self.installation_complete = False
        self.installation_thread = None
        
        # Executable builder
        self.exe_builder = ExecutableBuilder(self)

        # Set default installation path
        default_path = self.get_default_install_path()
        self.install_path.set(default_path)

        # Create UI
        self.create_ui()
        self.center_window()
        self.root.after(100, self.update_navigation)

    def get_default_install_path(self):
        """Get default installation path"""
        if platform.system() == "Windows":
            return "C:\\Program Files\\Remote Time Setter Pro"
        else:
            return os.path.expanduser("~/RemoteTimeSetter")

    def create_ui(self):
        """Create the main UI"""
        # Main container
        main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(main_frame,
                               text="⏰ Remote Time/Date Setter Pro Installer",
                               font=self.fonts['title'],
                               bg=self.colors['bg_primary'],
                               fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 10))
        
        # Create notebook for installation steps
        self.notebook = ttk.Notebook(main_frame, height=380)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Create tabs
        self.create_welcome_tab()
        self.create_installation_type_tab()
        self.create_options_tab()  # Enhanced with build option
        self.create_path_tab()
        self.create_dependencies_tab()
        self.create_installation_tab()
        self.create_completion_tab()
        
        # Create navigation
        self.create_navigation(main_frame)
        
        # Start with first tab selected
        self.notebook.select(0)
        self.update_navigation()

    def create_welcome_tab(self):
        """Create welcome tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="  Welcome  ")
        
        content = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        tk.Label(content, text="⏰", font=tkFont.Font(size=48),
                bg=self.colors['bg_secondary'], fg=self.colors['accent']).pack(pady=(0, 15))
        
        tk.Label(content, text="Welcome to Remote Time/Date Setter Pro!",
                font=self.fonts['heading'], bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(pady=(0, 10))
        
        welcome_text = """This installer will set up Remote Time/Date Setter Pro on your system.

Features:
• Remote time/date synchronization
• NTP time server integration
• Network device scanner
• Server mode for receiving time updates
• System tray integration
• Desktop shortcut creation
• Optional executable building with custom icon

Choose your installation type and options in the next steps."""
        
        tk.Label(content, text=welcome_text, font=self.fonts['body'],
                bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'],
                justify=tk.CENTER, wraplength=550).pack(pady=15)

    def create_installation_type_tab(self):
        """Create installation type tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="  Type  ")
        
        content = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        tk.Label(content, text="Choose Installation Type",
                font=self.fonts['heading'], bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(pady=(0, 20))
        
        # Full installation
        full_frame = tk.Frame(content, bg=self.colors['bg_primary'],
                             relief=tk.RAISED, bd=2)
        full_frame.pack(fill=tk.X, pady=8, ipady=15)
        
        tk.Radiobutton(full_frame, text="Full Installation (Recommended)",
                      variable=self.install_type, value="full",
                      font=self.fonts['heading'], bg=self.colors['bg_primary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, padx=15)
        
        tk.Label(full_frame, text="Complete application with GUI, scanner, and all features",
                font=self.fonts['body'], bg=self.colors['bg_primary'],
                fg=self.colors['text_secondary']).pack(anchor=tk.W, padx=30)
        
        # Server only
        server_frame = tk.Frame(content, bg=self.colors['bg_primary'],
                               relief=tk.RAISED, bd=2)
        server_frame.pack(fill=tk.X, pady=8, ipady=15)
        
        tk.Radiobutton(server_frame, text="Server Only",
                      variable=self.install_type, value="server",
                      font=self.fonts['heading'], bg=self.colors['bg_primary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, padx=15)
        
        tk.Label(server_frame, text="Lightweight server component only",
                font=self.fonts['body'], bg=self.colors['bg_primary'],
                fg=self.colors['text_secondary']).pack(anchor=tk.W, padx=30)

    def create_options_tab(self):
        """Create options tab with executable building option"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="  Options  ")
        
        content = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        tk.Label(content, text="Installation Options",
                font=self.fonts['heading'], bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(pady=(0, 20))
        
        options_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        options_frame.pack(fill=tk.X)
        
        # Build executable option (NEW - highlighted)
        exe_frame = tk.Frame(options_frame, bg=self.colors['accent'],
                            relief=tk.RAISED, bd=2)
        exe_frame.pack(fill=tk.X, pady=5, ipady=10)
        
        tk.Checkbutton(exe_frame, text="🚀 Build Standalone Executable (Recommended)",
                      variable=self.build_executable, font=self.fonts['heading'],
                      bg=self.colors['accent'], fg='white',
                      selectcolor=self.colors['accent']).pack(anchor=tk.W, padx=15)
        
        tk.Label(exe_frame, text="Creates RemoteTimeSetterPro.exe with custom icon visible in Task Manager",
                font=self.fonts['small'], bg=self.colors['accent'], fg='white',
                wraplength=600).pack(anchor=tk.W, padx=30, pady=(0, 5))
        
        # Other options
        tk.Checkbutton(options_frame, text="Create Desktop Shortcuts",
                      variable=self.create_shortcuts, font=self.fonts['body'],
                      bg=self.colors['bg_secondary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, pady=5)
        
        tk.Checkbutton(options_frame, text="Install Python Dependencies",
                      variable=self.install_dependencies, font=self.fonts['body'],
                      bg=self.colors['bg_secondary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, pady=5)
        
        tk.Checkbutton(options_frame, text="Start with Windows",
                      variable=self.auto_start, font=self.fonts['body'],
                      bg=self.colors['bg_secondary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, pady=5)
        
        # Info about executable building
        info_frame = tk.Frame(content, bg='#FEF3C7', relief=tk.SOLID, bd=1)
        info_frame.pack(fill=tk.X, pady=(20, 0))
        
        tk.Label(info_frame, text="ℹ️ Building executable requires PyInstaller and may take 2-5 minutes",
                font=self.fonts['small'], bg='#FEF3C7',
                fg='#92400E', wraplength=600).pack(padx=10, pady=8)

    def create_path_tab(self):
        """Create installation path tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="  Location  ")
        
        content = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        tk.Label(content, text="Installation Location",
                font=self.fonts['heading'], bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(pady=(0, 20))
        
        path_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        path_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(path_frame, text="Install to:", font=self.fonts['body'],
                bg=self.colors['bg_secondary'],
                fg=self.colors['text_secondary']).pack(anchor=tk.W, pady=5)
        
        entry_frame = tk.Frame(path_frame, bg=self.colors['bg_secondary'])
        entry_frame.pack(fill=tk.X, pady=5)
        
        tk.Entry(entry_frame, textvariable=self.install_path,
                font=self.fonts['body'], width=50).pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(entry_frame, text="Browse...", command=self.browse_install_path,
                 font=self.fonts['body'], bg=self.colors['accent'], fg='white',
                 relief=tk.RAISED, padx=15, pady=5).pack(side=tk.LEFT)

    def create_dependencies_tab(self):
        """Create dependencies check tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="  Dependencies  ")
        
        content = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        tk.Label(content, text="System Check",
                font=self.fonts['heading'], bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(pady=(0, 20))
        
        self.dep_text = tk.Text(content, height=15, font=self.fonts['body'],
                               bg='white', fg=self.colors['text_primary'],
                               relief=tk.SOLID, bd=1)
        self.dep_text.pack(fill=tk.BOTH, expand=True)
        
        btn_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="Check Dependencies",
                 command=self.check_dependencies,
                 font=self.fonts['button'], bg=self.colors['accent'],
                 fg='white', relief=tk.RAISED, padx=20, pady=8).pack()

    def create_installation_tab(self):
        """Create installation progress tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="  Install  ")
        
        content = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        tk.Label(content, text="Installation Progress",
                font=self.fonts['heading'], bg=self.colors['bg_secondary'],
                fg=self.colors['text_primary']).pack(pady=(0, 20))
        
        self.progress = ttk.Progressbar(content, mode='determinate', length=600)
        self.progress.pack(pady=10)
        
        self.status_label = tk.Label(content, text="Ready to install",
                                     font=self.fonts['body'],
                                     bg=self.colors['bg_secondary'],
                                     fg=self.colors['text_secondary'])
        self.status_label.pack(pady=5)
        
        # Log text
        log_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        log_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        scrollbar = tk.Scrollbar(log_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = tk.Text(log_frame, height=10, font=self.fonts['small'],
                               bg='#1e1e1e', fg='#00ff00',
                               yscrollcommand=scrollbar.set)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.log_text.yview)
        
        # Install button
        self.install_btn = tk.Button(content, text="Start Installation",
                                     command=self.start_installation,
                                     font=self.fonts['button'],
                                     bg=self.colors['success'], fg='white',
                                     relief=tk.RAISED, padx=30, pady=10)
        self.install_btn.pack(pady=15)

    def create_completion_tab(self):
        """Create completion tab"""
        tab = tk.Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(tab, text="  Complete  ")
        
        content = tk.Frame(tab, bg=self.colors['bg_secondary'])
        content.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        tk.Label(content, text="🎉", font=tkFont.Font(size=48),
                bg=self.colors['bg_secondary']).pack(pady=(0, 15))
        
        tk.Label(content, text="Installation Complete!",
                font=self.fonts['heading'], bg=self.colors['bg_secondary'],
                fg=self.colors['success']).pack(pady=(0, 10))
        
        self.summary_label = tk.Label(content, text="", font=self.fonts['body'],
                                      bg=self.colors['bg_secondary'],
                                      fg=self.colors['text_secondary'],
                                      justify=tk.LEFT)
        self.summary_label.pack(pady=15)
        
        btn_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame, text="Launch Application",
                 command=self.launch_application, font=self.fonts['button'],
                 bg=self.colors['success'], fg='white',
                 relief=tk.RAISED, padx=20, pady=8).pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="Finish", command=self.root.quit,
                 font=self.fonts['button'], bg=self.colors['accent'], fg='white',
                 relief=tk.RAISED, padx=20, pady=8).pack(side=tk.LEFT, padx=5)

    def create_navigation(self, parent):
        """Create navigation buttons"""
        nav_frame = tk.Frame(parent, bg='#374151', height=60, relief=tk.RAISED, bd=2)
        nav_frame.pack(fill=tk.X, side=tk.BOTTOM)
        nav_frame.pack_propagate(False)
        
        btn_frame = tk.Frame(nav_frame, bg='#374151')
        btn_frame.pack(expand=True)
        
        self.prev_btn = tk.Button(btn_frame, text="← Previous",
                                  command=self.prev_tab, font=self.fonts['button'],
                                  bg='#4b5563', fg='white', relief=tk.RAISED,
                                  padx=20, pady=8)
        self.prev_btn.pack(side=tk.LEFT, padx=10)
        
        self.next_btn = tk.Button(btn_frame, text="Next →",
                                  command=self.next_tab, font=self.fonts['button'],
                                  bg=self.colors['accent'], fg='white',
                                  relief=tk.RAISED, padx=20, pady=8)
        self.next_btn.pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame, text="Cancel", command=self.cancel_installation,
                 font=self.fonts['button'], bg=self.colors['error'], fg='white',
                 relief=tk.RAISED, padx=20, pady=8).pack(side=tk.LEFT, padx=10)

    def update_navigation(self):
        """Update navigation button states"""
        current_tab = self.notebook.index(self.notebook.select())
        total_tabs = self.notebook.index("end")
        
        self.prev_btn.config(state='normal' if current_tab > 0 else 'disabled')
        self.next_btn.config(state='normal' if current_tab < total_tabs - 1 else 'disabled')

    def prev_tab(self):
        """Go to previous tab"""
        current = self.notebook.index(self.notebook.select())
        if current > 0:
            self.notebook.select(current - 1)
        self.update_navigation()

    def next_tab(self):
        """Go to next tab"""
        current = self.notebook.index(self.notebook.select())
        total = self.notebook.index("end")
        if current < total - 1:
            self.notebook.select(current + 1)
        self.update_navigation()

    def browse_install_path(self):
        """Browse for installation path"""
        path = filedialog.askdirectory(initialdir=self.install_path.get())
        if path:
            self.install_path.set(path)

    def check_dependencies(self):
        """Check system dependencies"""
        self.dep_text.delete(1.0, tk.END)
        self.dep_text.insert(tk.END, "Checking system dependencies...\n\n")
        
        # Check Python
        self.dep_text.insert(tk.END, f"✓ Python {sys.version.split()[0]}\n")
        
        # Check packages
        packages = ['tkinter', 'PIL', 'pystray', 'PyInstaller']
        for pkg in packages:
            try:
                if pkg == 'tkinter':
                    import tkinter
                elif pkg == 'PIL':
                    from PIL import Image
                elif pkg == 'pystray':
                    import pystray
                elif pkg == 'PyInstaller':
                    import PyInstaller
                self.dep_text.insert(tk.END, f"✓ {pkg} available\n")
            except ImportError:
                self.dep_text.insert(tk.END, f"⚠ {pkg} not found (will be installed)\n")
        
        self.dep_text.insert(tk.END, "\n✓ System check complete\n")

    def start_installation(self):
        """Start installation process"""
        if self.installation_complete:
            self.next_tab()
            return
        
        self.install_btn.config(state='disabled', text="Installing...")
        self.log_text.delete(1.0, tk.END)
        self.prev_btn.config(state='disabled')
        self.next_btn.config(state='disabled')
        
        self.installation_thread = threading.Thread(target=self.install_application)
        self.installation_thread.daemon = True
        self.installation_thread.start()

    def install_application(self):
        """Main installation logic with executable building"""
        try:
            self.update_progress(0, "Starting installation...")
            
            install_dir = self.install_path.get()
            self.log_message(f"Creating directory: {install_dir}")
            os.makedirs(install_dir, exist_ok=True)
            
            # Step 1: Copy files
            self.update_progress(10, "Copying application files...")
            self.copy_application_files(install_dir)
            
            # Step 2: Install dependencies
            if self.install_dependencies.get():
                self.update_progress(30, "Installing dependencies...")
                self.install_python_dependencies()
            
            # Step 3: Build executable (NEW)
            exe_path = None
            if self.build_executable.get():
                self.update_progress(50, "Building executable...")
                exe_path = self.exe_builder.build_executable(install_dir)
                if not exe_path:
                    self.log_message("⚠ Executable build failed, continuing with Python scripts")
            
            # Step 4: Create shortcuts
            if self.create_shortcuts.get():
                self.update_progress(85, "Creating shortcuts...")
                if exe_path:
                    self.exe_builder.create_desktop_shortcut(exe_path)
                else:
                    self.create_python_shortcut(install_dir)
            
            # Step 5: Complete
            self.update_progress(100, "Installation complete!")
            self.log_message("=" * 50)
            self.log_message("✓ Installation completed successfully!")
            self.log_message("=" * 50)
            
            self.installation_complete = True
            self.update_completion_summary(install_dir, exe_path)
            
            self.root.after(0, lambda: messagebox.showinfo(
                "Installation Complete",
                "Remote Time/Date Setter Pro has been installed successfully!"
            ))
            
            self.root.after(0, lambda: self.next_btn.config(state='normal'))
            
        except Exception as e:
            self.log_message(f"✗ Installation failed: {e}")
            import traceback
            self.log_message(traceback.format_exc())
            self.root.after(0, lambda: messagebox.showerror(
                "Installation Failed",
                f"An error occurred during installation:\n{e}"
            ))

    def copy_application_files(self, install_dir):
        """Copy application files"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            
            files_to_copy = [
                "main.py", "timesettergui.py", "timeserver.py", "timeclient.py",
                "ntptimesync.py", "networkscanner.py", "config.py",
                "icon.ico", "icon.png"
            ]
            
            for filename in files_to_copy:
                src = os.path.join(current_dir, filename)
                if os.path.exists(src):
                    shutil.copy2(src, install_dir)
                    self.log_message(f"✓ Copied {filename}")
            
            # Copy gui_components folder
            gui_src = os.path.join(current_dir, "gui_components")
            gui_dst = os.path.join(install_dir, "gui_components")
            if os.path.exists(gui_src):
                shutil.copytree(gui_src, gui_dst, dirs_exist_ok=True)
                self.log_message("✓ Copied gui_components folder")
            
        except Exception as e:
            self.log_message(f"✗ Error copying files: {e}")
            raise

    def install_python_dependencies(self):
        """Install Python dependencies"""
        try:
            packages = ["pillow", "pystray", "pywin32", "winshell"]
            for pkg in packages:
                self.log_message(f"Installing {pkg}...")
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", pkg],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                self.log_message(f"✓ {pkg} installed")
        except Exception as e:
            self.log_message(f"⚠ Dependency installation warning: {e}")

    def create_python_shortcut(self, install_dir):
        """Create shortcut to Python script"""
        try:
            if sys.platform == 'win32':
                import winshell
                from win32com.client import Dispatch
                
                desktop = winshell.desktop()
                shortcut_path = os.path.join(desktop, "Remote Time Setter Pro.lnk")
                
                shell = Dispatch('WScript.Shell')
                shortcut = shell.CreateShortCut(shortcut_path)
                shortcut.Targetpath = sys.executable
                shortcut.Arguments = f'"{os.path.join(install_dir, "main.py")}"'
                shortcut.WorkingDirectory = install_dir
                shortcut.IconLocation = os.path.join(install_dir, "icon.ico")
                shortcut.save()
                
                self.log_message(f"✓ Shortcut created: {shortcut_path}")
        except Exception as e:
            self.log_message(f"⚠ Shortcut creation failed: {e}")

    def update_completion_summary(self, install_dir, exe_path):
        """Update completion summary"""
        install_type = "Full Installation" if self.install_type.get() == "full" else "Server Only"
        exe_built = "Yes" if exe_path else "No"
        
        summary = f"""Installation Type: {install_type}
Location: {install_dir}
Executable Built: {exe_built}
Desktop Shortcut: {'Yes' if self.create_shortcuts.get() else 'No'}

{f'Executable: {exe_path}' if exe_path else 'Run: python main.py'}

✓ Installation completed successfully!
{'✓ Custom icon will appear in Task Manager' if exe_path else ''}"""
        
        self.summary_label.config(text=summary)

    def launch_application(self):
        """Launch the installed application"""
        try:
            install_dir = self.install_path.get()
            
            # Try executable first
            exe_path = os.path.join(install_dir, "dist", "RemoteTimeSetterPro.exe")
            if os.path.exists(exe_path):
                subprocess.Popen([exe_path], cwd=os.path.dirname(exe_path))
                self.log_message(f"Launched: {exe_path}")
            else:
                # Fall back to Python script
                main_path = os.path.join(install_dir, "main.py")
                subprocess.Popen([sys.executable, main_path], cwd=install_dir)
                self.log_message(f"Launched: {main_path}")
        except Exception as e:
            messagebox.showerror("Launch Error", f"Could not launch application: {e}")

    def cancel_installation(self):
        """Cancel installation"""
        if messagebox.askyesno("Cancel", "Cancel installation?"):
            self.installation_cancelled = True
            self.root.quit()

    def center_window(self):
        """Center window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"+{x}+{y}")

    def update_progress(self, value, status):
        """Update progress bar and status"""
        self.root.after(0, lambda: self.progress.config(value=value))
        self.root.after(0, lambda: self.status_label.config(text=status))

    def log_message(self, message):
        """Add message to log"""
        log_entry = f"{message}\n"
        self.root.after(0, lambda: self.log_text.insert(tk.END, log_entry))
        self.root.after(0, lambda: self.log_text.see(tk.END))


def main():
    """Main entry point"""
    root = tk.Tk()
    app = InstallerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()