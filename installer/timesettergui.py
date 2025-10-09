# timesettergui.py - Main GUI class with Light Blue Theme
import sys
import os

# Add the parent directory to the path to ensure imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from networkscanner import NetworkScanner
from config import SERVER_PORT
from tkinter import ttk, Frame, Label, Entry, Button, StringVar, END
from tkinter import *
from tkinter import PhotoImage
import datetime
import queue
import threading
from timeserver import TimeServer
from timeclient import TimeClient
from tkinter import messagebox
from ntptimesync import NTPTimeSync
import tkinter.font as tkFont
import math

# Check for system tray dependencies
try:
    import pystray
    from PIL import Image, ImageDraw, ImageTk
    PIL_AVAILABLE = True
    PYSTRAY_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    PYSTRAY_AVAILABLE = False

# Global variables for imports
import builtins
builtins.TimeServer = TimeServer
builtins.TimeClient = TimeClient
builtins.PIL_AVAILABLE = PIL_AVAILABLE
builtins.PYSTRAY_AVAILABLE = PYSTRAY_AVAILABLE
builtins.SERVER_PORT = SERVER_PORT
builtins.math = math

# Import GUI components
from gui_components.ui_setup import UISetupMixin
from gui_components.client_tab import ClientTabMixin
from gui_components.ntp_tab import NTPTabMixin
from gui_components.scanner_tab import ScannerTabMixin
from gui_components.server_tab import ServerTabMixin
from gui_components.copyright_tab import CopyrightTabMixin
from gui_components.event_handlers import EventHandlersMixin
from gui_components.utils import UtilsMixin
from gui_components.system_tray import SystemTrayMixin
from gui_components.taskbar_system import TaskbarAndTrayIconManager

