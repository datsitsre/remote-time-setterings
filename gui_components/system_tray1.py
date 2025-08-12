# gui_components/system_tray.py - System tray icon functionality

import sys
import os
from tkinter import Menu

try:
    from pystray import Icon, Menu as TrayMenu, MenuItem
    import PIL.Image
    PYSTRAY_AVAILABLE = True
except ImportError:
    PYSTRAY_AVAILABLE = False
    print("pystray not available. Install with: pip install pystray")

class SystemTrayMixin:
    """Mixin for system tray icon functionality"""
    
    def setup_system_tray(self):
        """Setup system tray icon if pystray is available"""
        if not PYSTRAY_AVAILABLE:
            print("pystray not available. System tray functionality disabled.")
            return False

            
        # Create system tray icon
        self.tray_icon = None
        self.tray_thread = None
        
        try:
            # Load or create tray icon image
            icon_image = self.get_tray_icon_image()
            if not icon_image:
                return False
            
            # Create menu items
            menu_items = (
                MenuItem('Show Window', self.show_window),
                MenuItem('Hide Window', self.hide_window),
                TrayMenu.SEPARATOR,
                MenuItem('Set Time', self.tray_set_time),
                MenuItem('NTP Sync', self.tray_ntp_sync),
                MenuItem('Network Scanner', self.tray_network_scan),
                TrayMenu.SEPARATOR,
                MenuItem('Exit', self.quit_app)
            )
            
            # Create system tray icon
            self.tray_icon = Icon(
                "RemoteTimeSetter",
                icon_image,
                "Remote Time/Date Setter Pro",
                menu=TrayMenu(*menu_items)
            )
            
            # Start tray icon in separate thread
            import threading
            self.tray_thread = threading.Thread(target=self.run_tray_icon, daemon=True)
            self.tray_thread.start()
            
            # Override window close behavior
            self.root.protocol('WM_DELETE_WINDOW', self.hide_window)
            
            return True
            
        except Exception as e:
            print(f"Error setting up system tray: {e}")
            return False
    
    def get_tray_icon_image(self):
        """Get icon image for system tray"""
        try:
            # Try to load existing icon
            if os.path.exists("icon.png"):
                return PIL.Image.open("icon.png")
            elif os.path.exists("icon_32.png"):
                return PIL.Image.open("icon_32.png")
            
            # Create default icon if no file exists
            if PIL_AVAILABLE:
                img = Image.new('RGBA', (32, 32), (255, 255, 255, 0))
                draw = ImageDraw.Draw(img)
                
                # Draw simple clock icon
                draw.ellipse([2, 2, 30, 30], fill=(37, 99, 235, 255))
                draw.ellipse([4, 4, 28, 28], fill=(255, 255, 255, 255))
                draw.ellipse([6, 6, 26, 26], fill=(37, 99, 235, 255))
                
                # Clock hands
                draw.line([16, 16, 16, 10], fill=(255, 255, 255, 255), width=2)
                draw.line([16, 16, 22, 16], fill=(255, 255, 255, 255), width=2)
                
                # Center dot
                draw.ellipse([14, 14, 18, 18], fill=(255, 255, 255, 255))
                
                return img
                
        except Exception as e:
            print(f"Error creating tray icon image: {e}")
            return None
    
    def run_tray_icon(self):
        """Run the system tray icon"""
        try:
            self.tray_icon.run()
        except Exception as e:
            print(f"Error running tray icon: {e}")
    
    def show_window(self, icon=None, item=None):
        """Show the main window"""
        self.root.after(0, self._show_window)
    
    def _show_window(self):
        """Internal method to show window in main thread"""
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def hide_window(self, icon=None, item=None):
        """Hide the main window to system tray"""
        self.root.withdraw()
    
    def tray_set_time(self, icon=None, item=None):
        """Show window and switch to Set Time tab"""
        self.show_window()
        self.root.after(100, lambda: self.notebook.select(0))
    
    def tray_ntp_sync(self, icon=None, item=None):
        """Show window and switch to NTP Sync tab"""
        self.show_window()
        self.root.after(100, lambda: self.notebook.select(1))
    
    def tray_network_scan(self, icon=None, item=None):
        """Show window and switch to Network Scanner tab"""
        self.show_window()
        self.root.after(100, lambda: self.notebook.select(2))
    
    def quit_app(self, icon=None, item=None):
        """Quit the application"""
        if hasattr(self, 'tray_icon'):
            self.tray_icon.stop()
        self.root.quit()
    
    def create_taskbar_context_menu(self):
        """Create right-click context menu for taskbar icon"""
        self.taskbar_menu = Menu(self.root, tearoff=0)
        
        self.taskbar_menu.add_command(label="Show Window", command=self.show_window)
        self.taskbar_menu.add_command(label="Hide to Tray", command=self.hide_window)
        self.taskbar_menu.add_separator()
        self.taskbar_menu.add_command(label="Set Time", command=self.tray_set_time)
        self.taskbar_menu.add_command(label="NTP Sync", command=self.tray_ntp_sync)
        self.taskbar_menu.add_command(label="Network Scanner", command=self.tray_network_scan)
        self.taskbar_menu.add_separator()
        self.taskbar_menu.add_command(label="Exit", command=self.quit_app)
        
        # Bind right-click to show menu
        self.root.bind("<Button-3>", self.show_taskbar_menu)
    
    def show_taskbar_menu(self, event):
        """Show the taskbar context menu"""
        try:
            self.taskbar_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.taskbar_menu.grab_release()