#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro - GUI Server Launcher
User-friendly GUI interface for server-only installations
"""

import sys
import os
import signal
import threading
import time
import logging
import json
import datetime
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import tkinter.font as tkFont
from pathlib import Path

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from timeserver import TimeServer
    from config import SERVER_PORT
except ImportError as e:
    print(f"Error importing modules: {e}")
    sys.exit(1)

# Try to import system tray support
try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False

class ServerLauncherGUI:
    """GUI Server Launcher with modern interface"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Remote Time Server Pro")
        self.root.geometry("600x500")
        self.root.minsize(550, 450)
        
        # Server state
        self.server = None
        self.server_thread = None
        self.server_running = False
        self.start_time = None
        
        # Tray support
        self.tray_icon = None
        self.minimize_to_tray = tk.BooleanVar(value=True)
        
        # Setup logging
        self.setup_logging()
        
        # Color scheme - Professional blue theme
        self.colors = {
            'bg_primary': '#f8fafc',
            'bg_secondary': '#ffffff',
            'bg_dark': '#1e293b',
            'accent': '#3b82f6',
            'accent_hover': '#2563eb',
            'success': '#10b981',
            'error': '#ef4444',
            'warning': '#f59e0b',
            'text_primary': '#1f2937',
            'text_secondary': '#6b7280',
            'border': '#e2e8f0'
        }
        
        # Configure root
        self.root.configure(bg=self.colors['bg_primary'])
        
        # Fonts
        self.fonts = {
            'title': tkFont.Font(family='Segoe UI', size=16, weight='bold'),
            'heading': tkFont.Font(family='Segoe UI', size=12, weight='bold'),
            'body': tkFont.Font(family='Segoe UI', size=10),
            'button': tkFont.Font(family='Segoe UI', size=10, weight='bold'),
            'small': tkFont.Font(family='Segoe UI', size=8),
            'mono': tkFont.Font(family='Consolas', size=9)
        }
        
        # Setup signal handlers
        self.setup_signal_handlers()
        
        # Create UI
        self.create_ui()
        
        # Setup system tray if available
        if TRAY_AVAILABLE:
            self.setup_system_tray()
        
        # Start status update timer
        self.update_status_display()
        
        # Setup window close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_window_close)
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_dir = os.path.join(current_dir, "logs")
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, "server_gui.log")
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        self.log_file_path = log_file
    
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, shutting down...")
            self.stop_server()
            self.root.quit()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def create_ui(self):
        """Create the main user interface"""
        # Main container with padding
        main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Title section
        self.create_title_section(main_frame)
        
        # Server control section
        self.create_control_section(main_frame)
        
        # Status section
        self.create_status_section(main_frame)
        
        # Log section
        self.create_log_section(main_frame)
        
        # Footer section
        self.create_footer_section(main_frame)
    
    def create_title_section(self, parent):
        """Create title and info section"""
        title_frame = tk.Frame(parent, bg=self.colors['bg_secondary'], relief=tk.RAISED, bd=1)
        title_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Icon and title
        header_frame = tk.Frame(title_frame, bg=self.colors['bg_secondary'])
        header_frame.pack(fill=tk.X, padx=20, pady=15)
        
        # Server icon (using text)
        icon_label = tk.Label(header_frame, text="🖧", font=tkFont.Font(size=32),
                             bg=self.colors['bg_secondary'], fg=self.colors['accent'])
        icon_label.pack(side=tk.LEFT, padx=(0, 15))
        
        # Title and description
        text_frame = tk.Frame(header_frame, bg=self.colors['bg_secondary'])
        text_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        title_label = tk.Label(text_frame, text="Remote Time Server Pro",
                              font=self.fonts['title'], bg=self.colors['bg_secondary'],
                              fg=self.colors['text_primary'])
        title_label.pack(anchor=tk.W)
        
        desc_label = tk.Label(text_frame, text="Network Time Synchronization Server",
                             font=self.fonts['body'], bg=self.colors['bg_secondary'],
                             fg=self.colors['text_secondary'])
        desc_label.pack(anchor=tk.W)
        
        # Server info
        info_frame = tk.Frame(title_frame, bg=self.colors['bg_secondary'])
        info_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        port_info = tk.Label(info_frame, text=f"Port: {SERVER_PORT} | "
                                             f"Protocol: TCP | "
                                             f"Python: {sys.version.split()[0]}",
                            font=self.fonts['small'], bg=self.colors['bg_secondary'],
                            fg=self.colors['text_secondary'])
        port_info.pack(anchor=tk.W)
    
    def create_control_section(self, parent):
        """Create server control section"""
        control_frame = tk.Frame(parent, bg=self.colors['bg_secondary'], relief=tk.RAISED, bd=1)
        control_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Section title
        control_title = tk.Label(control_frame, text="🎛️ Server Controls",
                                font=self.fonts['heading'], bg=self.colors['bg_secondary'],
                                fg=self.colors['text_primary'])
        control_title.pack(anchor=tk.W, padx=20, pady=(15, 10))
        
        # Control buttons frame
        button_frame = tk.Frame(control_frame, bg=self.colors['bg_secondary'])
        button_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        # Start/Stop button
        self.control_button = tk.Button(button_frame, text="▶️ Start Server",
                                       command=self.toggle_server,
                                       font=self.fonts['button'],
                                       bg=self.colors['success'], fg='white',
                                       relief=tk.RAISED, bd=2, padx=20, pady=8)
        self.control_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Restart button
        self.restart_button = tk.Button(button_frame, text="🔄 Restart Server",
                                       command=self.restart_server,
                                       font=self.fonts['button'],
                                       bg=self.colors['warning'], fg='white',
                                       relief=tk.RAISED, bd=2, padx=20, pady=8,
                                       state=tk.DISABLED)
        self.restart_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # Settings button
        settings_button = tk.Button(button_frame, text="⚙️ Settings",
                                   command=self.show_settings,
                                   font=self.fonts['button'],
                                   bg=self.colors['accent'], fg='white',
                                   relief=tk.RAISED, bd=2, padx=20, pady=8)
        settings_button.pack(side=tk.LEFT)
        
        # Options frame
        options_frame = tk.Frame(control_frame, bg=self.colors['bg_secondary'])
        options_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        # Auto-start checkbox
        self.auto_start = tk.BooleanVar()
        auto_check = tk.Checkbutton(options_frame, text="Start server automatically when app opens",
                                   variable=self.auto_start, font=self.fonts['body'],
                                   bg=self.colors['bg_secondary'], fg=self.colors['text_primary'])
        auto_check.pack(anchor=tk.W)
        
        # Minimize to tray checkbox (if available)
        if TRAY_AVAILABLE:
            tray_check = tk.Checkbutton(options_frame, text="Minimize to system tray",
                                       variable=self.minimize_to_tray, font=self.fonts['body'],
                                       bg=self.colors['bg_secondary'], fg=self.colors['text_primary'])
            tray_check.pack(anchor=tk.W)
    
    def create_status_section(self, parent):
        """Create server status section"""
        status_frame = tk.Frame(parent, bg=self.colors['bg_secondary'], relief=tk.RAISED, bd=1)
        status_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Section title
        status_title = tk.Label(status_frame, text="📊 Server Status",
                               font=self.fonts['heading'], bg=self.colors['bg_secondary'],
                               fg=self.colors['text_primary'])
        status_title.pack(anchor=tk.W, padx=20, pady=(15, 10))
        
        # Status grid
        status_grid = tk.Frame(status_frame, bg=self.colors['bg_secondary'])
        status_grid.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        # Status indicators
        indicators_frame = tk.Frame(status_grid, bg=self.colors['bg_secondary'])
        indicators_frame.pack(fill=tk.X)
        
        # Server status
        tk.Label(indicators_frame, text="Status:", font=self.fonts['body'],
                bg=self.colors['bg_secondary'], fg=self.colors['text_secondary']).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        self.status_indicator = tk.Label(indicators_frame, text="⚫ Stopped",
                                        font=self.fonts['body'], bg=self.colors['bg_secondary'],
                                        fg=self.colors['error'])
        self.status_indicator.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Uptime
        tk.Label(indicators_frame, text="Uptime:", font=self.fonts['body'],
                bg=self.colors['bg_secondary'], fg=self.colors['text_secondary']).grid(row=1, column=0, sticky=tk.W, pady=2)
        
        self.uptime_label = tk.Label(indicators_frame, text="00:00:00",
                                    font=self.fonts['mono'], bg=self.colors['bg_secondary'],
                                    fg=self.colors['text_primary'])
        self.uptime_label.grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Connection count (placeholder)
        tk.Label(indicators_frame, text="Connections:", font=self.fonts['body'],
                bg=self.colors['bg_secondary'], fg=self.colors['text_secondary']).grid(row=2, column=0, sticky=tk.W, pady=2)
        
        self.connections_label = tk.Label(indicators_frame, text="0",
                                         font=self.fonts['mono'], bg=self.colors['bg_secondary'],
                                         fg=self.colors['text_primary'])
        self.connections_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        # Local IP
        tk.Label(indicators_frame, text="Local IP:", font=self.fonts['body'],
                bg=self.colors['bg_secondary'], fg=self.colors['text_secondary']).grid(row=3, column=0, sticky=tk.W, pady=2)
        
        try:
            import socket
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
        except:
            local_ip = "Unknown"
        
        self.ip_label = tk.Label(indicators_frame, text=local_ip,
                                font=self.fonts['mono'], bg=self.colors['bg_secondary'],
                                fg=self.colors['text_primary'])
        self.ip_label.grid(row=3, column=1, sticky=tk.W, padx=(10, 0), pady=2)
    
    def create_log_section(self, parent):
        """Create log display section"""
        log_frame = tk.Frame(parent, bg=self.colors['bg_secondary'], relief=tk.RAISED, bd=1)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Section title with controls
        log_header = tk.Frame(log_frame, bg=self.colors['bg_secondary'])
        log_header.pack(fill=tk.X, padx=20, pady=(15, 10))
        
        log_title = tk.Label(log_header, text="📄 Server Log",
                            font=self.fonts['heading'], bg=self.colors['bg_secondary'],
                            fg=self.colors['text_primary'])
        log_title.pack(side=tk.LEFT)
        
        # Log controls
        log_controls = tk.Frame(log_header, bg=self.colors['bg_secondary'])
        log_controls.pack(side=tk.RIGHT)
        
        clear_button = tk.Button(log_controls, text="🗑️ Clear",
                                command=self.clear_log,
                                font=self.fonts['small'],
                                bg=self.colors['text_secondary'], fg='white',
                                relief=tk.RAISED, bd=1, padx=10, pady=4)
        clear_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        save_button = tk.Button(log_controls, text="💾 Save",
                               command=self.save_log,
                               font=self.fonts['small'],
                               bg=self.colors['accent'], fg='white',
                               relief=tk.RAISED, bd=1, padx=10, pady=4)
        save_button.pack(side=tk.RIGHT)
        
        # Log text area
        log_container = tk.Frame(log_frame, bg=self.colors['bg_secondary'])
        log_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 15))
        
        self.log_text = scrolledtext.ScrolledText(log_container,
                                                 font=self.fonts['mono'],
                                                 bg='#1e1e1e', fg='#ffffff',
                                                 insertbackground='white',
                                                 selectbackground='#404040',
                                                 height=8, wrap=tk.WORD,
                                                 state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Add initial log message
        self.add_log_message("Server GUI initialized")
    
    def create_footer_section(self, parent):
        """Create footer with additional info"""
        footer_frame = tk.Frame(parent, bg=self.colors['bg_dark'], height=40)
        footer_frame.pack(fill=tk.X)
        footer_frame.pack_propagate(False)
        
        # Footer content
        footer_content = tk.Frame(footer_frame, bg=self.colors['bg_dark'])
        footer_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=8)
        
        # Left side - version info
        version_label = tk.Label(footer_content, text="Remote Time Server Pro v1.0.0",
                                font=self.fonts['small'], bg=self.colors['bg_dark'],
                                fg='white')
        version_label.pack(side=tk.LEFT)
        
        # Right side - current time
        self.time_label = tk.Label(footer_content, text="",
                                  font=self.fonts['mono'], bg=self.colors['bg_dark'],
                                  fg='white')
        self.time_label.pack(side=tk.RIGHT)
    
    def toggle_server(self):
        """Start or stop the server"""
        if not self.server_running:
            self.start_server()
        else:
            self.stop_server()
    
    def start_server(self):
        """Start the time server"""
        try:
            self.add_log_message("Starting time server...")
            
            self.server = TimeServer(SERVER_PORT)
            self.server_thread = threading.Thread(target=self._run_server)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            self.server_running = True
            self.start_time = datetime.datetime.now()
            
            # Update UI
            self.control_button.config(text="⏹️ Stop Server", bg=self.colors['error'])
            self.restart_button.config(state=tk.NORMAL)
            self.status_indicator.config(text="🟢 Running", fg=self.colors['success'])
            
            self.add_log_message(f"Server started successfully on port {SERVER_PORT}")
            
            # Notify via tray if available
            if self.tray_icon:
                self.tray_icon.notify("Server Started", "Time server is now running")
            
        except Exception as e:
            self.add_log_message(f"Failed to start server: {e}", level="ERROR")
            messagebox.showerror("Server Error", f"Failed to start server:\n{e}")
    
    def stop_server(self):
        """Stop the time server"""
        try:
            self.add_log_message("Stopping time server...")
            
            if self.server:
                self.server.stop_server()
                self.server = None
            
            self.server_running = False
            self.start_time = None
            
            # Update UI
            self.control_button.config(text="▶️ Start Server", bg=self.colors['success'])
            self.restart_button.config(state=tk.DISABLED)
            self.status_indicator.config(text="⚫ Stopped", fg=self.colors['error'])
            self.uptime_label.config(text="00:00:00")
            
            self.add_log_message("Server stopped successfully")
            
            # Notify via tray if available
            if self.tray_icon:
                self.tray_icon.notify("Server Stopped", "Time server has been stopped")
            
        except Exception as e:
            self.add_log_message(f"Error stopping server: {e}", level="ERROR")
    
    def restart_server(self):
        """Restart the server"""
        if self.server_running:
            self.add_log_message("Restarting server...")
            self.stop_server()
            # Wait a moment before restarting
            self.root.after(1000, self.start_server)
        else:
            self.start_server()
    
    def _run_server(self):
        """Run the server in a separate thread"""
        try:
            self.server.start_server()
        except Exception as e:
            self.add_log_message(f"Server thread error: {e}", level="ERROR")
    
    def show_settings(self):
        """Show settings dialog"""
        settings_window = tk.Toplevel(self.root)
        settings_window.title("Server Settings")
        settings_window.geometry("400x300")
        settings_window.transient(self.root)
        settings_window.grab_set()
        
        # Center the window
        settings_window.geometry("+%d+%d" % (
            self.root.winfo_rootx() + 100,
            self.root.winfo_rooty() + 50
        ))
        
        # Settings content
        settings_frame = tk.Frame(settings_window, bg=self.colors['bg_secondary'])
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(settings_frame, text="⚙️ Server Settings",
                font=self.fonts['heading'], bg=self.colors['bg_secondary']).pack(pady=(0, 20))
        
        # Port setting
        port_frame = tk.Frame(settings_frame, bg=self.colors['bg_secondary'])
        port_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(port_frame, text="Server Port:", font=self.fonts['body'],
                bg=self.colors['bg_secondary']).pack(side=tk.LEFT)
        
        port_entry = tk.Entry(port_frame, font=self.fonts['mono'], width=10)
        port_entry.pack(side=tk.RIGHT)
        port_entry.insert(0, str(SERVER_PORT))
        
        # Log level setting
        log_frame = tk.Frame(settings_frame, bg=self.colors['bg_secondary'])
        log_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(log_frame, text="Log Level:", font=self.fonts['body'],
                bg=self.colors['bg_secondary']).pack(side=tk.LEFT)
        
        log_var = tk.StringVar(value="INFO")
        log_combo = ttk.Combobox(log_frame, textvariable=log_var,
                                values=["DEBUG", "INFO", "WARNING", "ERROR"],
                                state="readonly", width=10)
        log_combo.pack(side=tk.RIGHT)
        
        # Buttons
        button_frame = tk.Frame(settings_frame, bg=self.colors['bg_secondary'])
        button_frame.pack(fill=tk.X, pady=(30, 0))
        
        tk.Button(button_frame, text="Save", command=settings_window.destroy,
                 bg=self.colors['success'], fg='white', padx=20).pack(side=tk.RIGHT, padx=(10, 0))
        
        tk.Button(button_frame, text="Cancel", command=settings_window.destroy,
                 bg=self.colors['text_secondary'], fg='white', padx=20).pack(side=tk.RIGHT)
    
    def add_log_message(self, message, level="INFO"):
        """Add message to log display"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\n"
        
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_entry)
        self.log_text.config(state=tk.DISABLED)
        self.log_text.see(tk.END)
        
        # Also log to file
        if level == "ERROR":
            self.logger.error(message)
        elif level == "WARNING":
            self.logger.warning(message)
        else:
            self.logger.info(message)
    
    def clear_log(self):
        """Clear the log display"""
        if messagebox.askyesno("Clear Log", "Are you sure you want to clear the log?"):
            self.log_text.config(state=tk.NORMAL)
            self.log_text.delete(1.0, tk.END)
            self.log_text.config(state=tk.DISABLED)
            self.add_log_message("Log cleared by user")
    
    def save_log(self):
        """Save log to file"""
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="Save Log File"
            )
            
            if filename:
                log_content = self.log_text.get(1.0, tk.END)
                with open(filename, 'w') as f:
                    f.write(log_content)
                self.add_log_message(f"Log saved to {filename}")
                messagebox.showinfo("Save Complete", f"Log saved to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Save Error", f"Failed to save log:\n{e}")
    
    def update_status_display(self):
        """Update status display elements"""
        # Update current time
        current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=current_time)
        
        # Update uptime if server is running
        if self.server_running and self.start_time:
            uptime = datetime.datetime.now() - self.start_time
            hours = int(uptime.total_seconds() // 3600)
            minutes = int((uptime.total_seconds() % 3600) // 60)
            seconds = int(uptime.total_seconds() % 60)
            uptime_str = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            self.uptime_label.config(text=uptime_str)
        
        # Schedule next update
        self.root.after(1000, self.update_status_display)
    
    def setup_system_tray(self):
        """Setup system tray icon"""
        try:
            # Create simple icon
            image = Image.new('RGB', (64, 64), color='blue')
            draw = ImageDraw.Draw(image)
            draw.ellipse([16, 16, 48, 48], fill='white')
            draw.text((20, 20), "TS", fill='blue')
            
            # Create tray menu
            menu = pystray.Menu(
                pystray.MenuItem("Show Window", self.show_window),
                pystray.MenuItem("Start Server", self.start_server, enabled=lambda item: not self.server_running),
                pystray.MenuItem("Stop Server", self.stop_server, enabled=lambda item: self.server_running),
                pystray.MenuItem("---", None),
                pystray.MenuItem("Exit", self.quit_application)
            )
            
            self.tray_icon = pystray.Icon("TimeServer", image, "Remote Time Server", menu)
            
            # Start tray in separate thread
            tray_thread = threading.Thread(target=self.tray_icon.run)
            tray_thread.daemon = True
            tray_thread.start()
            
            return True
        except Exception as e:
            self.add_log_message(f"Failed to setup system tray: {e}", level="WARNING")
            return False
    
    def show_window(self, icon=None, item=None):
        """Show the main window"""
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def on_window_close(self):
        """Handle window close event"""
        if self.minimize_to_tray.get() and TRAY_AVAILABLE and self.tray_icon:
            self.root.withdraw()
            if self.tray_icon:
                self.tray_icon.notify("Minimized to Tray", "Server is still running in the background")
        else:
            self.quit_application()
    
    def quit_application(self, icon=None, item=None):
        """Quit the application"""
        if self.server_running:
            if messagebox.askyesno("Confirm Exit", "Server is running. Stop server and exit?"):
                self.stop_server()
            else:
                return
        
        # Stop tray icon
        if self.tray_icon:
            self.tray_icon.stop()
        
        self.root.quit()
        self.root.destroy()

def main():
    """Main function"""
    # Check if GUI mode is requested or if it's the default
    if len(sys.argv) > 1 and sys.argv[1] in ['--console', '-c']:
        # Import and run console version
        from server_launcher import ServerLauncher
        launcher = ServerLauncher()
        launcher.start_server()
    else:
        # Run GUI version
        root = tk.Tk()
        app = ServerLauncherGUI(root)
        
        # Auto-start server if requested
        if '--autostart' in sys.argv:
            root.after(1000, app.start_server)
        
        root.mainloop()

if __name__ == "__main__":
    main()