class TimeSetterGUI(UISetupMixin, ClientTabMixin, NTPTabMixin, 
                    ScannerTabMixin, ServerTabMixin, CopyrightTabMixin, 
                    EventHandlersMixin, UtilsMixin, SystemTrayMixin, TaskbarAndTrayIconManager):
    """Enhanced GUI for the time setter application with light blue theme"""
    
    def __init__(self, root):
        self.root = root

        self.icon_manager = TaskbarAndTrayIconManager(root)
        self.icon_manager.setup_complete_icons()

        #Store reference for tay menu callbacks
        self.icon_manager.parent_gui = self

        self.root.title("Remote Time/Date Setter Pro")
        self.root.minsize(480, 660)
        self.root.resizable(False, False)
        
        # Initialize system tray settings
        #self.minimize_on_close = False
        #self.tray_icon = self.icon_manager.tray_icon
        #self.tray_thread = None
        
        # Configure root window grid for auto-adjustment
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
            
        # Light Blue Color Scheme
        self.colors = {
            'bg_primary': '#E3F2FD',        # Light blue primary background
            'bg_secondary': '#BBDEFB',      # Slightly darker light blue for contrast
            'accent': "#0958CE",            # Darker blue for accents
            'accent_hover': '#1565C0',      # Even darker blue for hover
            'success': '#10b981',
            'error': '#ef4444',
            'warning': '#f59e0b',
            'text_primary': "#020202",      # Black text
            'text_secondary': '#424242',    # Dark gray for secondary text
            'border': "#5B95C4"             # Light blue border
        }
                
        # Configure root window with light blue background
        self.root.configure(bg=self.colors['bg_primary'])
            
        # Define fonts with compact sizing
        self.fonts = {
            'title': tkFont.Font(family='Segoe UI', size=18, weight='bold'),
            'heading': tkFont.Font(family='Segoe UI', size=11, weight='bold'),
            'subheading': tkFont.Font(family='Segoe UI', size=10, weight='bold'),
            'body': tkFont.Font(family='Segoe UI', size=9),
            'button': tkFont.Font(family='Segoe UI', size=9, weight='bold'),
            'small': tkFont.Font(family='Segoe UI', size=8)
        }

        # Initialize status labels as None
        self.status_label = None
        self.global_status_label = None
        
        # Configure ttk styles
        self.setup_styles()
        
        # NTP client instance
        self.ntp_client = NTPTimeSync()
        
        # Create main container with minimal padding
        main_container = Frame(root, bg=self.colors['bg_primary'])
        main_container.grid(row=0, column=0, sticky="nsew", padx=8, pady=(8, 0))
        
        # Configure main container grid
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        
        # Title with reduced padding
        title_label = Label(main_container, text="⏰ Remote Time/Date Setter Pro",
                  font=self.fonts['title'], bg=self.colors['bg_primary'],
                  fg=self.colors['text_primary'])
        title_label.grid(row=0, column=0, pady=(0, 8))
        
        # Create styled notebook for tabs
        from tkinter import ttk
        self.notebook = ttk.Notebook(main_container, style='Modern.TNotebook')
        self.notebook.grid(row=1, column=0, sticky="nsew")
        
        # Setup all tabs (only once)
        self.setup_all_tabs()
        
        # Server and scanner instances
        self.server = None
        self.server_thread = None
        from networkscanner import NetworkScanner
        self.scanner = NetworkScanner()
        self.scan_thread = None

        import queue
        self.scan_queue = queue.Queue()
        
        # Update scan results periodically
        self.update_scan_display()
        
        # Create status bar (only once)
        self.create_status_bar(root)

        # Update tray menu callbacks
        #self.update_tray_callbacks()

        # Setup window close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)

        # Setup window close handler
        
        # Setup system tray (this will handle the menu and tray icon)
        if PYSTRAY_AVAILABLE:
            tray_success = self.setup_system_tray()
            if tray_success:
                self.status_label.config(text="Ready - System tray enabled")
            else:
                self.status_label.config(text="Ready - System tray not available")
        else:
            self.status_label.config(text="Ready - Install pystray for system tray support")

        #self.root.after(200, self.apply_all_icon_fixes)
        self.root.after(200, self.apply_final_icon_fixes)
    
    def setup_all_tabs(self):
        """Setup all application tabs"""
        # Client tab
        self.client_tab = Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(self.client_tab, text="   Set Time   ")
        self.setup_client_ui()
        
        # NTP tab
        self.ntp_tab = Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(self.ntp_tab, text="   NTP Sync   ")
        self.setup_ntp_ui()
        
        # Scanner tab
        self.scanner_tab = Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(self.scanner_tab, text="   Network Scanner   ")
        self.setup_scanner_ui()
        
        # Server tab
        self.server_tab = Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(self.server_tab, text="   Server Mode   ")
        self.setup_server_ui()
        
        # Copyright tab
        self.copyright_tab = Frame(self.notebook, bg=self.colors['bg_secondary'])
        self.notebook.add(self.copyright_tab, text="   About   ")
        self.setup_copyright_ui()

    '''    
    def update_tray_callbacks(self):
        """Update tray menu callbacks to use GUI methods"""
        if not hasattr(self, 'icon_manager') or not self.icon_manager.tray_icon:
            return
        
        # Replace tray callbacks with actual GUI methods
        self.icon_manager.tray_set_time = lambda icon=None, item=None: self.tray_action_set_time()
        self.icon_manager.tray_ntp_sync = lambda icon=None, item=None: self.tray_action_ntp_sync()
        self.icon_manager.tray_toggle_server = lambda icon=None, item=None: self.tray_action_toggle_server()
    
    def tray_action_set_time(self):
        """Switch to Set Time tab from tray"""
        self.icon_manager.show_window()
        self.root.after(100, lambda: self.notebook.select(0))
    
    def tray_action_ntp_sync(self):
        """Switch to NTP Sync tab from tray"""
        self.icon_manager.show_window()
        self.root.after(100, lambda: self.notebook.select(1))
    
    def tray_action_toggle_server(self):
        """Toggle server from tray"""
        self.root.after(0, self.toggle_server)
    
    def on_window_close(self):
        """Handle window close event"""
        if self.minimize_on_close and PYSTRAY_AVAILABLE:
            self.icon_manager.hide_window()
            if hasattr(self.icon_manager, 'tray_icon') and self.icon_manager.tray_icon:
                try:
                    self.icon_manager.tray_icon.notify(
                        "Minimized to Tray",
                        "Application is running in the background"
                    )
                except:
                    pass
        else:
            response = messagebox.askyesno(
                "Exit Application",
                "Are you sure you want to exit?"
            )
            if response:
                self.quit_application()
    
    def quit_application(self):
        """Quit the application completely"""
        try:
            # Stop server if running
            if hasattr(self, 'server') and self.server and self.server.running:
                self.server.stop_server()
            
            # Stop tray icon
            if hasattr(self, 'icon_manager') and self.icon_manager.tray_icon:
                self.icon_manager.tray_icon.stop()
            
            # Destroy window
            self.root.quit()
            self.root.destroy()
        except:
            sys.exit(0)  
    '''    
    
    def apply_final_icon_fixes(self):
        """Apply final icon fixes after window is fully loaded"""
        try:
            self.root.update()
            self.root.update_idletasks()
            
            # Force taskbar icon one more time
            if hasattr(self, 'icon_manager'):
                self.icon_manager.force_taskbar_icon()
            
            # Update status
            if PYSTRAY_AVAILABLE and self.icon_manager.tray_icon:
                self.update_status("Ready - System tray enabled", self.colors['success'])
            else:
                self.update_status("Ready", self.colors['success'])
            
            print("✓ All icon fixes applied")
        except Exception as e:
            print(f"Error applying final icon fixes: {e}") 
   
    def update_status(self, message, color=None):
        """Update status label"""
        if hasattr(self, 'status_label') and self.status_label:
            self.status_label.config(text=message)
            if color:
                self.status_label.config(fg='white')
        else:
            print(f"Status: {message}") 
    
    # Core application methods
    def start_network_scan(self):
        """Start scanning the network"""
        if self.scanner.scanning:
            self.scanner.stop_scan()
            self.scan_button.config(text="🔍 Scan Network")
            self.scan_status_label.config(text="Scan stopped")
            return
        
        for item in self.scan_tree.get_children():
            self.scan_tree.delete(item)
        
        self.scan_button.config(text="⏹️ Stop Scan")
        self.scan_status_label.config(text="Scanning...")
        self.scan_progress['value'] = 0
        
        def scan_worker():
            def progress_callback(checked, total):
                progress = (checked / total) * 100
                self.scan_queue.put(('progress', progress))
                self.scan_queue.put(('status', f"Scanning... {checked}/{total}"))
            
            results = self.scanner.scan_network(progress_callback)
            self.scan_queue.put(('complete', results))
        
        self.scan_thread = threading.Thread(target=scan_worker)
        self.scan_thread.daemon = True
        self.scan_thread.start()
    
    def update_scan_display(self):
        """Update the scan display from the queue"""
        try:
            while True:
                msg_type, data = self.scan_queue.get_nowait()
                
                if msg_type == 'progress':
                    self.scan_progress['value'] = data
                elif msg_type == 'status':
                    self.scan_status_label.config(text=data)
                elif msg_type == 'complete':
                    for result in data:
                        tag = 'available' if result['available'] else 'unavailable'
                        self.scan_tree.insert('', 'end', values=(result['ip'], 
                                                                result['hostname'],
                                                                result['status']), 
                                            tags=(tag,))
                    
                    self.scan_tree.tag_configure('available', foreground=self.colors['success'])
                    self.scan_tree.tag_configure('unavailable', foreground=self.colors['text_secondary'])
                    
                    self.scan_button.config(text="🔍 Scan Network")
                    self.scan_status_label.config(text=f"Scan complete. Found {len(data)} hosts")
                    self.scan_progress['value'] = 100
        
        except queue.Empty:
            pass
        
        self.root.after(100, self.update_scan_display)
    
    def use_current_time(self):
        """Update the time fields with current time"""
        now = datetime.datetime.now()
        self.year_var.set(str(now.year))
        self.month_var.set(f"{now.month:02d}")
        self.day_var.set(f"{now.day:02d}")
        self.hour_var.set(f"{now.hour:02d}")
        self.minute_var.set(f"{now.minute:02d}")
        self.second_var.set(f"{now.second:02d}")
    
    def set_remote_time(self):
        """Send time update to remote PC"""
        ip_address = self.ip_entry.get().strip()
        
        if not ip_address:
            messagebox.showerror("Error", "Please enter an IP address")
            return
        
        try:
            dt = datetime.datetime(
                year=int(self.year_var.get()),
                month=int(self.month_var.get()),
                day=int(self.day_var.get()),
                hour=int(self.hour_var.get()),
                minute=int(self.minute_var.get()),
                second=int(self.second_var.get())
            )
        
            self.update_status("Connecting...", self.colors['accent'])
            self.root.update()
            
            client = TimeClient(ip_address)
            response = client.send_time_update(dt)
            
            if response['status'] == 'success':
                self.update_status("✅ Time updated successfully!", self.colors['success'])
                messagebox.showinfo("Success", response['message'])
                
                # Notify via system tray if available
                if hasattr(self, 'tray_icon') and self.tray_icon and PYSTRAY_AVAILABLE:
                    self.tray_icon.notify(
                        "Time Update Success",
                        f"Time updated on {ip_address}"
                    )
            else:
                self.update_status("❌ Failed to update time", self.colors['error'])
                messagebox.showerror("Error", response['message'])
        except ValueError as e:
            messagebox.showerror("Error", "Invalid date/time values")
        except Exception as e:
            self.update_status("❌ Error occurred", self.colors['error'])
            messagebox.showerror("Error", str(e))
    
    def toggle_server(self):
        """Start or stop the server"""
        if not self.server or not self.server.running:
            self.server = TimeServer()
            self.server_thread = threading.Thread(target=self.server.start_server)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            self.server_status_indicator.config(fg=self.colors['success'])
            self.server_status_label.config(text="Server Running")
            self.server_button.config(text="⏹️ Stop Server", bg=self.colors['error'])
            
            # Notify via system tray if available
            if hasattr(self, 'tray_icon') and self.tray_icon and PYSTRAY_AVAILABLE:
                self.tray_icon.notify(
                    "Server Status",
                    "Time server started"
                )
        else:
            self.server.stop_server()
            self.server_status_indicator.config(fg=self.colors['error'])
            self.server_status_label.config(text="Server Stopped")
            self.server_button.config(text="▶️ Start Server", bg=self.colors['success'])
            
            # Notify via system tray if available
            if hasattr(self, 'tray_icon') and self.tray_icon and PYSTRAY_AVAILABLE:
                self.tray_icon.notify(
                    "Server Status",
                    "Time server stopped"
                )
    
    def fetch_ntp_time(self):
        """Fetch time using selected server"""
        server = self.ntp_server_var.get()
        try:
            result = self.ntp_client.get_ntp_time(server)
            if result.get('status') == 'success':
                self.ntp_time_label.config(text=result['formatted'],
                                         fg=self.colors['success'])
                self.update_status(f"Connected to {result['server']}", self.colors['success'])
                
                # Notify via system tray if available
                if hasattr(self, 'tray_icon') and self.tray_icon and PYSTRAY_AVAILABLE:
                    self.tray_icon.notify(
                        "NTP Sync",
                        f"Time fetched from {result['server']}"
                    )
            else:
                self.ntp_time_label.config(text="Sync Failed",
                                         fg=self.colors['error'])
                messagebox.showerror("Error", result.get('message', 'Unknown error'))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def update_status(self, message, color=None):
        """Safely update status label with optional color"""
        if hasattr(self, 'status_label') and self.status_label:
            self.status_label.config(text=message)
            if color:
                self.status_label.config(fg='white')  # Keep white text on blue status bar
        else:
            # Fallback to console if status_label doesn't exist yet
            print(f"Status: {message}")
        
    def set_time_on_selected(self):
        """Set time on the selected device from scan results"""
        selection = self.scan_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a device from the list")
            return
        
        item = self.scan_tree.item(selection[0])
        ip_address = item['values'][0]
        status = item['values'][2]
        
        if 'No Time Server' in status:
            messagebox.showerror("Error",
                               "Selected device does not have time server running.\n"
                               "Please start the server on target device first")
            return
        
        choice = messagebox.askyesnocancel(
            "Time Source",
            f"Set time on {ip_address}?\n\n"
            "Yes - Use NTP time (internet time)\n"
            "No - Set manually\n"
            "Cancel - Cancel operation"
        )
        
        if choice is None:
            return
        elif choice:
            self.notebook.select(1)
            self.ntp_ip_entry.delete(0, END)
            self.ntp_ip_entry.insert(0, ip_address)
            result = self.ntp_client.get_ntp_time(self.ntp_server_var.get())
            if result['status'] == 'success':
                self.root.after(1000, lambda: self.ntp_client.sync_remote_time(ip_address))
        else:
            self.notebook.select(0)
            self.ip_entry.delete(0, END)
            self.ip_entry.insert(0, ip_address)
            self.use_current_time()
    
    def refresh_selected(self):
        """Refresh the selected device from scan results"""
        selection = self.scan_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a device to refresh")
            return
        
        item = self.scan_tree.item(selection[0])
        ip_address = item['values'][0]
        
        result = self.scanner.check_host(ip_address, timeout=1)
        
        if result:
            tag = 'available' if result['available'] else 'unavailable'
            self.scan_tree.item(selection[0],
                              values=(result['ip'], result['hostname'], result['status']),
                              tags=(tag,))
            messagebox.showinfo("Refresh Complete", f"Status updated for {ip_address}")
        else:
            messagebox.showwarning("Host Unreachable", f"Could not reach {ip_address}")
    
    def target_frame_func(self):
        """Sync target with NTP time"""
        target_ip = self.ntp_ip_entry.get().strip()
        
        if not target_ip:
            messagebox.showerror("Error", "Please enter a target IP address")
            return
        
        try:
            self.update_status("Synchronizing with NTP...", self.colors['accent'])
            self.root.update()
            
            result = self.ntp_client.sync_remote_time(target_ip)
            
            if result['status'] == 'success':
                messagebox.showinfo("Success", f"Successfully synchronized {target_ip} with NTP time")
                self.update_status(f"Synchronized {target_ip}", self.colors['success'])
                
                # Notify via system tray if available
                if hasattr(self, 'tray_icon') and self.tray_icon and PYSTRAY_AVAILABLE:
                    self.tray_icon.notify(
                        "NTP Sync Complete",
                        f"Successfully synchronized {target_ip}"
                    )
            else:
                messagebox.showerror("Error", result['message'])
                self.update_status("Synchronization failed", self.colors['error'])
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.update_status("Error occurred", self.colors['error'])

    def set_window_icon(self):
        """Set window icon - MUST be called before window.mainloop()"""
        try:
            # Get the directory where the script is located
            if getattr(sys, 'frozen', False):
                application_path = sys._MEIPASS
            else:
                application_path = os.path.dirname(os.path.abspath(__file__))
            
            # Windows-specific: Set icon BEFORE anything else
            if sys.platform == 'win32':
                # Try ICO file first (required for Windows taskbar)
                icon_ico_path = os.path.join(application_path, "icon.ico")
                if os.path.exists(icon_ico_path):
                    try:
                        self.root.iconbitmap(icon_ico_path)
                        print(f"✓ Icon set: {icon_ico_path}")
                        
                        # CRITICAL: Force Windows to update taskbar
                        self.root.update_idletasks()
                        
                        # Set AppUserModelID immediately
                        self.set_app_user_model_id()
                        
                        return True
                    except Exception as e:
                        print(f"Error setting ICO: {e}")
            
            # Fallback to PNG for other platforms or if ICO fails
            icon_png_path = os.path.join(application_path, "icon.png")
            if os.path.exists(icon_png_path):
                try:
                    icon_image = PhotoImage(file=icon_png_path)
                    self.root.iconphoto(True, icon_image)
                    self.root._icon_image = icon_image
                    print(f"✓ Icon set (PNG): {icon_png_path}")
                    return True
                except Exception as e:
                    print(f"Error setting PNG: {e}")
            
            # If no icons exist, create them
            print("⚠️ No icon files found, creating default...")
            self.create_icon_files()
            
            # Try again after creating
            icon_ico_path = os.path.join(application_path, "icon.ico")
            if os.path.exists(icon_ico_path) and sys.platform == 'win32':
                self.root.iconbitmap(icon_ico_path)
                self.set_app_user_model_id()
                return True
            
        except Exception as e:
            print(f"Could not set window icon: {e}")
        
        return False

    def set_app_user_model_id(self):
        """Set Windows AppUserModelID for proper taskbar icon grouping"""
        try:
            if sys.platform == 'win32':
                import ctypes
                
                # Set unique AppUserModelID
                myappid = 'RemoteTimeSetter.TimeSetterPro.1.0.0'
                try:
                    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
                    print(f"✓ AppUserModelID set: {myappid}")
                except Exception as e:
                    print(f"Could not set AppUserModelID: {e}")
        except Exception as e:
            print(f"Error in set_app_user_model_id: {e}")

    def force_taskbar_icon_refresh(self):
        """Force Windows to refresh the taskbar icon"""
        try:
            if sys.platform == 'win32':
                import ctypes
                
                # Get window handle
                hwnd = self.root.winfo_id()
                
                # Get icon path
                application_path = os.path.dirname(os.path.abspath(__file__))
                icon_path = os.path.join(application_path, "icon.ico")
                
                if os.path.exists(icon_path):
                    # Load icon with proper flags
                    LR_LOADFROMFILE = 0x00000010
                    LR_DEFAULTSIZE = 0x00000040
                    IMAGE_ICON = 1
                    
                    # Load small icon (16x16)
                    hicon_small = ctypes.windll.user32.LoadImageW(
                        0,
                        icon_path,
                        IMAGE_ICON,
                        16, 16,
                        LR_LOADFROMFILE
                    )
                    
                    # Load large icon (32x32)
                    hicon_large = ctypes.windll.user32.LoadImageW(
                        0,
                        icon_path,
                        IMAGE_ICON,
                        32, 32,
                        LR_LOADFROMFILE
                    )
                    
                    # Set icons
                    WM_SETICON = 0x0080
                    ICON_SMALL = 0
                    ICON_BIG = 1
                    
                    if hicon_small:
                        ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, ICON_SMALL, hicon_small)
                        print("✓ Small icon set")
                    
                    if hicon_large:
                        ctypes.windll.user32.SendMessageW(hwnd, WM_SETICON, ICON_BIG, hicon_large)
                        print("✓ Large icon set")
                    
                    # Force window update
                    self.root.update_idletasks()
                    self.root.update()
                    
                    return True
        except Exception as e:
            print(f"Error forcing taskbar icon refresh: {e}")
        
        return False

    def create_icon_files(self):
        """Create icon files if they don't exist"""
        try:
            # Check if PIL is available
            try:
                from PIL import Image, ImageDraw
            except ImportError:
                print("⚠️ PIL not available, cannot create icons")
                return False
            
            import math
            
            application_path = os.path.dirname(os.path.abspath(__file__))
            
            # Create a simple clock icon
            def create_clock_icon(size):
                img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                
                padding = max(2, size // 16)
                center = size // 2
                
                # Draw clock circle
                draw.ellipse([padding, padding, size-padding, size-padding],
                            fill='#0958CE', outline='#1565C0', width=max(2, size//32))
                
                # Draw clock hands
                hour_length = size // 4
                hour_angle = math.radians(10 * 30 - 90)
                hour_x = center + hour_length * math.cos(hour_angle)
                hour_y = center + hour_length * math.sin(hour_angle)
                draw.line([center, center, hour_x, hour_y], fill='white', width=max(2, size//16))
                
                minute_length = size // 3
                minute_angle = math.radians(10 * 6 - 90)
                minute_x = center + minute_length * math.cos(minute_angle)
                minute_y = center + minute_length * math.sin(minute_angle)
                draw.line([center, center, minute_x, minute_y], fill='white', width=max(1, size//24))
                
                # Center dot
                dot_size = max(2, size // 16)
                draw.ellipse([center-dot_size, center-dot_size, center+dot_size, center+dot_size],
                            fill='white')
                
                return img
            
            # Create PNG
            png_path = os.path.join(application_path, "icon.png")
            base_icon = create_clock_icon(256)
            base_icon.save(png_path, 'PNG')
            print(f"✓ Created: {png_path}")
            
            # Create ICO with multiple sizes
            ico_path = os.path.join(application_path, "icon.ico")
            icon_sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
            
            icons = [create_clock_icon(size[0]) for size in icon_sizes]
            icons[0].save(ico_path, format='ICO', sizes=icon_sizes, append_images=icons[1:])
            print(f"✓ Created: {ico_path}")
            
            return True
            
        except Exception as e:
            print(f"Error creating icon files: {e}")
            return False

    def apply_all_icon_fixes(self):
        """Apply all icon fixes - call this after window is visible"""
        try:
            # Wait for window to be fully rendered
            self.root.update()
            self.root.update_idletasks()
            
            # Force taskbar icon refresh
            if sys.platform == 'win32':
                self.force_taskbar_icon_refresh()
            
            print("✓ All icon fixes applied")
        except Exception as e:
           print(f"Error applying icon fixes: {e}")
