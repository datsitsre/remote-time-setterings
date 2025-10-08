#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro Installer
Advanced installer with GUI for full program or server-only installation
"""

import os
import sys
import tkinter as tk
import subprocess
from tkinter import messagebox

# Add installer package to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                        

from instaler.gui_test.base import InstallerGUIBase
from instaler.gui_test.tabs import TabsMixin
from instaler.core.installation import InstallationManager
from instaler.utils.dependencies import DependencyManager
from instaler.utils.shortcuts import ShortcutManager

class InstallerGUI(InstallerGUIBase, TabsMixin, DependencyManager, InstallationManager, ShortcutManager):
    """Main installer GUI class combining all components"""
    
    def __init__(self, root):
        # Initialize base class
        super().__init__(root)
        
        # Set default installation path
        default_path = self.get_default_install_path()
        self.install_path.set(default_path)
        
        # Create UI
        self.create_ui()
        
        # Center window
        self.center_window()
        
        # Initialize navigation after UI is created
        self.root.after(100, self.update_navigation)
        
        # Setup managers
        self.installation_manager = InstallationManager(self)
        self.dependency_manager = DependencyManager(self)
        self.shortcuts = ShortcutManager(self)
    
    def start_installation(self):
        """Start the installation process"""
        self.installation_manager.start_installation()
    
    def check_dependencies(self):
        """Check system dependencies"""
        self.dependency_manager.check_dependencies()

    def create_shortcuts_system(self):
        """Create shortcuts"""
        self.shortcuts.create_application_shortcuts()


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
    
    def log_message(self, message):
        """Add message to installation log"""
        log_entry = f"[INFO] {message}\n"
        if hasattr(self, 'log_text'):
            self.root.after(0, lambda: self.log_text.insert('end', log_entry))
            self.root.after(0, lambda: self.log_text.see('end'))

def main():
    """Main function to run the installer"""
    root = tk.Tk()
    app = InstallerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()