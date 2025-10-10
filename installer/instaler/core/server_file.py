import os
import platform
import datetime
import json



class ServerConfig:
    def create_gui_server_launcher(self, install_dir):
            """Create the GUI server launcher file with proper icon support"""
            try:
                launcher_content = '''#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro - GUI Server Launcher
Professional GUI interface for server-only installations
"""

import sys
import os
import signal
import threading
import time
import logging
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import tkinter.font as tkFont
from datetime import datetime
import subprocess
import platform
import math

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False
    print("System tray not available - install pystray and Pillow for tray support")

try:
    from timeserver import TimeServer
    from config import SERVER_PORT
except ImportError as e:
    print(f"Error importing modules: {e}")
    sys.exit(1)

class ServerLauncherGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Remote Time/Date Setter Pro - Server")
        self.root.minsize(480, 660)
        self.root.resizable(False, False)
        
        self.server = None
        self.server_thread = None
        self.running = False
        self.start_time = None
        self.connection_count = 0
        
        self.tray_icon = None
        self.minimize_to_tray = True
        self.show_tray_notifications = True

        # Set window icon
        self.set_window_icon()

        self.colors = {
            'bg_primary': "#98BCD6",
            'bg_secondary': '#BBDEFB',
            'bg_tertiary': "#BBDEFB",
            'accent': '#00d4ff',
            'success': '#4caf50',
            'error': '#f44336',
            'warning': '#ff9800',
            'text_primary': "#020202",
            'text_secondary': "#424242"
        } 
        
        self.root.configure(bg=self.colors['bg_primary'])
        self.setup_logging()
        self.create_gui()
        
        if TRAY_AVAILABLE:
            self.setup_system_tray()
        
        self.setup_signal_handlers()
        self.update_status_display()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        if TRAY_AVAILABLE:
            self.root.bind("<Unmap>", self.on_minimize)
    
    def set_window_icon(self):
        """Set window icon for server launcher"""
        try:
            icon_path = os.path.join(current_dir, "icon.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
                return
            
            # Create icon if it doesn't exist
            self.create_server_icon()
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception as e:
            print(f"Could not set window icon: {e}")
    
    def create_server_icon(self):
        """Create server-specific icon"""
        try:
            temp_root = tk.Tk()
            temp_root.withdraw()
            
            size = 32
            icon = tk.PhotoImage(width=size, height=size)
            
            # Server-themed icon (different from main app)
            for x in range(size):
                for y in range(size):
                    icon.put("#98BCD6", (x, y))
            
            center_x, center_y = size // 2, size // 2
            
            def put_pixel(img, x, y, color):
                if 0 <= x < size and 0 <= y < size:
                    img.put(color, (x, y))
            
            # Draw server tower
            tower_width = 8
            tower_height = 20
            start_x = center_x - tower_width // 2
            start_y = center_y - tower_height // 2
            
            # Tower body
            for x in range(tower_width):
                for y in range(tower_height):
                    put_pixel(icon, start_x + x, start_y + y, "#4caf50")
            
            # Server indicator lights
            for i in range(3):
                light_y = start_y + 4 + i * 4
                put_pixel(icon, start_x + 2, light_y, "#00d4ff")
                put_pixel(icon, start_x + tower_width - 3, light_y, "#00d4ff")
            
            # Save icon
            png_path = os.path.join(current_dir, "server_icon.png") 
            icon.write(png_path, format="png")
            
            # Convert to ICO
            ico_path = os.path.join(current_dir, "icon.ico")
            try:
                from PIL import Image
                img = Image.open(png_path)
                img.save(ico_path, format='ICO', sizes=[(32, 32), (16, 16)])
            except ImportError:
                shutil.copy2(png_path, ico_path)
            
            temp_root.destroy()
            
        except Exception as e:
            print(f"Error creating server icon: {e}")
    
    def setup_logging(self):
        log_dir = os.path.join(current_dir, "logs")
        os.makedirs(log_dir, exist_ok=True)
        self.log_file = os.path.join(log_dir, "server_gui.log")
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(self.log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def create_gui(self):
        main_frame = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        self.create_title_section(main_frame)
        self.create_status_section(main_frame)
        self.create_controls_section(main_frame)
        
        if TRAY_AVAILABLE:
            self.create_tray_options_section(main_frame)
        
        self.create_log_section(main_frame)
    
    def create_title_section(self, parent):
        title_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        title_frame.pack(fill=tk.X, pady=(0, 20))
        
        title_label = tk.Label(title_frame, 
                            text="Remote Time Server Pro",
                            font=tkFont.Font(family='Segoe UI', size=20, weight='bold'),
                            bg=self.colors['bg_primary'],
                            fg=self.colors['text_primary'])
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame,
                                text="Professional Network Time Synchronization Server",
                                font=tkFont.Font(family='Segoe UI', size=10),
                                bg=self.colors['bg_primary'],
                                fg=self.colors['text_secondary'])
        subtitle_label.pack(pady=(5, 0))
    
    def create_status_section(self, parent):
        status_frame = tk.Frame(parent, bg=self.colors['bg_tertiary'], relief=tk.RAISED, bd=2)
        status_frame.pack(fill=tk.X, pady=(0, 15), ipady=15)
        
        status_header = tk.Label(status_frame,
                            text="Server Status",
                            font=tkFont.Font(family='Segoe UI', size=12, weight='bold'),
                            bg=self.colors['bg_tertiary'],
                            fg=self.colors['text_primary'])
        status_header.pack(pady=(0, 10))
        
        indicators_frame = tk.Frame(status_frame, bg=self.colors['bg_tertiary'])
        indicators_frame.pack(fill=tk.X, padx=20)
        
        self.create_status_row(indicators_frame, "Status:", "● STOPPED", 'status_indicator', self.colors['error'])
        self.create_status_row(indicators_frame, "Port:", f"{SERVER_PORT}", 'port_label', self.colors['text_primary'])
        self.create_status_row(indicators_frame, "Uptime:", "00:00:00", 'uptime_label', self.colors['text_primary'])
    
    def create_status_row(self, parent, label_text, value_text, attr_name, color):
        row = tk.Frame(parent, bg=self.colors['bg_tertiary'])
        row.pack(fill=tk.X, pady=5)
        
        tk.Label(row, text=label_text, 
                font=tkFont.Font(family='Segoe UI', size=10, weight='bold'),
                bg=self.colors['bg_tertiary'], fg=self.colors['text_secondary']).pack(side=tk.LEFT)
        
        label = tk.Label(row, text=value_text,
                        font=tkFont.Font(family='Segoe UI', size=10, weight='bold'),
                        bg=self.colors['bg_tertiary'], fg=color)
        label.pack(side=tk.LEFT, padx=(10, 0))
        
        setattr(self, attr_name, label)
    
    def create_controls_section(self, parent):
        controls_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        controls_frame.pack(fill=tk.X, pady=(0, 15))
        
        button_frame = tk.Frame(controls_frame, bg=self.colors['bg_primary'])
        button_frame.pack()
        
        self.start_button = tk.Button(button_frame, text="Start Server",
                                    command=self.start_server,
                                    font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                                    bg=self.colors['success'], fg='white',
                                    relief=tk.RAISED, bd=3, padx=20, pady=10)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = tk.Button(button_frame, text="Stop Server",
                                command=self.stop_server,
                                font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                                bg=self.colors['error'], fg='white',
                                relief=tk.RAISED, bd=3, padx=20, pady=10,
                                state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.restart_button = tk.Button(button_frame, text="Restart",
                                    command=self.restart_server,
                                    font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                                    bg=self.colors['warning'], fg='white',
                                    relief=tk.RAISED, bd=3, padx=20, pady=10,
                                    state=tk.DISABLED)
        self.restart_button.pack(side=tk.LEFT, padx=5)
        
        if TRAY_AVAILABLE:
            self.minimize_button = tk.Button(button_frame, text="Minimize to Tray",
                                        command=self.minimize_to_tray_now,
                                        font=tkFont.Font(family='Segoe UI', size=10),
                                        bg=self.colors['accent'], fg='white',
                                        relief=tk.RAISED, bd=2, padx=15, pady=8)
            self.minimize_button.pack(side=tk.RIGHT, padx=5)
    
    def create_tray_options_section(self, parent):
        if not TRAY_AVAILABLE:
            return
            
        tray_frame = tk.Frame(parent, bg=self.colors['bg_secondary'], relief=tk.RAISED, bd=2)
        tray_frame.pack(fill=tk.X, pady=(0, 15), ipady=8)
        
        tray_header = tk.Label(tray_frame,
                            text="System Tray Options",
                            font=tkFont.Font(family='Segoe UI', size=11, weight='bold'),
                            bg=self.colors['bg_secondary'],
                            fg=self.colors['text_primary'])
        tray_header.pack(pady=(0, 8))
        
        options_frame = tk.Frame(tray_frame, bg=self.colors['bg_secondary'])
        options_frame.pack(fill=tk.X, padx=20)
        
        self.minimize_to_tray_var = tk.BooleanVar(value=True)
        minimize_check = tk.Checkbutton(options_frame,
                                    text="Minimize to tray when window is closed",
                                    variable=self.minimize_to_tray_var,
                                    command=self.toggle_minimize_to_tray,
                                    font=tkFont.Font(family='Segoe UI', size=9),
                                    bg=self.colors['bg_secondary'],
                                    fg=self.colors['text_primary'],
                                    selectcolor=self.colors['bg_tertiary'])
        minimize_check.pack(anchor=tk.W, pady=2)
        
        self.show_notifications_var = tk.BooleanVar(value=True)
        notifications_check = tk.Checkbutton(options_frame,
                                            text="Show tray notifications",
                                            variable=self.show_notifications_var,
                                            command=self.toggle_notifications,
                                            font=tkFont.Font(family='Segoe UI', size=9),
                                            bg=self.colors['bg_secondary'],
                                            fg=self.colors['text_primary'],
                                            selectcolor=self.colors['bg_tertiary'])
        notifications_check.pack(anchor=tk.W, pady=2)
    
    def create_log_section(self, parent):
        log_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        log_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        log_header_frame = tk.Frame(log_frame, bg=self.colors['bg_primary'])
        log_header_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(log_header_frame, text="Server Logs",
                font=tkFont.Font(family='Segoe UI', size=12, weight='bold'),
                bg=self.colors['bg_primary'], fg=self.colors['text_primary']).pack(side=tk.LEFT)
        
        log_controls = tk.Frame(log_header_frame, bg=self.colors['bg_primary'])
        log_controls.pack(side=tk.RIGHT)
        
        tk.Button(log_controls, text="Clear", command=self.clear_logs,
                font=tkFont.Font(family='Segoe UI', size=8),
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                relief=tk.RAISED, bd=2, padx=8, pady=3).pack(side=tk.LEFT, padx=2)
        
        tk.Button(log_controls, text="Save", command=self.save_logs,
                font=tkFont.Font(family='Segoe UI', size=8),
                bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                relief=tk.RAISED, bd=2, padx=8, pady=3).pack(side=tk.LEFT, padx=2)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, 
                                                height=8,
                                                font=tkFont.Font(family='Consolas', size=9),
                                                bg=self.colors['bg_secondary'],
                                                fg=self.colors['text_primary'],
                                                relief=tk.SUNKEN, bd=2)
        self.log_text.pack(fill=tk.BOTH, expand=True)
    
    def setup_system_tray(self):
        if not TRAY_AVAILABLE:
            return
        
        try:
            icon_image = self.create_tray_icon()
            
            menu_items = [
                pystray.MenuItem("Show", self.show_window, default=True),
                pystray.MenuItem("Start Server", self.start_server_from_tray, 
                            enabled=lambda item: not self.running),
                pystray.MenuItem("Stop Server", self.stop_server_from_tray,
                            enabled=lambda item: self.running),
                pystray.MenuItem("Restart Server", self.restart_server_from_tray,
                            enabled=lambda item: self.running),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Exit", self.quit_application)
            ]
            
            self.tray_icon = pystray.Icon(
                "RemoteTimeServerPro",
                icon_image,
                "Remote Time Server Pro",
                menu=pystray.Menu(*menu_items)
            )
            
            self.tray_thread = threading.Thread(target=self.run_tray, daemon=True)
            self.tray_thread.start()
            
        except Exception as e:
            print(f"Failed to initialize system tray: {e}")
    
    def create_tray_icon(self):
        size = 64
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        center = size // 2
        
        # Draw server tower for tray
        tower_width = 16
        tower_height = 40
        left = center - tower_width // 2
        top = center - tower_height // 2
        
        # Tower body
        draw.rectangle([left, top, left + tower_width, top + tower_height], 
                    fill=(76, 175, 80, 255), outline=(33, 150, 243, 255), width=2)
        
        # Server lights
        for i in range(4):
            light_y = top + 8 + i * 8
            draw.ellipse([left + 3, light_y, left + 7, light_y + 4], 
                        fill=(0, 212, 255, 255))
            draw.ellipse([left + tower_width - 7, light_y, left + tower_width - 3, light_y + 4], 
                        fill=(0, 212, 255, 255))
        
        return image
    
    def run_tray(self):
        if self.tray_icon:
            self.tray_icon.run()
    
    # ... (include remaining server methods from original code)
    
    def start_server(self):
        try:
            self.log_message("Starting time server...", "INFO")
            
            self.server = TimeServer(SERVER_PORT)
            self.server_thread = threading.Thread(target=self._server_worker)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            self.running = True
            self.start_time = datetime.now()
            
            self.status_indicator.config(text="● RUNNING", fg=self.colors['success'])
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            self.restart_button.config(state=tk.NORMAL)
            
            self.log_message(f"Server started successfully on port {SERVER_PORT}", "SUCCESS")
            
            if TRAY_AVAILABLE and self.show_tray_notifications:
                self.tray_icon.notify("Server Started", f"Time server running on port {SERVER_PORT}")
            
        except Exception as e:
            self.log_message(f"Failed to start server: {e}", "ERROR")
            messagebox.showerror("Server Error", f"Failed to start server: {str(e)}")
    
    def stop_server(self):
        try:
            self.log_message("Stopping server...", "INFO")
            
            self.running = False
            if self.server:
                self.server.stop_server()
            
            self.status_indicator.config(text="● STOPPED", fg=self.colors['error'])
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            self.restart_button.config(state=tk.DISABLED)
            
            self.start_time = None
            self.log_message("Server stopped successfully", "INFO")
            
        except Exception as e:
            self.log_message(f"Error stopping server: {e}", "ERROR")
    
    def restart_server(self):
        self.log_message("Restarting server...", "INFO")
        self.stop_server()
        self.root.after(1000, self.start_server)
    
    def _server_worker(self):
        try:
            self.server.start_server()
        except Exception as e:
            self.log_message(f"Server error: {e}", "ERROR")
            self.root.after(0, self._server_error_callback)
    
    def _server_error_callback(self):
        self.running = False
        self.status_indicator.config(text="● ERROR", fg=self.colors['error'])
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.restart_button.config(state=tk.DISABLED)
    
    def update_status_display(self):
        if self.running and self.start_time:
            uptime = datetime.now() - self.start_time
            hours, remainder = divmod(int(uptime.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)
            self.uptime_label.config(text=f"{hours:02d}:{minutes:02d}:{seconds:02d}")
        
        self.root.after(1000, self.update_status_display)
    
    def log_message(self, message, level="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {level}: {message}\\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
        try:
            self.logger.info(f"{level}: {message}")
        except:
            pass
    
    def clear_logs(self):
        self.log_text.delete(1.0, tk.END)
        self.log_message("Logs cleared", "INFO")
    
    def save_logs(self):
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".log",
                filetypes=[("Log files", "*.log"), ("Text files", "*.txt")],
                title="Save Server Logs"
            )
            
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.log_text.get(1.0, tk.END))
                self.log_message(f"Logs saved to {filename}", "INFO")
        except Exception as e:
            self.log_message(f"Error saving logs: {e}", "ERROR")
    
    def show_window(self, icon=None, item=None):
        try:
            self.root.after(0, self._show_window_main_thread)
        except:
            pass
    
    def _show_window_main_thread(self):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
    
    def hide_window(self):
        self.root.withdraw()
    
    def minimize_to_tray_now(self):
        if TRAY_AVAILABLE:
            self.hide_window()
            if self.show_tray_notifications:
                self.tray_icon.notify("Minimized to Tray", "Server running in background")
    
    def on_minimize(self, event):
        if event.widget == self.root and self.minimize_to_tray and TRAY_AVAILABLE:
            self.root.after(100, self.hide_window)
    
    def toggle_minimize_to_tray(self):
        self.minimize_to_tray = self.minimize_to_tray_var.get()
        self.log_message(f"Minimize to tray: {'Enabled' if self.minimize_to_tray else 'Disabled'}", "INFO")
    
    def toggle_notifications(self):
        self.show_tray_notifications = self.show_notifications_var.get()
        self.log_message(f"Tray notifications: {'Enabled' if self.show_tray_notifications else 'Disabled'}", "INFO")
    
    def start_server_from_tray(self, icon=None, item=None):
        self.root.after(0, self.start_server)
    
    def stop_server_from_tray(self, icon=None, item=None):
        self.root.after(0, self.stop_server)
    
    def restart_server_from_tray(self, icon=None, item=None):
        self.root.after(0, self.restart_server)
    
    def quit_application(self, icon=None, item=None):
        try:
            if self.running:
                self.stop_server()
                time.sleep(0.5)
            
            if self.tray_icon:
                self.tray_icon.stop()
            
            self.root.after(0, self.root.destroy)
        except:
            os._exit(0)
    
    def setup_signal_handlers(self):
        def signal_handler(signum, frame):
            self.log_message(f"Received signal {signum}, shutting down...", "INFO")
            self.quit_application()
        
        try:
            signal.signal(signal.SIGINT, signal_handler)
            signal.signal(signal.SIGTERM, signal_handler)
        except:
            pass
    
    def on_closing(self):
        if self.minimize_to_tray and TRAY_AVAILABLE:
            self.hide_window()
            if not hasattr(self, '_shown_tray_message'):
                if self.show_tray_notifications:
                    self.tray_icon.notify("Minimized to Tray", "Server running in background")
                self._shown_tray_message = True
        else:
            if self.running:
                if messagebox.askyesno("Quit", "Server is running. Stop server and quit?"):
                    self.quit_application()
            else:
                self.quit_application()

def main():
    root = tk.Tk()
    app = ServerLauncherGUI(root)
    
    try:
        root.mainloop()
    except KeyboardInterrupt:
        if app.running:
            app.stop_server()
        if hasattr(app, 'tray_icon') and app.tray_icon:
            app.tray_icon.stop()

if __name__ == "__main__":
    main()
'''
            
                launcher_path = os.path.join(install_dir, "server_launcher.py")
                with open(launcher_path, 'w', encoding='utf-8') as f:
                    f.write(launcher_content)
                
                if platform.system() != "Windows":
                    os.chmod(launcher_path, 0o755)
                
                self.log_message("Created GUI server launcher with enhanced icon support")
                
            except Exception as e:
                self.log_message(f"Failed to create GUI server launcher: {e}")
                raise

            
            
    def create_server_config(self, install_dir):
            """Create server-specific configuration file"""
            try:
                config_content = {
                    "server_mode": True,
                    "installation_type": "server",
                    "installation_date": datetime.datetime.now().isoformat(),
                    "installation_path": install_dir,
                    "server_settings": {
                        "port": 50908,
                        "bind_address": "0.0.0.0",
                        "max_connections": 10,
                        "timeout": 30,
                        "log_level": "INFO"
                    },
                    "features": {
                        "gui": True,
                        "system_tray": True,
                        "network_scanner": False,
                        "auto_start": self.gui.auto_start.get()
                    }
                }
                
                config_path = os.path.join(install_dir, "server_config.json")
                with open(config_path, 'w', encoding='utf-8') as f:
                    json.dump(config_content, f, indent=2)
                
                self.log_message("Created server configuration file")
                
            except Exception as e:
                self.log_message(f"Failed to create server config: {e}")

    def create_server_startup_scripts(self, install_dir):
            """Create platform-specific startup scripts"""
            try:
                if platform.system() == "Windows":
                    # Windows batch script
                    batch_content = f'''@echo off
    echo Starting Remote Time/Date Setter Pro Server...
    cd /d "{install_dir}"
    python server_launcher.py
    if errorlevel 1 (
        echo Failed to start server
        pause
    )
    '''
                    batch_path = os.path.join(install_dir, "start_server.bat")
                    with open(batch_path, 'w', encoding='utf-8') as f:
                        f.write(batch_content)
                    self.log_message("Created Windows startup script")
                else:
                    # Unix shell script
                    shell_content = f'''#!/bin/bash
    echo "Starting Remote Time/Date Setter Pro Server..."
    cd "{install_dir}"
    python3 server_launcher.py
    '''
                    script_path = os.path.join(install_dir, "start_server.sh")
                    with open(script_path, 'w', encoding='utf-8') as f:
                        f.write(shell_content)
                    os.chmod(script_path, 0o755)
                    self.log_message("Created Unix startup script")
                    
            except Exception as e:
                self.log_message(f"Failed to create startup scripts: {e}")

        # ... Include remaining methods from the original installer code ...
 
    def log_message(self, message):
        """Helper method to log messages"""
        log_entry = f"[INFO] {message}\n"
        if hasattr(self, 'log_text'):
            self.gui.root.after(0, lambda: self.gui.log_text.insert('end', log_entry))
            self.gui.root.after(0, lambda: self.gui.log_text.see('end'))
