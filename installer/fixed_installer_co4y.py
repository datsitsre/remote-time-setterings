#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro Installer - FIXED Program Files Copy
Advanced installer with proper file copying to Program Files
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
    """Main installer GUI class with fixed Program Files copying"""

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

        # Installation state
        self.installation_cancelled = False
        self.installation_complete = False
        self.installation_thread = None

        # Set default installation path
        default_path = self.get_default_install_path()
        self.install_path.set(default_path)

        # Create UI (abbreviated for focus)
        self.create_minimal_ui()

    def get_default_install_path(self):
        """Get default installation path based on platform and permissions"""
        system = platform.system()
        if system == "Windows":
            # Try Program Files first, fallback to user directory if no admin rights
            try:
                program_files = os.environ.get('PROGRAMFILES', 'C:\\Program Files')
                test_path = os.path.join(program_files, 'Remote Time Setter Pro')
                
                # Test if we can write to Program Files
                test_dir = os.path.join(program_files, 'test_write_access')
                try:
                    os.makedirs(test_dir, exist_ok=True)
                    os.rmdir(test_dir)
                    return test_path  # We have admin rights
                except (PermissionError, OSError):
                    # Fall back to user directory
                    user_programs = os.path.join(os.environ.get('USERPROFILE', 'C:\\Users\\Default'), 'Programs')
                    return os.path.join(user_programs, 'Remote Time Setter Pro')
            except:
                return os.path.join(os.path.expanduser("~"), "Remote Time Setter Pro")
        elif system == "Darwin":
            return "/Applications/Remote Time Setter Pro"
        else:  # Linux
            return os.path.expanduser("~/Applications/Remote Time Setter Pro")

    def create_minimal_ui(self):
        """Create minimal UI for testing"""
        main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Title
        title_label = tk.Label(main_frame,
                               text="Remote Time/Date Setter Pro Installer",
                               font=tkFont.Font(family='Segoe UI', size=14, weight='bold'),
                               bg=self.colors['bg_primary'],
                               fg=self.colors['text_primary'])
        title_label.pack(pady=(0, 20))

        # Installation path
        path_frame = tk.Frame(main_frame, bg=self.colors['bg_primary'])
        path_frame.pack(fill=tk.X, pady=10)

        tk.Label(path_frame, text="Installation Path:",
                font=tkFont.Font(family='Segoe UI', size=10),
                bg=self.colors['bg_primary'],
                fg=self.colors['text_primary']).pack(anchor=tk.W)

        path_entry_frame = tk.Frame(path_frame, bg=self.colors['bg_primary'])
        path_entry_frame.pack(fill=tk.X, pady=5)

        self.path_entry = tk.Entry(path_entry_frame, textvariable=self.install_path,
                                  font=tkFont.Font(family='Segoe UI', size=9), width=50)
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        browse_btn = tk.Button(path_entry_frame, text="Browse...",
                              command=self.browse_path,
                              bg=self.colors['accent'], fg='white')
        browse_btn.pack(side=tk.RIGHT, padx=(10, 0))

        # Installation type
        type_frame = tk.Frame(main_frame, bg=self.colors['bg_primary'])
        type_frame.pack(fill=tk.X, pady=20)

        tk.Label(type_frame, text="Installation Type:",
                font=tkFont.Font(family='Segoe UI', size=10, weight='bold'),
                bg=self.colors['bg_primary'],
                fg=self.colors['text_primary']).pack(anchor=tk.W)

        tk.Radiobutton(type_frame, text="Full Installation",
                      variable=self.install_type, value="full",
                      bg=self.colors['bg_primary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, pady=2)

        tk.Radiobutton(type_frame, text="Server Only",
                      variable=self.install_type, value="server",
                      bg=self.colors['bg_primary'],
                      fg=self.colors['text_primary']).pack(anchor=tk.W, pady=2)

        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='determinate', length=400)
        self.progress.pack(pady=20)

        # Status label
        self.status_label = tk.Label(main_frame, text="Ready to install...",
                                    font=tkFont.Font(family='Segoe UI', size=9),
                                    bg=self.colors['bg_primary'],
                                    fg=self.colors['text_primary'])
        self.status_label.pack(pady=5)

        # Log text
        self.log_text = tk.Text(main_frame, height=12, width=80,
                               font=tkFont.Font(family='Consolas', size=8))
        self.log_text.pack(pady=10, fill=tk.BOTH, expand=True)

        # Install button
        self.install_btn = tk.Button(main_frame, text="Start Installation",
                                    command=self.start_installation,
                                    font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                                    bg=self.colors['success'], fg='white',
                                    padx=30, pady=10)
        self.install_btn.pack(pady=20)

    def set_window_icon(self):
        """Set window icon"""
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            icon_path = os.path.join(current_dir, "icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Could not set window icon: {e}")

    def browse_path(self):
        """Browse for installation path"""
        path = filedialog.askdirectory(initialdir=os.path.dirname(self.install_path.get()))
        if path:
            self.install_path.set(os.path.join(path, "Remote Time Setter Pro"))

    def start_installation(self):
        """Start the installation process"""
        if self.installation_complete:
            return

        self.install_btn.config(state=tk.DISABLED, text="Installing...")
        self.log_text.delete(1.0, tk.END)
        
        self.installation_thread = threading.Thread(target=self.install_application)
        self.installation_thread.daemon = True
        self.installation_thread.start()

    def install_application(self):
        """Main installation logic with proper file copying"""
        try:
            self.update_progress(0, "Starting installation...")
            self.log_message("Starting Remote Time/Date Setter Pro installation")

            install_dir = self.install_path.get()
            self.log_message(f"Target installation directory: {install_dir}")

            # Check and create installation directory
            self.create_install_directory(install_dir)

            self.update_progress(20, "Copying application files...")
            self.copy_application_files_fixed(install_dir)

            self.update_progress(60, "Creating icons and shortcuts...")
            self.create_application_icons(install_dir)

            self.update_progress(80, "Finalizing installation...")
            self.create_installation_info(install_dir)

            self.update_progress(100, "Installation complete!")
            self.log_message("Installation completed successfully!")
            
            self.installation_complete = True
            self.install_btn.config(text="Installation Complete!", bg=self.colors['success'])

        except Exception as e:
            self.log_message(f"Installation failed: {str(e)}")
            self.update_progress(0, f"Installation failed: {str(e)}")
            messagebox.showerror("Installation Error", f"Installation failed: {str(e)}")
            self.install_btn.config(state=tk.NORMAL, text="Start Installation")

    def create_install_directory(self, install_dir):
        """Create installation directory with proper error handling"""
        try:
            self.log_message(f"Creating installation directory: {install_dir}")
            
            # Ensure parent directories exist
            parent_dir = os.path.dirname(install_dir)
            if not os.path.exists(parent_dir):
                self.log_message(f"Creating parent directories: {parent_dir}")
                os.makedirs(parent_dir, exist_ok=True)
            
            # Create the main installation directory
            if not os.path.exists(install_dir):
                os.makedirs(install_dir, exist_ok=True)
                self.log_message(f"Successfully created: {install_dir}")
            else:
                self.log_message(f"Directory already exists: {install_dir}")
            
            # Test write permissions
            test_file = os.path.join(install_dir, "test_write.txt")
            try:
                with open(test_file, 'w') as f:
                    f.write("test")
                os.remove(test_file)
                self.log_message("Write permissions verified")
            except Exception as e:
                raise Exception(f"Cannot write to installation directory: {e}")
                
        except Exception as e:
            self.log_message(f"Failed to create installation directory: {e}")
            raise

    def copy_application_files_fixed(self, install_dir):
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

    def create_server_launcher(self, install_dir):
        """Create server launcher script"""
        launcher_content = f'''#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro - Server Launcher
"""
import sys
import os
import datetime

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def main():
    print("Remote Time/Date Setter Pro - Server Mode")
    print("=" * 50)
    print(f"Started: {{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}}")
    print(f"Installation: {{current_dir}}")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    try:
        # Import and start the server
        from timeserver import TimeServer
        from config import SERVER_PORT
        
        server = TimeServer(SERVER_PORT)
        print(f"Starting server on port {{SERVER_PORT}}...")
        server.start_server()
        
    except ImportError as e:
        print(f"Error: Could not import required modules: {{e}}")
        print("Please ensure all application files are installed correctly.")
        input("Press Enter to exit...")
        return False
    except Exception as e:
        print(f"Server error: {{e}}")
        input("Press Enter to exit...")
        return False
    
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\\nServer stopped by user")
'''
        
        launcher_path = os.path.join(install_dir, "server_launcher.py")
        with open(launcher_path, 'w', encoding='utf-8') as f:
            f.write(launcher_content)
        
        self.log_message("Created server launcher script")

    def create_server_config(self, install_dir):
        """Create server configuration file"""
        config_content = {
            "server_mode": True,
            "installation_type": "server",
            "installation_date": datetime.datetime.now().isoformat(),
            "installation_path": install_dir,
            "server_settings": {
                "port": 50908,
                "bind_address": "0.0.0.0",
                "max_connections": 10,
                "timeout": 30
            }
        }
        
        config_path = os.path.join(install_dir, "server_config.json")
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config_content, f, indent=2)
        
        self.log_message("Created server configuration file")

    def create_application_icons(self, install_dir):
        """Create application icons"""
        try:
            self.log_message("Creating application icons...")
            
            # Create a simple icon using tkinter
            temp_root = tk.Tk()
            temp_root.withdraw()
            
            size = 64
            icon = tk.PhotoImage(width=size, height=size)
            
            # Create a simple clock face icon
            center_x, center_y = size // 2, size // 2
            
            # Fill background
            for x in range(size):
                for y in range(size):
                    icon.put("#E3F2FD", (x, y))
            
            # Draw clock circle
            radius = size // 2 - 8
            for angle in range(360):
                x = int(center_x + radius * math.cos(math.radians(angle)))
                y = int(center_y + radius * math.sin(math.radians(angle)))
                if 0 <= x < size and 0 <= y < size:
                    icon.put("#0958CE", (x, y))
            
            # Save as PNG
            png_path = os.path.join(install_dir, "icon.png") 
            icon.write(png_path, format="png")
            
            # Try to create ICO file
            try:
                from PIL import Image
                img = Image.open(png_path)
                ico_path = os.path.join(install_dir, "icon.ico")
                img.save(ico_path, format='ICO', sizes=[(64, 64), (32, 32), (16, 16)])
                self.log_message("Created ICO icon file")
            except ImportError:
                # Fallback: copy PNG as ICO
                ico_path = os.path.join(install_dir, "icon.ico")
                shutil.copy2(png_path, ico_path)
                self.log_message("Created basic icon file")
            
            temp_root.destroy()
            self.log_message("✓ Application icons created")
            
        except Exception as e:
            self.log_message(f"Warning: Could not create icons: {e}")

    def create_installation_info(self, install_dir):
        """Create installation information file"""
        try:
            install_info = {
                "application": "Remote Time/Date Setter Pro",
                "version": "1.0.0",
                "installation_type": self.install_type.get(),
                "installation_date": datetime.datetime.now().isoformat(),
                "installation_path": install_dir,
                "system_info": {
                    "platform": platform.system(),
                    "python_version": sys.version.split()[0],
                    "architecture": platform.machine()
                }
            }
            
            info_path = os.path.join(install_dir, "installation_info.json")
            with open(info_path, 'w', encoding='utf-8') as f:
                json.dump(install_info, f, indent=2)
            
            self.log_message("Created installation info file")
            
        except Exception as e:
            self.log_message(f"Warning: Could not create installation info: {e}")

    def create_uninstaller(self, install_dir):
        """Create uninstaller script"""
        uninstaller_content = f'''#!/usr/bin/env python3
"""
Uninstaller for Remote Time/Date Setter Pro
"""
import os
import shutil

def main():
    install_dir = r"{install_dir}"
    
    print("Uninstalling Remote Time/Date Setter Pro...")
    print(f"Installation directory: {{install_dir}}")
    
    if os.path.exists(install_dir):
        try:
            shutil.rmtree(install_dir)
            print("✓ Removed installation directory")
            print("Uninstallation complete!")
            return True
        except Exception as e:
            print(f"✗ Error removing directory: {{e}}")
            return False
    else:
        print("Installation directory not found")
        return False

if __name__ == "__main__":
    main()
    input("Press Enter to exit...")
'''
        
        uninstaller_path = os.path.join(install_dir, "uninstaller.py")
        with open(uninstaller_path, 'w', encoding='utf-8') as f:
            f.write(uninstaller_content)
        
        self.log_message("Created uninstaller script")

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

    def update_progress(self, value, status):
        """Update progress bar and status"""
        self.root.after(0, lambda: self.progress.config(value=value))
        self.root.after(0, lambda: self.status_label.config(text=status))

    def log_message(self, message):
        """Add message to log"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        self.root.after(0, lambda: self.log_text.insert(tk.END, log_entry))
        self.root.after(0, lambda: self.log_text.see(tk.END))

def main():
    """Main function"""
    root = tk.Tk()
    app = InstallerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()