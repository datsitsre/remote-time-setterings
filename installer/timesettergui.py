"""
timesettergui.py - Main GUI class with Light Blue Theme
Refactored version with cleaner icon management integration
"""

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
from gui_components.taskbar_system import TaskbarAndTrayIconManager


class TimeSetterGUI(UISetupMixin, ClientTabMixin, NTPTabMixin, 
                    ScannerTabMixin, ServerTabMixin, CopyrightTabMixin, 
                    EventHandlersMixin, UtilsMixin):
    """Enhanced GUI for the time setter application with light blue theme"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Remote Time/Date Setter Pro")
        self.root.minsize(480, 660)
        self.root.resizable(False, False)
        
        # Initialize icon manager FIRST
        self.icon_manager = TaskbarAndTrayIconManager(root)
        self.icon_manager.parent_gui = self  # Set reference for tray menu callbacks
       # Additional icon refresh after window is fully visible
        self.root.after(500, self._refresh_all_icons)
        self.root.after(1500, self._refresh_all_icons)
        
        # Setup icons (taskbar and tray)
        self.icon_manager.setup_complete_icons()
        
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
        self.notebook = ttk.Notebook(main_container, style='Modern.TNotebook')
        self.notebook.grid(row=1, column=0, sticky="nsew")
        
        # Initialize server (client is created when needed)
        self.server = None
        self.server_thread = None
        
        # Initialize scanner
        self.scanner = NetworkScanner()
        self.scan_thread = None
        self.scan_queue = queue.Queue()
        
        # Setup all tabs
        self.setup_all_tabs()
        
        # Update scanner display
        self.update_scan_display()
        
        # Create status bar
        self.create_status_bar(root)
        
        # Setup window close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)
        
        # Apply final icon fixes after window is fully loaded
        #self.root.after(200, self.apply_final_icon_fixes)
        self.root.after(200, lambda: self.icon_manager.force_taskbar_icon() if hasattr(self.icon_manager, 'force_taskbar_icon') else None)
        
        # Update initial status
        if PYSTRAY_AVAILABLE and self.icon_manager.tray_icon:
            self.update_status("Ready - System tray enabled", self.colors['success'])
        else:
            self.update_status("Ready", self.colors['success'])
   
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
    
    def on_window_close(self):
        """Handle window close event - minimize to tray or exit"""
        if PYSTRAY_AVAILABLE and self.icon_manager.tray_icon:
            # Ask user preference
            response = messagebox.askyesnocancel(
                "Exit Application",
                "Do you want to minimize to system tray?\n\n" +
                "Yes - Minimize to tray\n" +
                "No - Exit application\n" +
                "Cancel - Keep window open"
            )
            
            if response is True:  # Yes - minimize to tray
                self.icon_manager.hide_window()
                self.icon_manager.show_notification(
                    "Minimized to Tray",
                    "Application is running in the system tray"
                )
            elif response is False:  # No - exit
                self.quit_application()
            # Cancel - do nothing
        else:
            # No tray available, just ask to exit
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
            if self.server and self.server.running:
                self.server.stop_server()
            
            # Stop tray icon
            if self.icon_manager and self.icon_manager.tray_icon:
                self.icon_manager.tray_icon.stop()
            
            # Destroy window
            self.root.quit()
            self.root.destroy()
        except:
            sys.exit(0)
    
    def apply_final_icon_fixes(self):
        """Apply final icon fixes after window is fully loaded"""
        try:
            self.icon_manager.apply_final_icon_fixes()
            print("✓ All icon fixes applied")
        except Exception as e:
            print(f"✗ Error applying final icon fixes: {e}")
    
    def update_status(self, message, color=None):
        """Update status label"""
        if hasattr(self, 'status_label') and self.status_label:
            self.status_label.config(text=message)
            if color:
                self.status_label.config(fg='white')
        else:
            print(f"Status: {message}")
    
    # Server control methods
    def toggle_server(self):
        """Start or stop the server"""
        if not self.server or not self.server.running:
            # Start server
            self.server = TimeServer()
            self.server_thread = threading.Thread(target=self.server.start_server)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            if hasattr(self, 'server_status_indicator'):
                self.server_status_indicator.config(fg=self.colors['success'])
            if hasattr(self, 'server_status_label'):
                self.server_status_label.config(text="Server Running")
            if hasattr(self, 'server_button'):
                self.server_button.config(
                    text="⏹️ Stop Server",
                    bg=self.colors['error']
                )
            
            # Notify via system tray
            self.icon_manager.show_notification(
                "Server Status",
                "Time server started"
            )
        else:
            # Stop server
            self.server.stop_server()
            
            if hasattr(self, 'server_status_indicator'):
                self.server_status_indicator.config(fg=self.colors['error'])
            if hasattr(self, 'server_status_label'):
                self.server_status_label.config(text="Server Stopped")
            if hasattr(self, 'server_button'):
                self.server_button.config(
                    text="▶️ Start Server",
                    bg=self.colors['success']
                )
            
            # Notify via system tray
            self.icon_manager.show_notification(
                "Server Status",
                "Time server stopped"
            )
    
    def send_time_to_client(self):
        """Send time to client"""
        try:
            ip_address = self.ip_entry.get().strip()
            if not ip_address:
                messagebox.showerror("Error", "Please enter an IP address")
                return
            
            # Get date and time values
            year = int(self.year_var.get())
            month = int(self.month_var.get())
            day = int(self.day_var.get())
            hour = int(self.hour_var.get())
            minute = int(self.minute_var.get())
            second = int(self.second_var.get())
            
            # Validate and create datetime
            dt = datetime.datetime(year, month, day, hour, minute, second)
            
            self.update_status("⏳ Sending time...", self.colors['warning'])
            
            # Create TimeClient with target IP when needed
            client = TimeClient(ip_address)
            response = client.send_time_update(dt)
            
            if response['status'] == 'success':
                self.update_status("✅ Time updated successfully", self.colors['success'])
                messagebox.showinfo("Success", response['message'])
                self.icon_manager.show_notification(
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

    def _refresh_all_icons(self):
        """Refresh all icons after window is visible"""
        try:
            if hasattr(self, 'icon_manager'):
                # Force taskbar icon
                if hasattr(self.icon_manager, 'taskbar_mgr'):
                    self.icon_manager.taskbar_mgr.force_taskbar_icon_update()
                    self.icon_manager.taskbar_mgr.set_window_icon()
        except Exception as e:
            print(f"Icon refresh error: {e}")


def main():
    """Main entry point"""
    root = Tk()
    app = TimeSetterGUI(root)
    
    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    root.mainloop()


if __name__ == "__main__":
    main()