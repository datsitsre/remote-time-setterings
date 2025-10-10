
import os
import platform
import sys
import winshell



class ShortcutManager:
    '''
    This is the Shortcut Manager Template
    '''
    def __init__(self, gui_instance):
        self.gui = gui_instance

        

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
            
            if self.gui.install_type.get() == "server":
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

    def log_message(self, message):
        """Helper method to log messages"""
        log_entry = f"[INFO] {message}\n"
        if hasattr(self.gui, 'log_text'):
            self.gui.root.after(0, lambda: self.gui.log_text.insert('end', log_entry))
            self.gui.root.after(0, lambda: self.gui.log_text.see('end'))