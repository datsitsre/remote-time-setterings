# gui_components/system_tray.py - Enhanced System Tray Implementation

import tkinter as tk
from tkinter import messagebox
import threading
import sys
import os

try:
    import pystray
    from PIL import Image, ImageDraw
    PYSTRAY_AVAILABLE = True
except ImportError:
    PYSTRAY_AVAILABLE = False

class SystemTrayMixin:
    """Mixin class for system tray functionality"""
    
    def setup_system_tray(self):
        """Setup system tray functionality"""
        if not PYSTRAY_AVAILABLE:
            print("pystray not available. System tray functionality disabled.")
            return
        
        # Create system tray icon
        self.tray_icon = None
        self.tray_thread = None
        
        # Add minimize to tray option to window
        self.add_tray_menu_option()
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)
        
        # Create tray icon
        self.create_tray_icon()
    
    def add_tray_menu_option(self):
        """Add minimize to tray option to the main menu"""
        try:
            # Create menu bar if it doesn't exist
            if not hasattr(self, 'menubar'):
                self.menubar = tk.Menu(self.root)
                self.root.config(menu=self.menubar)
            
            # Add View menu
            view_menu = tk.Menu(self.menubar, tearoff=0)
            self.menubar.add_cascade(label="View", menu=view_menu)
            view_menu.add_command(label="Minimize to Tray", command=self.minimize_to_tray)
            view_menu.add_separator()
            view_menu.add_command(label="Exit", command=self.quit_application)
            
            # Add Options menu
            options_menu = tk.Menu(self.menubar, tearoff=0)
            self.menubar.add_cascade(label="Options", menu=options_menu)
            options_menu.add_command(label="Start with Windows", command=self.toggle_startup)
            options_menu.add_command(label="Minimize to Tray on Close", command=self.toggle_minimize_on_close)
            
        except Exception as e:
            print(f"Error adding tray menu option: {e}")
    
    def create_tray_icon(self):
        """Create the system tray icon"""
        if not PYSTRAY_AVAILABLE:
            return
        
        try:
            # Create icon image
            icon_image = self.create_tray_icon_image()
            
            # Create menu items
            menu_items = [
                pystray.MenuItem("Show", self.show_window, default=True),
                pystray.MenuItem("Hide", self.hide_window),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Quick Actions", pystray.Menu(
                    pystray.MenuItem("Sync Local Time", self.quick_sync_local),
                    pystray.MenuItem("Start Server", self.quick_start_server),
                    pystray.MenuItem("Scan Network", self.quick_scan_network)
                )),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Exit", self.quit_application)
            ]
            
            # Create tray icon
            self.tray_icon = pystray.Icon(
                "Remote Time Setter Pro",
                icon_image,
                menu=pystray.Menu(*menu_items)
            )
            
        except Exception as e:
            print(f"Error creating tray icon: {e}")
    
    def create_tray_icon_image(self):
        """Create the tray icon image"""
        try:
            # Try to load existing icon files first
            current_dir = os.path.dirname(os.path.abspath(__file__))
            parent_dir = os.path.dirname(current_dir)
            
            # Check for existing icon files
            icon_files = ['icon.png', 'icon.ico', 'icon.jpg', 'icon.jpeg']
            for icon_file in icon_files:
                icon_path = os.path.join(parent_dir, icon_file)
                if os.path.exists(icon_path):
                    try:
                        return Image.open(icon_path).resize((64, 64), Image.Resampling.LANCZOS)
                    except Exception as e:
                        print(f"Error loading icon file {icon_file}: {e}")
                        continue
            
            # If no icon file found, create a simple clock icon
            return self.create_clock_icon()
            
        except Exception as e:
            print(f"Error creating tray icon image: {e}")
            return self.create_simple_icon()
    
    def create_clock_icon(self):
        """Create a simple clock icon"""
        try:
            # Create 64x64 image
            image = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)
            
            # Draw clock face (circle)
            draw.ellipse([8, 8, 56, 56], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=2)
            
            # Draw hour markers
            for i in range(12):
                angle = i * 30 - 90  # -90 to start from top
                x1 = 32 + 20 * (1 if i % 3 == 0 else 0.85) * (1 if angle % 90 == 0 else 1)
                y1 = 32 + 20 * (1 if i % 3 == 0 else 0.85) * (1 if (angle + 90) % 180 == 0 else 1)
                x2 = 32 + 18 * (1 if i % 3 == 0 else 0.9) * (1 if angle % 90 == 0 else 1)
                y2 = 32 + 18 * (1 if i % 3 == 0 else 0.9) * (1 if (angle + 90) % 180 == 0 else 1)
                
                import math
                rad = math.radians(angle)
                x1 = 32 + 20 * math.cos(rad)
                y1 = 32 + 20 * math.sin(rad)
                x2 = 32 + (18 if i % 3 == 0 else 19) * math.cos(rad)
                y2 = 32 + (18 if i % 3 == 0 else 19) * math.sin(rad)
                
                draw.line([x1, y1, x2, y2], fill=(0, 0, 0, 255), width=2 if i % 3 == 0 else 1)
            
            # Draw clock hands (showing 10:10)
            # Hour hand (pointing to 10)
            hour_angle = math.radians(300 - 90)  # 10 o'clock position
            draw.line([32, 32, 32 + 12 * math.cos(hour_angle), 32 + 12 * math.sin(hour_angle)], 
                     fill=(0, 0, 0, 255), width=3)
            
            # Minute hand (pointing to 2)
            minute_angle = math.radians(60 - 90)  # 10 minutes position
            draw.line([32, 32, 32 + 16 * math.cos(minute_angle), 32 + 16 * math.sin(minute_angle)], 
                     fill=(0, 0, 0, 255), width=2)
            
            # Center dot
            draw.ellipse([30, 30, 34, 34], fill=(0, 0, 0, 255))
            
            return image
            
        except Exception as e:
            print(f"Error creating clock icon: {e}")
            return self.create_simple_icon()
    
    def create_simple_icon(self):
        """Create a simple fallback icon"""
        try:
            # Create simple 32x32 icon
            image = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
            draw = ImageDraw.Draw(image)
            
            # Draw simple clock
            draw.ellipse([4, 4, 28, 28], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255), width=2)
            draw.line([16, 16, 16, 8], fill=(0, 0, 0, 255), width=2)  # Hour hand
            draw.line([16, 16, 22, 16], fill=(0, 0, 0, 255), width=1)  # Minute hand
            
            return image
            
        except Exception as e:
            print(f"Error creating simple icon: {e}")
            # Return a minimal 16x16 white square as absolute fallback
            return Image.new('RGBA', (16, 16), (255, 255, 255, 255))
    
    def start_tray_icon(self):
        """Start the system tray icon in a separate thread"""
        if not PYSTRAY_AVAILABLE or not self.tray_icon:
            return
        
        try:
            if self.tray_thread is None or not self.tray_thread.is_alive():
                self.tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True)
                self.tray_thread.start()
        except Exception as e:
            print(f"Error starting tray icon: {e}")
    
    def stop_tray_icon(self):
        """Stop the system tray icon"""
        if self.tray_icon:
            try:
                self.tray_icon.stop()
            except Exception as e:
                print(f"Error stopping tray icon: {e}")
    
    def minimize_to_tray(self):
        """Minimize the application to system tray"""
        if not PYSTRAY_AVAILABLE:
            messagebox.showwarning("System Tray", 
                                 "System tray functionality is not available.\n"
                                 "Install pystray and PIL: pip install pystray pillow")
            return
        
        try:
            self.hide_window()
            self.start_tray_icon()
            
            # Show notification
            if hasattr(self, 'tray_icon') and self.tray_icon:
                self.tray_icon.notify("Remote Time Setter Pro minimized to system tray")
                
        except Exception as e:
            print(f"Error minimizing to tray: {e}")
            messagebox.showerror("Error", f"Could not minimize to system tray: {e}")
    
    def show_window(self, icon=None, item=None):
        """Show the main window"""
        try:
            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()
            
            # Update status
            if hasattr(self, 'status_var'):
                self.status_var.set("Application restored from system tray")
                
        except Exception as e:
            print(f"Error showing window: {e}")
    
    def hide_window(self, icon=None, item=None):
        """Hide the main window"""
        try:
            self.root.withdraw()
            
        except Exception as e:
            print(f"Error hiding window: {e}")
    
    def on_window_close(self):
        """Handle window close event"""
        try:
            # Check if minimize to tray on close is enabled
            if hasattr(self, 'minimize_on_close') and self.minimize_on_close:
                self.minimize_to_tray()
            else:
                # Show confirmation dialog
                if messagebox.askyesno("Exit", "Do you want to exit the application?\n\n"
                                     "Choose 'No' to minimize to system tray instead."):
                    self.quit_application()
                else:
                    self.minimize_to_tray()
                    
        except Exception as e:
            print(f"Error handling window close: {e}")
            self.quit_application()
    
    def quit_application(self, icon=None, item=None):
        """Quit the application completely"""
        try:
            # Stop any running servers
            if hasattr(self, 'server') and self.server:
                self.server.stop_server()
            
            # Stop tray icon
            self.stop_tray_icon()
            
            # Close main window
            self.root.quit()
            self.root.destroy()
            
            # Exit application
            sys.exit(0)
            
        except Exception as e:
            print(f"Error quitting application: {e}")
            sys.exit(1)
    
    def toggle_startup(self):
        """Toggle start with Windows functionality"""
        try:
            # This would implement registry changes on Windows
            # For now, just show a message
            messagebox.showinfo("Start with Windows", 
                              "This feature will be implemented in a future version.\n"
                              "For now, you can manually add the application to Windows startup folder.")
        except Exception as e:
            print(f"Error toggling startup: {e}")
    
    def toggle_minimize_on_close(self):
        """Toggle minimize to tray on close"""
        try:
            if not hasattr(self, 'minimize_on_close'):
                self.minimize_on_close = False
            
            self.minimize_on_close = not self.minimize_on_close
            
            status = "enabled" if self.minimize_on_close else "disabled"
            messagebox.showinfo("Minimize on Close", 
                              f"Minimize to tray on close is now {status}.")
                              
        except Exception as e:
            print(f"Error toggling minimize on close: {e}")
    
    # Quick action methods for tray menu
    def quick_sync_local(self, icon=None, item=None):
        """Quick sync local time from tray"""
        try:
            if hasattr(self, 'ntp_client'):
                result = self.ntp_client.sync_local_time()
                if result['status'] == 'success':
                    if self.tray_icon:
                        self.tray_icon.notify("Local time synchronized successfully!")
                else:
                    if self.tray_icon:
                        self.tray_icon.notify("Failed to sync local time")
            else:
                if self.tray_icon:
                    self.tray_icon.notify("NTP client not available")
                    
        except Exception as e:
            print(f"Error in quick sync: {e}")
            if self.tray_icon:
                self.tray_icon.notify("Error syncing time")
    
    def quick_start_server(self, icon=None, item=None):
        """Quick start server from tray"""
        try:
            if hasattr(self, 'toggle_server'):
                self.toggle_server()
                if self.tray_icon:
                    self.tray_icon.notify("Server toggled")
            else:
                if self.tray_icon:
                    self.tray_icon.notify("Server control not available")
                    
        except Exception as e:
            print(f"Error in quick start server: {e}")
            if self.tray_icon:
                self.tray_icon.notify("Error controlling server")
    
    def quick_scan_network(self, icon=None, item=None):
        """Quick scan network from tray"""
        try:
            if hasattr(self, 'start_network_scan'):
                self.start_network_scan()
                if self.tray_icon:
                    self.tray_icon.notify("Network scan started")
            else:
                if self.tray_icon:
                    self.tray_icon.notify("Network scanner not available")
                    
        except Exception as e:
            print(f"Error in quick scan: {e}")
            if self.tray_icon:
                self.tray_icon.notify("Error starting network scan")
    
    def set_window_icon(self):
        """Set the window icon"""
        try:
            # Try to set icon from file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            parent_dir = os.path.dirname(current_dir)
            
            icon_files = ['icon.ico', 'icon.png']
            for icon_file in icon_files:
                icon_path = os.path.join(parent_dir, icon_file)
                if os.path.exists(icon_path):
                    try:
                        self.root.iconbitmap(icon_path)
                        return
                    except Exception as e:
                        print(f"Could not set icon from {icon_file}: {e}")
                        continue
            
            # If no icon file found, create a simple icon
            self.create_window_icon()
            
        except Exception as e:
            print(f"Error setting window icon: {e}")
    
    def create_window_icon(self):
        """Create a simple window icon"""
        try:
            if PIL_AVAILABLE:
                # Create simple clock icon
                icon_image = self.create_clock_icon()
                
                # Convert to PhotoImage
                photo = ImageTk.PhotoImage(icon_image)
                self.root.iconphoto(True, photo)
                
        except Exception as e:
            print(f"Error creating window icon: {e}")