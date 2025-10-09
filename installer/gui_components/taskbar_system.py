"""
Taskbar and System Tray Icon Manager
Handles Windows taskbar icon, system tray icon, and tray menu functionality
"""

import sys
import os
import threading
from pathlib import Path
import math

try:
    import pystray
    from PIL import Image, ImageDraw, ImageTk
    PYSTRAY_AVAILABLE = True
except ImportError:
    PYSTRAY_AVAILABLE = False


class IconManager:
    """Manages application icons (creation and file handling)"""
    
    def __init__(self, app_path=None):
        self.app_path = app_path or self._get_app_path()
        self.icon_ico_path = None
        self.icon_png_path = None
    
    @staticmethod
    def _get_app_path():
        """Get application directory path"""
        if getattr(sys, 'frozen', False):
            return Path(sys._MEIPASS)
        return Path(__file__).parent.parent
    
    def find_or_create_icons(self):
        """Find existing icons or create new ones"""
        # Check for existing icons
        ico_path = self.app_path / "icon.ico"
        png_path = self.app_path / "icon.png"
        
        if ico_path.exists():
            self.icon_ico_path = str(ico_path)
            print(f"✓ Found ICO icon: {ico_path}")
        
        if png_path.exists():
            self.icon_png_path = str(png_path)
            print(f"✓ Found PNG icon: {png_path}")
        
        # Create icons if they don't exist
        if not self.icon_ico_path or not self.icon_png_path:
            if self.create_clock_icon():
                self.icon_ico_path = str(ico_path)
                self.icon_png_path = str(png_path)
        
        return bool(self.icon_ico_path or self.icon_png_path)
    
    def create_clock_icon(self):
        """Create clock icon in multiple formats"""
        try:
            from PIL import Image, ImageDraw
            
            def draw_clock(size):
                """Draw a clock face at specified size"""
                img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                
                center = size // 2
                radius = (size // 2) - max(2, size // 16)
                
                # Clock circle with gradient effect
                draw.ellipse(
                    [2, 2, size - 2, size - 2],
                    fill=(9, 88, 206, 255),
                    outline=(21, 101, 192, 255),
                    width=max(2, size // 32)
                )
                
                # Inner circle
                inner_radius = radius - max(4, size // 16)
                inner_offset = center - inner_radius
                draw.ellipse(
                    [inner_offset, inner_offset, 
                     center + inner_radius, center + inner_radius],
                    outline=(255, 255, 255, 128),
                    width=max(1, size // 64)
                )
                
                # Clock hands
                hour_length = radius * 0.5
                hour_angle = math.radians(10 * 30 - 90)
                hour_x = center + hour_length * math.cos(hour_angle)
                hour_y = center + hour_length * math.sin(hour_angle)
                draw.line(
                    [center, center, hour_x, hour_y],
                    fill=(255, 255, 255, 255),
                    width=max(3, size // 21)
                )
                
                minute_length = radius * 0.7
                minute_angle = math.radians(10 * 6 - 90)
                minute_x = center + minute_length * math.cos(minute_angle)
                minute_y = center + minute_length * math.sin(minute_angle)
                draw.line(
                    [center, center, minute_x, minute_y],
                    fill=(255, 255, 255, 255),
                    width=max(2, size // 32)
                )
                
                # Center dot
                dot_size = max(3, size // 16)
                draw.ellipse(
                    [center - dot_size, center - dot_size,
                     center + dot_size, center + dot_size],
                    fill=(255, 255, 255, 255)
                )
                
                return img
            
            # Create PNG
            png_path = self.app_path / "icon.png"
            base_icon = draw_clock(256)
            base_icon.save(str(png_path), 'PNG')
            print(f"✓ Created PNG: {png_path}")
            
            # Create ICO with multiple sizes
            ico_path = self.app_path / "icon.ico"
            icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
            icons = [draw_clock(size[0]) for size in icon_sizes]
            icons[0].save(
                str(ico_path),
                format='ICO',
                sizes=icon_sizes,
                append_images=icons[1:]
            )
            print(f"✓ Created ICO: {ico_path}")
            
            return True
            
        except Exception as e:
            print(f"✗ Error creating icons: {e}")
            return False
    
    def get_tray_image(self):
        """Create image for system tray (smaller, optimized version)"""
        try:
            from PIL import Image, ImageDraw
            
            size = 64
            image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)
            
            center = size // 2
            radius = (size // 2) - 4
            
            # Draw clock circle
            draw.ellipse(
                [4, 4, size - 4, size - 4],
                fill=(9, 88, 206, 255),
                outline=(21, 101, 192, 255),
                width=2
            )
            
            # Clock hands (simple for small icon)
            hour_length = radius * 0.5
            hour_angle = math.radians(10 * 30 - 90)
            hour_x = center + hour_length * math.cos(hour_angle)
            hour_y = center + hour_length * math.sin(hour_angle)
            draw.line([center, center, hour_x, hour_y], fill=(255, 255, 255, 255), width=3)
            
            minute_length = radius * 0.7
            minute_angle = math.radians(10 * 6 - 90)
            minute_x = center + minute_length * math.cos(minute_angle)
            minute_y = center + minute_length * math.sin(minute_angle)
            draw.line([center, center, minute_x, minute_y], fill=(255, 255, 255, 255), width=2)
            
            # Center dot
            draw.ellipse(
                [center - 3, center - 3, center + 3, center + 3],
                fill=(255, 255, 255, 255)
            )
            
            return image
            
        except Exception as e:
            print(f"✗ Error creating tray image: {e}")
            return None


class TaskbarIconManager:
    """Manages Windows taskbar icon"""
    
    def __init__(self, root, icon_manager):
        self.root = root
        self.icon_manager = icon_manager
        self.app_id = "RemoteTimeSetter.TimeSetterPro.1.0"
    
    def setup_taskbar_icon(self):
        """Setup Windows taskbar icon"""
        success = False
        
        # Set AppUserModelID for Windows taskbar grouping
        if sys.platform == 'win32':
            self.set_app_user_model_id()
        
        # Set window icon
        success = self.set_window_icon()
        
        # Force taskbar icon update on Windows
        if sys.platform == 'win32':
            self.root.after(100, self.force_taskbar_icon_update)
            self.root.after(500, self.force_taskbar_icon_update)
        
        return success
    
    def set_app_user_model_id(self):
        """Set Windows AppUserModelID for proper taskbar grouping"""
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(self.app_id)
            print(f"✓ AppUserModelID set: {self.app_id}")
            return True
        except Exception as e:
            print(f"✗ Could not set AppUserModelID: {e}")
            return False
    
    def set_window_icon(self):
        """Set window title bar icon with enhanced visibility"""
        try:
            success = False
            
            # Try ICO first (Windows) - for title bar and taskbar
            if self.icon_manager.icon_ico_path and sys.platform == 'win32':
                self.root.iconbitmap(default=self.icon_manager.icon_ico_path)
                print("✓ Window icon set (ICO)")
                success = True
            
            # Also set PNG for cross-platform and additional visibility
            if self.icon_manager.icon_png_path:
                try:
                    from tkinter import PhotoImage
                    icon = PhotoImage(file=self.icon_manager.icon_png_path)
                    self.root.iconphoto(True, icon)
                    print("✓ Window icon set (PNG)")
                    success = True
                except Exception as e:
                    print(f"⚠ PNG icon warning: {e}")
            
            # Additional Windows-specific icon setting for maximum visibility
            if sys.platform == 'win32' and self.icon_manager.icon_ico_path:
                self._set_window_icon_extended()
            
            if not success:
                print("⚠ No icon available for window")
            
            return success
            
        except Exception as e:
            print(f"✗ Error setting window icon: {e}")
            return False
    
    def _set_window_icon_extended(self):
        """Extended icon setting for Windows (maximizes visibility)"""
        try:
            import ctypes
            from ctypes import wintypes
            
            # Wait for window to be created
            self.root.update_idletasks()
            
            # Get window handle
            hwnd = self.root.winfo_id()
            if not hwnd:
                return
            
            icon_path = self.icon_manager.icon_ico_path
            if not os.path.exists(icon_path):
                return
            
            # Constants
            GCL_HICON = -14
            GCL_HICONSM = -34
            WM_SETICON = 0x0080
            ICON_SMALL = 0
            ICON_BIG = 1
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x00000010
            LR_DEFAULTSIZE = 0x00000040
            
            # Load icon with default sizes
            hicon_small = ctypes.windll.user32.LoadImageW(
                0, icon_path, IMAGE_ICON, 
                16, 16, LR_LOADFROMFILE
            )
            
            hicon_big = ctypes.windll.user32.LoadImageW(
                0, icon_path, IMAGE_ICON,
                32, 32, LR_LOADFROMFILE
            )
            
            # Set class icons (for Task Manager and other system views)
            if hicon_small:
                try:
                    ctypes.windll.user32.SetClassLongPtrW(
                        hwnd, GCL_HICONSM, hicon_small
                    )
                except:
                    pass
            
            if hicon_big:
                try:
                    ctypes.windll.user32.SetClassLongPtrW(
                        hwnd, GCL_HICON, hicon_big
                    )
                except:
                    pass
            
            # Set window icons (for title bar and taskbar)
            if hicon_small:
                ctypes.windll.user32.SendMessageW(
                    hwnd, WM_SETICON, ICON_SMALL, hicon_small
                )
            
            if hicon_big:
                ctypes.windll.user32.SendMessageW(
                    hwnd, WM_SETICON, ICON_BIG, hicon_big
                )
            
            print("✓ Extended icon setting applied")
            
        except Exception as e:
            print(f"⚠ Extended icon setting failed: {e}")
    
    def force_taskbar_icon_update(self):
        """Force Windows to update taskbar icon"""
        if sys.platform != 'win32':
            return
        
        try:
            import ctypes
            
            hwnd = self.root.winfo_id()
            icon_path = self.icon_manager.icon_ico_path
            
            if not icon_path or not os.path.exists(icon_path):
                return
            
            # Constants
            WM_SETICON = 0x0080
            ICON_SMALL = 0
            ICON_BIG = 1
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x00000010
            
            # Load small icon (16x16)
            hicon_small = ctypes.windll.user32.LoadImageW(
                0, icon_path, IMAGE_ICON, 16, 16, LR_LOADFROMFILE
            )
            
            # Load large icon (32x32)
            hicon_large = ctypes.windll.user32.LoadImageW(
                0, icon_path, IMAGE_ICON, 32, 32, LR_LOADFROMFILE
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
            
            self.root.update_idletasks()
            print("✓ Taskbar icon forced update")
            
        except Exception as e:
            print(f"✗ Error forcing taskbar icon: {e}")


class SystemTrayManager:
    """Manages system tray icon and menu"""
    
    def __init__(self, root, icon_manager, parent_gui=None):
        self.root = root
        self.icon_manager = icon_manager
        self.parent_gui = parent_gui
        self.tray_icon = None
        self.tray_thread = None
    
    def setup_system_tray(self):
        """Setup system tray icon with menu"""
        if not PYSTRAY_AVAILABLE:
            print("⚠ System tray not available - pystray not installed")
            return False
        
        try:
            # Create tray icon image
            tray_image = self.icon_manager.get_tray_image()
            if not tray_image:
                return False
            
            # Create tray menu
            menu = self._create_tray_menu()
            
            # Create system tray icon
            self.tray_icon = pystray.Icon(
                "RemoteTimeSetterPro",
                tray_image,
                "Remote Time/Date Setter Pro",
                menu
            )
            
            # Start tray icon in separate thread
            self.tray_thread = threading.Thread(
                target=self._run_tray_icon,
                daemon=True
            )
            self.tray_thread.start()
            
            print("✓ System tray icon created")
            return True
            
        except Exception as e:
            print(f"✗ Error creating system tray: {e}")
            return False
    
    def _create_tray_menu(self):
        """Create system tray menu"""
        return pystray.Menu(
            pystray.MenuItem("Show Window", self.show_window, default=True),
            pystray.MenuItem("Hide Window", self.hide_window),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Set Time", self.tray_set_time),
            pystray.MenuItem("NTP Sync", self.tray_ntp_sync),
            pystray.MenuItem("Toggle Server", self.tray_toggle_server),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("About", self.tray_about),
            pystray.MenuItem("Exit", self.quit_application)
        )
    
    def _run_tray_icon(self):
        """Run the tray icon (blocking call in separate thread)"""
        if self.tray_icon:
            try:
                self.tray_icon.run()
            except Exception as e:
                print(f"✗ Tray icon error: {e}")
    
    # Window control methods
    def show_window(self, icon=None, item=None):
        """Show the main window"""
        self.root.after(0, self._show_window_impl)
    
    def _show_window_impl(self):
        """Internal method to show window in main thread"""
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def hide_window(self, icon=None, item=None):
        """Hide the main window"""
        self.root.after(0, self.root.withdraw)
    
    # Tray menu action methods
    def tray_set_time(self, icon=None, item=None):
        """Open Set Time tab from tray"""
        if self.parent_gui and hasattr(self.parent_gui, 'notebook'):
            self.show_window()
            self.root.after(100, lambda: self.parent_gui.notebook.select(0))
    
    def tray_ntp_sync(self, icon=None, item=None):
        """Open NTP Sync tab from tray"""
        if self.parent_gui and hasattr(self.parent_gui, 'notebook'):
            self.show_window()
            self.root.after(100, lambda: self.parent_gui.notebook.select(1))
    
    def tray_toggle_server(self, icon=None, item=None):
        """Toggle server from tray"""
        if self.parent_gui and hasattr(self.parent_gui, 'toggle_server'):
            self.root.after(0, self.parent_gui.toggle_server)
    
    def tray_about(self, icon=None, item=None):
        """Show about dialog from tray"""
        if self.parent_gui and hasattr(self.parent_gui, 'notebook'):
            self.show_window()
            # Select last tab (About)
            last_tab = self.parent_gui.notebook.index("end") - 1
            self.root.after(100, lambda: self.parent_gui.notebook.select(last_tab))
    
    def quit_application(self, icon=None, item=None):
        """Quit the application"""
        try:
            if self.tray_icon:
                self.tray_icon.stop()
            self.root.quit()
            self.root.destroy()
        except:
            import sys
            sys.exit(0)
    
    def show_notification(self, title, message):
        """Show system tray notification"""
        if self.tray_icon and PYSTRAY_AVAILABLE:
            try:
                self.tray_icon.notify(title, message)
            except Exception as e:
                print(f"✗ Notification error: {e}")


class TaskbarAndTrayIconManager:
    """Complete icon management for Windows taskbar and system tray"""
    
    def __init__(self, root, app_id="RemoteTimeSetter.TimeSetterPro.1.0"):
        self.root = root
        self.parent_gui = None
        
        # Initialize managers
        self.icon_mgr = IconManager()
        self.taskbar_mgr = TaskbarIconManager(root, self.icon_mgr)
        self.tray_mgr = None  # Created later with parent_gui reference
    
    def setup_complete_icons(self):
        """Setup both taskbar and system tray icons"""
        try:
            print("Setting up application icons...")
            
            # Step 1: Find or create icon files
            if not self.icon_mgr.find_or_create_icons():
                print("⚠ Warning: Could not find or create icons")
                return False
            
            # Step 2: Setup taskbar icon
            self.taskbar_mgr.setup_taskbar_icon()
            
            # Step 3: Setup system tray (delayed to allow parent_gui to be set)
            self.root.after(1000, self._setup_system_tray_delayed)
            
            print("✓ Icon setup completed")
            return True
            
        except Exception as e:
            print(f"✗ Error in icon setup: {e}")
            return False
    
    def _setup_system_tray_delayed(self):
        """Setup system tray with parent_gui reference"""
        if PYSTRAY_AVAILABLE:
            self.tray_mgr = SystemTrayManager(
                self.root,
                self.icon_mgr,
                self.parent_gui
            )
            return self.tray_mgr.setup_system_tray()
        return False
    
    def apply_final_icon_fixes(self):
        """Apply final icon fixes after window is fully loaded"""
        try:
            self.root.update()
            self.root.update_idletasks()
            self.taskbar_mgr.force_taskbar_icon_update()
            print("✓ Final icon fixes applied")
        except Exception as e:
            print(f"✗ Error applying final icon fixes: {e}")
    
    # Convenience methods for backward compatibility
    @property
    def tray_icon(self):
        """Get tray icon object"""
        return self.tray_mgr.tray_icon if self.tray_mgr else None
    
    def show_notification(self, title, message):
        """Show system tray notification"""
        if self.tray_mgr:
            self.tray_mgr.show_notification(title, message)
    
    def show_window(self):
        """Show the main window"""
        if self.tray_mgr:
            self.tray_mgr.show_window()
    
    def hide_window(self):
        """Hide the main window"""
        if self.tray_mgr:
            self.tray_mgr.hide_window()
    
    def force_taskbar_icon(self):
        """Force taskbar icon update (backward compatibility)"""
        if self.taskbar_mgr:
            self.taskbar_mgr.force_taskbar_icon_update()