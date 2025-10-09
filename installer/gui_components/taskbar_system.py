import sys
import os
import threading
from tkinter import PhotoImage
from pathlib import Path



try:
    import pystray
    from PIL import Image, ImageDraw, ImageTk
    PIL_AVAILABLE = True
    PYSTRAY_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    PYSTRAY_AVAILABLE = False


class TaskbarAndTrayIconManager:
    """Complete icon management for Windows taskbar and system tray"""
    
    def __init__(self, root, app_id="RemoteTimeSetter.TimeSetterPro.1.0"):
        self.root = root
        self.app_id = app_id
        self.icon_path = None
        self.tray_icon = None
        self.tray_thread = None
        
    def setup_complete_icons(self):
        """Setup both taskbar and system tray icons"""
        try:
            # Step 1: Set AppUserModelID (Windows taskbar grouping)
            if sys.platform == 'win32':
                self.set_app_user_model_id()
            
            # Step 2: Find or create icon files
            self.icon_path = self.find_or_create_icon()
            
            if not self.icon_path:
                print("⚠️ Could not find or create icon")
                return False
            
            # Step 3: Set window icon (title bar)
            self.set_window_icon()
            
            # Step 4: Force taskbar icon (Windows only)
            if sys.platform == 'win32':
                self.root.after(100, self.force_taskbar_icon)
                self.root.after(500, self.force_taskbar_icon)
            
            # Step 5: Setup system tray icon (if available)
            if PYSTRAY_AVAILABLE:
                self.root.after(1000, self.setup_system_tray)
            
            print("✓ Complete icon setup finished")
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
            # Try to convert PNG to ICO for Windows
            if sys.platform == 'win32' and PIL_AVAILABLE:
                if self.convert_png_to_ico(png_path, ico_path):
                    return str(ico_path)
            return str(png_path)
        
        # Create new icon
        print("Creating application icon...")
        if self.create_time_setter_icon(app_path):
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
        except Exception as e:
            print(f"Error converting PNG to ICO: {e}")
            return False
    
    def create_time_setter_icon(self, output_dir):
        """Create time setter application icon (clock style)"""
        try:
            from PIL import Image, ImageDraw
            import math
            
            def create_clock_icon(size):
                """Create a professional clock icon"""
                img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                
                padding = max(2, size // 16)
                center = size // 2
                radius = (size // 2) - padding
                
                # Draw clock face (gradient effect with outline)
                draw.ellipse(
                    [padding, padding, size - padding, size - padding],
                    fill='#0958CE',
                    outline='#1565C0',
                    width=max(2, size // 32)
                )
                
                # Draw clock markers (12, 3, 6, 9)
                marker_length = radius // 6
                for hour in [0, 3, 6, 9]:
                    angle = math.radians(hour * 30 - 90)
                    start_x = center + (radius - marker_length) * math.cos(angle)
                    start_y = center + (radius - marker_length) * math.sin(angle)
                    end_x = center + radius * math.cos(angle)
                    end_y = center + radius * math.sin(angle)
                    draw.line(
                        [start_x, start_y, end_x, end_y],
                        fill='white',
                        width=max(2, size // 32)
                    )
                
                # Draw hour hand (pointing to 10)
                hour_length = radius * 0.5
                hour_angle = math.radians(10 * 30 - 90)
                hour_x = center + hour_length * math.cos(hour_angle)
                hour_y = center + hour_length * math.sin(hour_angle)
                draw.line(
                    [center, center, hour_x, hour_y],
                    fill='white',
                    width=max(3, size // 16)
                )
                
                # Draw minute hand (pointing to 10)
                minute_length = radius * 0.7
                minute_angle = math.radians(10 * 6 - 90)
                minute_x = center + minute_length * math.cos(minute_angle)
                minute_y = center + minute_length * math.sin(minute_angle)
                draw.line(
                    [center, center, minute_x, minute_y],
                    fill='white',
                    width=max(2, size // 24)
                )
                
                # Draw center dot
                dot_size = max(3, size // 16)
                draw.ellipse(
                    [center - dot_size, center - dot_size,
                     center + dot_size, center + dot_size],
                    fill='white',
                    outline='#1565C0',
                    width=1
                )
                
                return img
            
            # Create multiple sizes for ICO
            sizes = [16, 32, 48, 64, 128, 256]
            icons = [create_clock_icon(s) for s in sizes]
            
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
            
            print(f"✓ Created application icon: {ico_path}")
            return True
            
        except ImportError:
            print("⚠️ PIL not available. Install with: pip install Pillow")
            return False
        except Exception as e:
            print(f"Error creating application icon: {e}")
            return False
    
    def set_window_icon(self):
        """Set icon in window title bar"""
        try:
            if not self.icon_path or not os.path.exists(self.icon_path):
                return False
            
            # Use iconbitmap for .ico files
            if self.icon_path.endswith('.ico'):
                self.root.iconbitmap(self.icon_path)
                print(f"✓ Window icon set: {self.icon_path}")
                return True
            
            # Use iconphoto for PNG files
            elif self.icon_path.endswith('.png'):
                icon_image = PhotoImage(file=self.icon_path)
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
    
    def setup_system_tray(self):
        """Setup system tray icon with menu"""
        if not PYSTRAY_AVAILABLE:
            print("System tray not available - pystray not installed")
            return False
        
        try:
            # Create tray icon image
            tray_image = self.create_tray_icon_image()
            
            # Create tray menu
            menu = pystray.Menu(
                pystray.MenuItem("Show Window", self.show_window, default=True),
                pystray.MenuItem("Hide Window", self.hide_window),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Set Time", self.tray_set_time),
                pystray.MenuItem("NTP Sync", self.tray_ntp_sync),
                pystray.MenuItem("Start Server", self.tray_toggle_server),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Exit", self.quit_application)
            )
            
            # Create system tray icon
            self.tray_icon = pystray.Icon(
                "RemoteTimeSetterPro",
                tray_image,
                "Remote Time/Date Setter Pro",
                menu
            )
            
            # Start tray icon in separate thread
            self.tray_thread = threading.Thread(target=self.run_tray_icon, daemon=True)
            self.tray_thread.start()
            
            print("✓ System tray icon created")
            return True
            
        except Exception as e:
            print(f"Error creating system tray: {e}")
            return False
    
    def create_tray_icon_image(self):
        """Create icon image for system tray"""
        from PIL import Image, ImageDraw
        import math
        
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
        
        # Draw clock hands (simpler for small icon)
        # Hour hand
        hour_length = radius * 0.5
        hour_angle = math.radians(10 * 30 - 90)
        hour_x = center + hour_length * math.cos(hour_angle)
        hour_y = center + hour_length * math.sin(hour_angle)
        draw.line([center, center, hour_x, hour_y], fill=(255, 255, 255, 255), width=3)
        
        # Minute hand
        minute_length = radius * 0.7
        minute_angle = math.radians(10 * 6 - 90)
        minute_x = center + minute_length * math.cos(minute_angle)
        minute_y = center + minute_length * math.sin(minute_angle)
        draw.line([center, center, minute_x, minute_y], fill=(255, 255, 255, 255), width=2)
        
        # Center dot
        draw.ellipse([center - 3, center - 3, center + 3, center + 3], fill=(255, 255, 255, 255))
        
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
    
    def tray_set_time(self, icon=None, item=None):
        """Open Set Time tab from tray"""
        self.show_window()
        # Note: This would need access to the parent TimeSetterGUI instance
    
    def tray_ntp_sync(self, icon=None, item=None):
        """Open NTP Sync tab from tray"""
        self.show_window()
    
    def tray_toggle_server(self, icon=None, item=None):
        """Toggle server from tray"""
        # This would need access to the parent TimeSetterGUI instance
        pass
    
    def quit_application(self, icon=None, item=None):
        """Quit the application"""
        try:
            if self.tray_icon:
                self.tray_icon.stop()
            self.root.quit()
        except:
            sys.exit(0)