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
                      command=self.on_install_type_change,
                      font=self.fonts['heading'], bg=self.colors['bg_primary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, padx=15)
        
        tk.Label(full_frame, text="Complete GUI application with all features:\n• Time/Date setter • NTP sync • Network scanner • Server mode",
                font=self.fonts['body'], bg=self.colors['bg_primary'],
                fg=self.colors['text_secondary'], justify=tk.LEFT).pack(anchor=tk.W, padx=30, pady=(0, 5))
        
        # Server only
        server_frame = tk.Frame(content, bg=self.colors['bg_primary'],
                               relief=tk.RAISED, bd=2)
        server_frame.pack(fill=tk.X, pady=8, ipady=15)
        
        tk.Radiobutton(server_frame, text="Server Only",
                      variable=self.install_type, value="server",
                      command=self.on_install_type_change,
                      font=self.fonts['heading'], bg=self.colors['bg_primary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, padx=15)
        
        tk.Label(server_frame, text="Lightweight server component:\n• Receives time updates from other computers • Minimal resources • No GUI",
                font=self.fonts['body'], bg=self.colors['bg_primary'],
                fg=self.colors['text_secondary'], justify=tk.LEFT).pack(anchor=tk.W, padx=30, pady=(0, 5))
    
    def on_install_type_change(self):
        """Handle installation type change"""
        is_server = (self.install_type.get() == "server")
        
        # Disable exe building for server-only
        if is_server:
            self.build_executable.set(False)
            if hasattr(self, 'exe_checkbox'):
                self.exe_checkbox.config(state='disabled')
        else:
            self.build_executable.set(True)
            if hasattr(self, 'exe_checkbox'):
                self.exe_checkbox.config(state='normal')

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
        
        self.exe_checkbox = tk.Checkbutton(
            exe_frame, text="🚀 Build Standalone Executable (Recommended)",
            variable=self.build_executable, font=self.fonts['heading'],
            bg=self.colors['accent'], fg='white',
            selectcolor=self.colors['accent']
        )
        self.exe_checkbox.pack(anchor=tk.W, padx=15)
        
        tk.Label(exe_frame, text="Creates RemoteTimeSetterPro.exe with custom icon visible in Task Manager\n(Only available for Full Installation)",
                font=self.fonts['small'], bg=self.colors['accent'], fg='white',
                wraplength=600, justify=tk.LEFT).pack(anchor=tk.W, padx=30, pady=(0, 5))
        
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
            install_type = self.install_type.get()
            is_server_only = (install_type == "server")
            
            self.log_message(f"Creating directory: {install_dir}")
            os.makedirs(install_dir, exist_ok=True)
            
            # Step 1: Copy files
            self.update_progress(10, "Copying application files...")
            self.copy_application_files(install_dir)
            
            # Step 2: Install dependencies
            if self.install_dependencies.get():
                self.update_progress(30, "Installing dependencies...")
                self.install_python_dependencies(is_server_only)
            
            # Step 3: Build executable (only for full installation)
            exe_path = None
            if self.build_executable.get() and not is_server_only:
                self.update_progress(50, "Building executable...")
                exe_path = self.exe_builder.build_executable(install_dir)
                if not exe_path:
                    self.log_message("⚠ Executable build failed, continuing with Python scripts")
            elif is_server_only:
                self.log_message("⊗ Skipping executable build (server only)")
            
            # Step 4: Create shortcuts
            if self.create_shortcuts.get():
                self.update_progress(85, "Creating shortcuts...")
                if exe_path:
                    self.exe_builder.create_desktop_shortcut(exe_path)
                else:
                    self.create_python_shortcut(install_dir, is_server_only)
            
            # Step 5: Complete
            self.update_progress(100, "Installation complete!")
            self.log_message("=" * 50)
            self.log_message("✓ Installation completed successfully!")
            if is_server_only:
                self.log_message("✓ Server-only installation - minimal footprint")
            self.log_message("=" * 50)
            
            self.installation_complete = True
            self.update_completion_summary(install_dir, exe_path, is_server_only)
            
            self.root.after(0, lambda: messagebox.showinfo(
                "Installation Complete",
                f"Remote Time/Date Setter Pro ({'Server Only' if is_server_only else 'Full'}) has been installed successfully!"
            ))
            
            self.root.after(0, lambda: self.next_btn.config(state='normal'))
            
        except Exception as e:
            self.log_message(f"✗ Installation failed: {e}")
            import traceback
            self.log_message(traceback.format_exc())
            self.root.after(0, lambda: messagebox.showerror(
                "Installation Failed",
                f"An error occurred during installation: {e}"))

    def copy_application_files(self, install_dir):
        """Copy application files based on installation type"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            install_type = self.install_type.get()
            is_server_only = (install_type == "server")
            
            self.log_message(f"Installation type: {install_type}")
            
            # Essential files for both types
            essential_files = [
                "timeserver.py",
                "config.py",
                "icon.ico",
                "icon.png"
            ]
            
            # Full installation files (GUI and client)
            full_files = [
                "main.py",
                "timesettergui.py",
                "timeclient.py",
                "ntptimesync.py",
                "networkscanner.py"
            ]
            
            # Determine which files to copy
            if is_server_only:
                files_to_copy = essential_files + ["server_launcher.py"]
                self.log_message("Installing SERVER ONLY components...")
            else:
                files_to_copy = essential_files + full_files
                self.log_message("Installing FULL application...")
            
            # Copy files
            for filename in files_to_copy:
                src = os.path.join(current_dir, filename)
                if os.path.exists(src):
                    shutil.copy2(src, install_dir)
                    self.log_message(f"✓ Copied {filename}")
                elif filename == "server_launcher.py" and is_server_only:
                    # Create server launcher if it doesn't exist
                    self.create_gui_server_launcher(install_dir)
                else:
                    self.log_message(f"⚠ {filename} not found, skipping")
            
            # Copy gui_components folder only for full installation
            if not is_server_only:
                gui_src = os.path.join(current_dir, "gui_components")
                gui_dst = os.path.join(install_dir, "gui_components")
                if os.path.exists(gui_src):
                    shutil.copytree(gui_src, gui_dst, dirs_exist_ok=True)
                    self.log_message("✓ Copied gui_components folder")
            else:
                self.log_message("⊗ Skipping gui_components (server only)")
            
            self.log_message(f"✓ File copy completed ({len(files_to_copy)} files)")
            
        except Exception as e:
            self.log_message(f"✗ Error copying files: {e}")
            raise
    
    def create_gui_server_launcher(self, install_dir):
        """Create the GUI server launcher file with complete functionality"""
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
                import shutil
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
        
  
    def install_python_dependencies(self, is_server_only=False):
        """Install Python dependencies based on installation type"""
        try:
            if is_server_only:
                # Server only needs minimal dependencies
                packages = []
                self.log_message("⊗ No additional packages needed for server-only mode")
            else:
                # Full installation needs GUI packages
                packages = ["pillow", "pystray", "pywin32", "winshell"]
                
            for pkg in packages:
                self.log_message(f"Installing {pkg}...")
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", pkg],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE
                )
                self.log_message(f"✓ {pkg} installed")
                
            if not packages:
                self.log_message("✓ Dependencies check complete")
        except Exception as e:
            self.log_message(f"⚠ Dependency installation warning: {e}")

    def create_python_shortcut(self, install_dir, is_server_only=False):
        """Create shortcut to Python script"""
        try:
            if sys.platform == 'win32':
                import winshell
                from win32com.client import Dispatch
                
                desktop = winshell.desktop()
                
                if is_server_only:
                    shortcut_name = "Remote Time Setter Pro Server.lnk"
                    target_script = "server_launcher.py"
                else:
                    shortcut_name = "Remote Time Setter Pro.lnk"
                    target_script = "main.py"
                
                shortcut_path = os.path.join(desktop, shortcut_name)
                
                shell = Dispatch('WScript.Shell')
                shortcut = shell.CreateShortCut(shortcut_path)
                shortcut.Targetpath = sys.executable
                shortcut.Arguments = f'"{os.path.join(install_dir, target_script)}"'
                shortcut.WorkingDirectory = install_dir
                shortcut.IconLocation = os.path.join(install_dir, "icon.ico")
                shortcut.save()
                
                self.log_message(f"✓ Shortcut created: {shortcut_path}")
        except Exception as e:
            self.log_message(f"⚠ Shortcut creation failed: {e}")

    def update_completion_summary(self, install_dir, exe_path, is_server_only=False):
        """Update completion summary"""
        if is_server_only:
            install_type = "Server Only"
            components = "Time Server (lightweight)"
        else:
            install_type = "Full Installation"
            components = "GUI, Server, Client, Scanner, NTP Sync"
        
        exe_built = "Yes" if exe_path else "No"
        
        summary = f"""Installation Type: {install_type}
Components: {components}
Location: {install_dir}
{'Executable Built: ' + exe_built if not is_server_only else ''}
Desktop Shortcut: {'Yes' if self.create_shortcuts.get() else 'No'}

{f'Executable: {exe_path}' if exe_path else f'Run: python {"server_launcher.py" if is_server_only else "main.py"}'}

✓ Installation completed successfully!
{('✓ Custom icon will appear in Task Manager' if exe_path else '') if not is_server_only else '✓ Lightweight server installation'}"""
        
        self.summary_label.config(text=summary)

    def launch_application(self):
        """Launch the installed application"""
        try:
            install_dir = self.install_path.get()
            is_server_only = (self.install_type.get() == "server")
            
            # Try executable first (full installation only)
            if not is_server_only:
                exe_path = os.path.join(install_dir, "dist", "RemoteTimeSetterPro.exe")
                if os.path.exists(exe_path):
                    subprocess.Popen([exe_path], cwd=os.path.dirname(exe_path))
                    self.log_message(f"Launched: {exe_path}")
                    return
            
            # Fall back to Python script
            if is_server_only:
                script_path = os.path.join(install_dir, "server_launcher.py")
                script_name = "Server"
            else:
                script_path = os.path.join(install_dir, "main.py")
                script_name = "Application"
            
            if os.path.exists(script_path):
                subprocess.Popen([sys.executable, script_path], cwd=install_dir)
                self.log_message(f"Launched: {script_path}")
                messagebox.showinfo(
                    f"{script_name} Launched",
                    f"Remote Time/Date Setter Pro {script_name} has been started!"
                )
            else:
                messagebox.showerror(
                    "Launch Error",
                    f"Could not find {script_path}"
                )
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