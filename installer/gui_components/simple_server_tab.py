# gui_components/simple_server_tab.py
import tkinter as tk
from tkinter import ttk
import threading
from config import SERVER_PORT
from timeserver import TimeServer

class SimpleServerTabMixin:
    """Simple Server Tab - Only runs the time server"""
    
    def setup_simple_server_ui(self):
        """Setup a simplified server-only UI"""
        # Configure grid weights for responsive layout
        self.simple_server_tab.grid_rowconfigure(0, weight=1)
        self.simple_server_tab.grid_columnconfigure(0, weight=1)
        
        # Main container
        main_frame = self.create_card_frame(self.simple_server_tab)
        main_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        # Configure main frame grid
        main_frame.grid_rowconfigure(2, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="🖥️ Time Server",
            font=self.fonts['heading'],
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_primary']
        )
        title_label.grid(row=0, column=0, pady=(0, 15))
        
        # Server status section
        status_frame = tk.Frame(main_frame, bg=self.colors['bg_secondary'])
        status_frame.grid(row=1, column=0, sticky="ew", pady=(0, 20))
        status_frame.grid_columnconfigure(1, weight=1)
        
        # Status indicator
        self.simple_server_status_indicator = tk.Label(
            status_frame,
            text="⚫",
            font=('Arial', 16),
            bg=self.colors['bg_secondary'],
            fg=self.colors['error']
        )
        self.simple_server_status_indicator.grid(row=0, column=0, padx=(0, 10))
        
        # Status text
        self.simple_server_status_label = tk.Label(
            status_frame,
            text="Server Stopped",
            font=self.fonts['body'],
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_primary']
        )
        self.simple_server_status_label.grid(row=0, column=1, sticky="w")
        
        # Port info
        port_label = tk.Label(
            status_frame,
            text=f"Port: {SERVER_PORT}",
            font=self.fonts['small'],
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_secondary']
        )
        port_label.grid(row=1, column=1, sticky="w", pady=(2, 0))
        
        # Control button
        self.simple_server_button = self.create_modern_button(
            main_frame,
            text="▶️ Start Server",
            command=self.toggle_simple_server,
            bg_color=self.colors['success'],
            width=200
        )
        self.simple_server_button.grid(row=2, column=0, pady=20)
        
        # Info section
        info_frame = tk.Frame(main_frame, bg=self.colors['bg_secondary'])
        info_frame.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        
        info_text = tk.Label(
            info_frame,
            text="💡 Start the server to allow other devices on your network\n"
                 "to connect and synchronize their time with this computer.\n\n"
                 "Other devices can connect using your IP address and\n"
                 f"port {SERVER_PORT}.",
            font=self.fonts['small'],
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_secondary'],
            justify=tk.CENTER
        )
        info_text.grid(row=0, column=0, pady=10)
    
    def toggle_simple_server(self):
        """Start or stop the server (simplified version)"""
        if not hasattr(self, 'simple_server') or not self.simple_server or not self.simple_server.running:
            # Start server
            self.simple_server = TimeServer()
            self.simple_server_thread = threading.Thread(target=self.simple_server.start_server)
            self.simple_server_thread.daemon = True
            self.simple_server_thread.start()
            
            # Update UI
            self.simple_server_status_indicator.config(fg=self.colors['success'])
            self.simple_server_status_label.config(text="Server Running")
            self.simple_server_button.config(
                text="⏹️ Stop Server",
                bg=self.colors['error']
            )
            
            # Update status bar if it exists
            if hasattr(self, 'update_status'):
                self.update_status("Time server started successfully")
        else:
            # Stop server
            self.simple_server.stop_server()
            
            # Update UI
            self.simple_server_status_indicator.config(fg=self.colors['error'])
            self.simple_server_status_label.config(text="Server Stopped")
            self.simple_server_button.config(
                text="▶️ Start Server",
                bg=self.colors['success']
            )
            
            # Update status bar if it exists
            if hasattr(self, 'update_status'):
                self.update_status("Time server stopped")
