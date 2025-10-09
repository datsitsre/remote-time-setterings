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
from pathlib import Path

# Add installer package to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                        

from instaler.gui_test.base import InstallerGUIBase
from instaler.gui_test.tabs import TabsMixin
from instaler.core.installation import InstallationManager
from instaler.utils.dependencies import DependencyManager
from instaler.utils.shortcuts import ShortcutManager


class TaskbarIconHandler:
    """Handles Windows taskbar icon for the installer"""
    
    def __init__(self, root, app_id="RemoteTimeSetter.Installer.1.0"):
        self.root = root
        self.app_id = app_id
        self.icon_path = None
        
    def setup_icon(self):
        """Setup icon for window and taskbar"""
        try:
            # Step 1: Set AppUserModelID (critical for Windows 7+)
            if sys.platform == 'win32':
                self.set_app_user_model_id()
            
            # Step 2: Find or create icon
            self.icon_path = self.find_or_create_icon()
            
            if not self.icon_path:
                print("⚠️ Could not find or create icon")
                return False
            
            # Step 3: Set window icon
            self.set_window_icon()
            
            # Step 4: Force taskbar icon update (Windows only)
            if sys.platform == 'win32':
                self.root.after(100, self.force_taskbar_icon)
                self.root.after(500, self.force_taskbar_icon)  # Retry
            
            return True
            
        except Exception as e:
            print(f"Error in icon setup: {e}")
            return False
    
    def set_app_user_model_id(self):
        """Set Windows AppUserModelID for proper taskbar grouping"""
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(self.app_id)
            print(f"✓ AppUserModelID set: {self.app_id}")
            return True
        except Exception as e:
            print(f"Could not set AppUserModelID: {e}")
            return False
    
    def find_or_create_icon(self):
        """Find existing icon or create new one"""
        # Get script directory
        if getattr(sys, 'frozen', False):
            app_path = Path(sys._MEIPASS)
        else:
            app_path = Path(__file__).parent
        
        # Check for existing ICO icon
        ico_path = app_path / "icon.ico"
        if ico_path.exists():
            print(f"✓ Found icon: {ico_path}")
            return str(ico_path)
        
        # Check for PNG icon
        png_path = app_path / "icon.png"
        if png_path.exists():
            print(f"✓ Found PNG icon: {png_path}")
            # Try to convert PNG to ICO
            if self.convert_png_to_ico(png_path, ico_path):
                return str(ico_path)
            return str(png_path)
        
        # Create new icon
        print("Creating installer icon...")
        if self.create_installer_icon(app_path):
            ico_path = app_path / "icon.ico"
            if ico_path.exists():
                return str(ico_path)
        
        return None
    
    def convert_png_to_ico(self, png_path, ico_path):
        """Convert PNG to ICO format"""
        try:
            from PIL import Image
            img = Image.open(png_path)
            img.save(str(ico_path), format='ICO', sizes=[(32, 32), (16, 16)])
            print(f"✓ Converted PNG to ICO: {ico_path}")
            return True
        except ImportError:
            print("PIL not available for PNG->ICO conversion")
            return False
        except Exception as e:
            print(f"Error converting PNG to ICO: {e}")
            return False
    
    def create_installer_icon(self, output_dir):
        """Create installer icon (gear/settings style)"""
        try:
            from PIL import Image, ImageDraw
            import math
            
            def create_gear_icon(size):
                """Create a gear/settings icon"""
                img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                
                center = size // 2
                outer_radius = size // 2 - 4
                inner_radius = outer_radius // 2
                
                # Draw gear teeth (8 teeth)
                num_teeth = 8
                tooth_width = 15  # degrees
                
                for i in range(num_teeth):
                    angle = i * (360 / num_teeth)
                    
                    # Outer tooth
                    start_angle = angle - tooth_width
                    end_angle = angle + tooth_width
                    
                    # Draw tooth as a small arc
                    bbox = [center - outer_radius, center - outer_radius,
                            center + outer_radius, center + outer_radius]
                    draw.pieslice(bbox, start_angle, end_angle, fill='#2563eb')
                
                # Draw main gear circle
                draw.ellipse(
                    [center - inner_radius, center - inner_radius,
                     center + inner_radius, center + inner_radius],
                    fill='#2563eb',
                    outline='#1d4ed8',
                    width=max(2, size // 32)
                )
                
                # Draw center hole
                hole_radius = inner_radius // 3
                draw.ellipse(
                    [center - hole_radius, center - hole_radius,
                     center + hole_radius, center + hole_radius],
                    fill='#f0f4f8',
                    outline='#1d4ed8',
                    width=max(1, size // 64)
                )
                
                return img
            
            # Create multiple sizes for ICO
            sizes = [16, 32, 48, 64, 128, 256]
            icons = [create_gear_icon(s) for s in sizes]
            
            # Save as ICO
            ico_path = output_dir / "icon.ico"
            icons[0].save(
                str(ico_path),
                format='ICO',
                sizes=[(s, s) for s in sizes],
                append_images=icons[1:]
            )
            
            # Save largest as PNG
            png_path = output_dir / "icon.png"
            icons[-1].save(str(png_path), 'PNG')
            
            print(f"✓ Created installer icon: {ico_path}")
            return True
            
        except ImportError:
            print("⚠️ PIL not available. Install with: pip install Pillow")
            return False
        except Exception as e:
            print(f"Error creating installer icon: {e}")
            return False
    
    def set_window_icon(self):
        """Set icon in window title bar"""
        try:
            if not self.icon_path or not os.path.exists(self.icon_path):
                return False
            
            # Use iconbitmap for .ico files (Windows)
            if self.icon_path.endswith('.ico'):
                self.root.iconbitmap(self.icon_path)
                print(f"✓ Window icon set: {self.icon_path}")
                return True
            
            # Use iconphoto for PNG files
            elif self.icon_path.endswith('.png'):
                icon_image = tk.PhotoImage(file=self.icon_path)
                self.root.iconphoto(True, icon_image)
                self.root._icon_image = icon_image  # Keep reference
                print(f"✓ Window icon set (PNG): {self.icon_path}")
                return True
            
        except Exception as e:
            print(f"Error setting window icon: {e}")
            return False
    
    def force_taskbar_icon(self):
        """Force Windows taskbar to show the correct icon"""
        try:
            if sys.platform != 'win32':
                return
            
            import ctypes
            from ctypes import wintypes
            
            # Get window handle
            hwnd = self.root.winfo_id()
            
            if not self.icon_path or not os.path.exists(self.icon_path):
                return
            
            # Constants
            LR_LOADFROMFILE = 0x00000010
            IMAGE_ICON = 1
            WM_SETICON = 0x0080
            ICON_SMALL = 0
            ICON_BIG = 1
            
            # Load small icon (16x16)
            hicon_small = ctypes.windll.user32.LoadImageW(
                0, self.icon_path, IMAGE_ICON,
                16, 16, LR_LOADFROMFILE
            )
            
            # Load large icon (32x32)
            hicon_large = ctypes.windll.user32.LoadImageW(
                0, self.icon_path, IMAGE_ICON,
                32, 32, LR_LOADFROMFILE
            )
            
            # Set icons
            if hicon_small:
                ctypes.windll.user32.SendMessageW(
                    hwnd, WM_SETICON, ICON_SMALL, hicon_small
                )
            
            if hicon_large:
                ctypes.windll.user32.SendMessageW(
                    hwnd, WM_SETICON, ICON_BIG, hicon_large
                )
            
            # Force window update
            self.root.update_idletasks()
            print("✓ Taskbar icon forced")
            
        except Exception as e:
            print(f"Error forcing taskbar icon: {e}")



class InstallerGUI(InstallerGUIBase, TabsMixin, DependencyManager, InstallationManager, ShortcutManager):
    """Main installer GUI class combining all components"""
    
    def __init__(self, root):
        # Initialize base class
        self.icon_handler = TaskbarIconHandler(root)
        self.icon_handler.setup_icon()

        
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
        # Additional icon update after windows is fully loaded
        self.root.after(200, self.apply_icon_fixes)
    
    def apply_icon_fixes(self):
         """Apply additional icon fixes after window is visible"""
         try:
            self.root.update()
            self.root.update_idletasks()
            
            # Force taskbar icon one more time
            if hasattr(self, 'icon_handler'):
                self.icon_handler.force_taskbar_icon()
            
            print("✓ Icon fixes applied")
         except Exception as e:
            print(f"Error applying icon fixes: {e}")
    
    
    def start_installation(self):
        """Start the installation process"""
        self.installation_manager.start_installation()
    
    def check_dependencies(self):
        """Check system dependencies"""
        self.dependency_manager.check_dependencies()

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