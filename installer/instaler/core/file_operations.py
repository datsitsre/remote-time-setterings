"""File operations for the installer"""

import os
import shutil
import json
import datetime
import platform
import sys


class FileOperations:
    """Handles file copying and creation during installation"""
    
    def __init__(self, gui_instance):
        self.gui = gui_instance
    
    def copy_application_files(self, install_dir):
        """Copy application files to installation directory"""
        try:
            self.log_message("Starting file copy operation...")
            
            current_dir = os.path.dirname(os.path.abspath(__file__))
            # Go up two levels to get to project root
            current_dir = os.path.dirname(os.path.dirname(current_dir))
            self.log_message(f"Source directory: {current_dir}")
            
            install_type = self.gui.install_type.get()
            is_server_only = (install_type == "server")
            
            self.log_message(f"Installation type: {'Server Only' if is_server_only else 'Full Installation'}")
            
            # Define essential files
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
            
            # Copy directories
            directories_to_copy = []
            
            if not is_server_only:
                directories_to_copy.extend(["gui_components", "assets", "docs"])
            else:
                directories_to_copy.extend(["gui_components"])
            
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
                from .server_file import ServerConfig
                launcher_gen = ServerConfig()
                launcher_gen.create_gui_server_launcher(install_dir)
                launcher_gen.create_server_config(install_dir)
                launcher_gen.create_server_startup_scripts(install_dir)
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
    
    def create_installation_info(self, install_dir):
        """Create installation information file"""
        try:
            install_info = {
                "application": "Remote Time/Date Setter Pro",
                "version": "1.0.0",
                "installation_type": self.gui.install_type.get(),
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
                    "create_shortcuts": self.gui.create_shortcuts.get(),
                    "auto_start": self.gui.auto_start.get(),
                    "install_dependencies": self.gui.install_dependencies.get(),
                    "add_to_path": self.gui.add_to_path.get()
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
            print(f"Error removing directory: {{e}}")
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
    
    def log_message(self, message):
        """Helper method to log messages"""
        log_entry = f"[INFO] {message}\n"
        if hasattr(self.gui, 'log_text'):
            self.gui.root.after(0, lambda: self.gui.log_text.insert('end', log_entry))
            self.gui.root.after(0, lambda: self.gui.log_text.see('end'))