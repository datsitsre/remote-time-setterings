# system_tray.py - System Tray Mixin
import tkinter as tk
from tkinter import messagebox
import threading
import sys
import os

# Check for system tray support
try:
    import pystray
    from PIL import Image, ImageDraw
    PYSTRAY_AVAILABLE = True
except ImportError:
    PYSTRAY_AVAILABLE = False
    print("Warning: pystray not installed. System tray features will be disabled.")
    print("Install with: pip install pystray pillow")

class SystemTrayMixin:
    """Mixin for system tray functionality"""
    
    def setup_system_tray(self):
        """Setup system tray icon and menu"""
        if not PYSTRAY_AVAILABLE:
            print("System tray not available - pystray not installed")
            return False
            
        try:
            # Create tray icon
            self.create_tray_icon()
            
            # Setup window close behavior
            self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)
            
            # Add minimize to tray option
            self.minimize_to_tray = tk.BooleanVar(value=False)
            
            print("System tray setup successful")
            return True
            
        except Exception as e:
            print(f"Failed to setup system tray: {e}")
            return False
    
    def create_tray_icon(self):
        """Create the system tray icon"""
        if not PYSTRAY_AVAILABLE:
            return
            
        try:
            # Create icon image
            icon_image = self.create_tray_image()
            
            # Create menu
            menu = pystray.Menu(
                pystray.MenuItem("Show", self.show_window, default=True),
                pystray.MenuItem("Hide", self.hide_window),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Set Time", self.tray_set_time),
                pystray.MenuItem("NTP Sync", self.tray_ntp_sync),
                pystray.MenuItem("Start Server", self.tray_toggle_server),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem(
                    "Start with Windows", 
                    self.toggle_startup,
                    checked=lambda item: self.check_startup_status()
                ),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("About", self.tray_about),
                pystray.MenuItem("Exit", self.quit_application)
            )
            
            # Create system tray icon
            self.tray_icon = pystray.Icon(
                "RemoteTimeSetterPro",
                icon_image,
                "Remote Time/Date Setter Pro",
                menu
            )
            
            # Start tray icon in separate thread
            self.tray_thread = threading.Thread(target=self.run_tray_icon, daemon=True)
            self.tray_thread.start()
            
        except Exception as e:
            print(f"Error creating tray icon: {e}")
            self.tray_icon = None
    
    def create_tray_image(self):
        """Create icon image for system tray"""
        # Create a simple clock icon
        size = 64
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Draw clock circle
        draw.ellipse([4, 4, size-4, size-4], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
        
        # Draw clock hands
        center = size // 2
        # Hour hand
        draw.line([center, center, center, size//4], fill=(0, 0, 0, 255), width=3)
        # Minute hand
        draw.line([center, center, size-8, center], fill=(0, 0, 0, 255), width=2)
        
        # Draw center dot
        draw.ellipse([center-3, center-3, center+3, center+3], fill=(0, 0, 0, 255))
        
        return image
    
    def run_tray_icon(self):
        """Run the tray icon (blocking call)"""
        if self.tray_icon:
            try:
                self.tray_icon.run()
            except Exception as e:
                print(f"Tray icon error: {e}")
    
    def show_window(self, icon=None, item=None):
        """Show the main window"""
        self.root.after(0, self._show_window)
    
    def _show_window(self):
        """Internal method to show window in main thread"""
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def hide_window(self, icon=None, item=None):
        """Hide the main window"""
        self.root.after(0, self.root.withdraw)
    
    def on_window_close(self):
        """Handle window close event"""
        if hasattr(self, 'minimize_to_tray') and self.minimize_to_tray.get():
            self.hide_window()
        else:
            response = messagebox.askyesnocancel(
                "Exit Application",
                "Do you want to minimize to system tray?\n\n" +
                "Yes - Minimize to tray\n" +
                "No - Exit application\n" +
                "Cancel - Keep window open"
            )
            
            if response is True:  # Yes - minimize to tray
                self.hide_window()
                if PYSTRAY_AVAILABLE and self.tray_icon:
                    self.show_tray_notification(
                        "Minimized to Tray",
                        "Application is running in the system tray"
                    )
            elif response is False:  # No - exit
                self.quit_application()
            # Cancel - do nothing
    
    def quit_application(self, icon=None, item=None):
        """Quit the application"""
        if hasattr(self, 'tray_icon') and self.tray_icon:
            self.tray_icon.stop()
        
        if hasattr(self, 'server') and self.server and self.server.running:
            self.server.stop_server()
        
        self.root.quit()
        self.root.destroy()
        sys.exit(0)
    
    def tray_set_time(self, icon=None, item=None):
        """Open Set Time tab from tray"""
        self.show_window()
        self.root.after(100, lambda: self.notebook.select(0))
    
    def tray_ntp_sync(self, icon=None, item=None):
        """Open NTP Sync tab from tray"""
        self.show_window()
        self.root.after(100, lambda: self.notebook.select(1))
    
    def tray_toggle_server(self, icon=None, item=None):
        """Toggle server from tray"""
        self.root.after(0, self.toggle_server)
        
        # Update menu item text
        if hasattr(self, 'server') and self.server and self.server.running:
            status = "Server started"
        else:
            status = "Server stopped"
        
        self.show_tray_notification("Server Status", status)
    
    def tray_about(self, icon=None, item=None):
        """Show about dialog from tray"""
        self.show_window()
        self.root.after(100, lambda: self.notebook.select(self.notebook.index("end") - 1))
    
    def show_tray_notification(self, title, message):
        """Show system tray notification"""
        if PYSTRAY_AVAILABLE and hasattr(self, 'tray_icon') and self.tray_icon:
            try:
                # Note: notify method might not work on all platforms
                if hasattr(self.tray_icon, 'notify'):
                    self.tray_icon.notify(message, title)
                else:
                    print(f"Tray notification: {title} - {message}")
            except Exception as e:
                print(f"Could not show notification: {e}")
    
    def update_tray_menu(self):
        """Update tray menu items (if needed)"""
        # This can be extended to dynamically update menu items
        pass
    
    def toggle_startup(self):
        """Toggle start with Windows functionality"""
        try:
            import platform
            system = platform.system()
            
            if system == "Windows":
                # Windows implementation using registry
                try:
                    import winreg
                    
                    # Registry key for startup programs
                    key_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"
                    app_name = "RemoteTimeSetterPro"
                    
                    # Get the path to the current Python script
                    import sys
                    if getattr(sys, 'frozen', False):
                        # Running as compiled exe
                        app_path = sys.executable
                    else:
                        # Running as Python script
                        app_path = f'"{sys.executable}" "{os.path.abspath(sys.argv[0])}"'
                    
                    # Open registry key
                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, 
                                       winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE)
                    
                    # Check if already in startup
                    try:
                        existing_value = winreg.QueryValueEx(key, app_name)[0]
                        # Remove from startup
                        winreg.DeleteValue(key, app_name)
                        winreg.CloseKey(key)
                        
                        messagebox.showinfo("Startup Settings", 
                                          "Remote Time/Date Setter Pro has been removed from Windows startup.")
                        self.show_tray_notification("Startup Disabled", 
                                                   "Application will no longer start with Windows")
                        return False
                        
                    except FileNotFoundError:
                        # Add to startup
                        winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, app_path)
                        winreg.CloseKey(key)
                        
                        messagebox.showinfo("Startup Settings", 
                                          "Remote Time/Date Setter Pro has been added to Windows startup.")
                        self.show_tray_notification("Startup Enabled", 
                                                   "Application will start automatically with Windows")
                        return True
                        
                except Exception as e:
                    print(f"Registry error: {e}")
                    # Fallback to startup folder method
                    self.toggle_startup_folder()
                    
            elif system == "Darwin":  # macOS
                # macOS implementation using LaunchAgent
                plist_path = os.path.expanduser(
                    "~/Library/LaunchAgents/com.remotetimesetter.plist"
                )
                
                if os.path.exists(plist_path):
                    # Remove from startup
                    os.remove(plist_path)
                    messagebox.showinfo("Startup Settings", 
                                      "Remote Time/Date Setter Pro has been removed from macOS startup.")
                    return False
                else:
                    # Add to startup
                    self.create_macos_launch_agent(plist_path)
                    messagebox.showinfo("Startup Settings", 
                                      "Remote Time/Date Setter Pro has been added to macOS startup.")
                    return True
                    
            elif system == "Linux":
                # Linux implementation using .desktop file in autostart
                autostart_dir = os.path.expanduser("~/.config/autostart")
                desktop_file = os.path.join(autostart_dir, "remote-time-setter-pro.desktop")
                
                if os.path.exists(desktop_file):
                    # Remove from startup
                    os.remove(desktop_file)
                    messagebox.showinfo("Startup Settings", 
                                      "Remote Time/Date Setter Pro has been removed from startup.")
                    return False
                else:
                    # Add to startup
                    os.makedirs(autostart_dir, exist_ok=True)
                    self.create_linux_autostart(desktop_file)
                    messagebox.showinfo("Startup Settings", 
                                      "Remote Time/Date Setter Pro has been added to startup.")
                    return True
            else:
                # Unsupported platform
                messagebox.showinfo("Start with System",
                                  f"Automatic startup is not yet implemented for {system}.\n"
                                  "You can manually add the application to your system's startup.")
                
        except Exception as e:
            print(f"Error toggling startup: {e}")
            messagebox.showerror("Error", f"Failed to modify startup settings: {str(e)}")
    
    def toggle_startup_folder(self):
        """Fallback method using Windows startup folder"""
        try:
            import winshell
            startup_folder = winshell.startup()
            shortcut_path = os.path.join(startup_folder, "Remote Time Setter Pro.lnk")
            
            if os.path.exists(shortcut_path):
                # Remove from startup
                os.remove(shortcut_path)
                messagebox.showinfo("Startup Settings", 
                                  "Remote Time/Date Setter Pro has been removed from Windows startup folder.")
            else:
                # Create shortcut in startup folder
                from win32com.client import Dispatch
                shell = Dispatch('WScript.Shell')
                shortcut = shell.CreateShortCut(shortcut_path)
                
                if getattr(sys, 'frozen', False):
                    shortcut.Targetpath = sys.executable
                else:
                    shortcut.Targetpath = sys.executable
                    shortcut.Arguments = f'"{os.path.abspath(sys.argv[0])}"'
                
                shortcut.WorkingDirectory = os.path.dirname(os.path.abspath(sys.argv[0]))
                shortcut.Description = "Remote Time/Date Setter Pro - Network Time Synchronization Tool"
                shortcut.save()
                
                messagebox.showinfo("Startup Settings", 
                                  "Remote Time/Date Setter Pro has been added to Windows startup folder.")
                
        except Exception as e:
            print(f"Startup folder method failed: {e}")
            messagebox.showinfo("Start with Windows",
                              "Could not modify startup settings automatically.\n\n"
                              "Manual method:\n"
                              "1. Press Win+R and type: shell:startup\n"
                              "2. Copy a shortcut of this application to that folder")
    
    def create_macos_launch_agent(self, plist_path):
        """Create macOS LaunchAgent plist file"""
        import plistlib
        
        if getattr(sys, 'frozen', False):
            program_path = sys.executable
        else:
            program_path = sys.executable
            program_args = [program_path, os.path.abspath(sys.argv[0])]
        
        plist_content = {
            'Label': 'com.remotetimesetter',
            'ProgramArguments': program_args if not getattr(sys, 'frozen', False) else [program_path],
            'RunAtLoad': True,
            'KeepAlive': False,
            'WorkingDirectory': os.path.dirname(os.path.abspath(sys.argv[0]))
        }
        
        with open(plist_path, 'wb') as f:
            plistlib.dump(plist_content, f)
    
    def create_linux_autostart(self, desktop_file_path):
        """Create Linux autostart .desktop file"""
        desktop_content = f"""[Desktop Entry]
Type=Application
Name=Remote Time Setter Pro
Comment=Network Time Synchronization Tool
Exec={sys.executable} {os.path.abspath(sys.argv[0])}
Icon=clock
Terminal=false
X-GNOME-Autostart-enabled=true
Hidden=false
"""
        with open(desktop_file_path, 'w') as f:
            f.write(desktop_content)
    
    def check_startup_status(self):
        """Check if application is set to start with system"""
        try:
            import platform
            system = platform.system()
            
            if system == "Windows":
                try:
                    import winreg
                    key_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"
                    app_name = "RemoteTimeSetterPro"
                    
                    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_QUERY_VALUE)
                    try:
                        winreg.QueryValueEx(key, app_name)
                        winreg.CloseKey(key)
                        return True
                    except FileNotFoundError:
                        winreg.CloseKey(key)
                        return False
                except:
                    # Check startup folder
                    import winshell
                    startup_folder = winshell.startup()
                    shortcut_path = os.path.join(startup_folder, "Remote Time Setter Pro.lnk")
                    return os.path.exists(shortcut_path)
                    
            elif system == "Darwin":
                plist_path = os.path.expanduser(
                    "~/Library/LaunchAgents/com.remotetimesetter.plist"
                )
                return os.path.exists(plist_path)
                
            elif system == "Linux":
                desktop_file = os.path.expanduser(
                    "~/.config/autostart/remote-time-setter-pro.desktop"
                )
                return os.path.exists(desktop_file)
                
        except Exception as e:
            print(f"Error checking startup status: {e}")
            
        return False