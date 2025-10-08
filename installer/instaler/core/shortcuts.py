import os
import platform
import sys

class Shortcut: 
    
    def __init__(self, gui_instance):
        self.gui = gui_instance
    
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