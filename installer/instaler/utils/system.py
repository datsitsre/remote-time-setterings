import os
import platform
import sys




class SystemManager:
    '''
    This is system manager class
    '''
    def __init__(self, gui_instance):
        self.gui = gui_instance
    
    def setup__auto_start(self, install_dir):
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

    def log_message(self, message):
        """Helper method to log messages"""
        log_entry = f"[INFO] {message}\n"
        if hasattr(self.gui, 'log_text'):
            self.gui.root.after(0, lambda: self.gui.log_text.insert('end', log_entry))
            self.gui.root.after(0, lambda: self.gui.log_text.see('end'))