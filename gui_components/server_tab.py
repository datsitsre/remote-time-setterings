# gui_components/server_tab.py - Server tab UI methods (Pack Only)

from tkinter import Frame, Label, W, FLAT, X, LEFT
from config import SERVER_PORT

class ServerTabMixin:
    """Mixin for server tab UI methods"""
    
    def setup_server_ui(self):
        """Setup the server UI using pack only"""
        # Main container
        container = Frame(self.server_tab, bg=self.colors['bg_secondary'])
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Server status card
        status_card = self.create_card_frame(container, "Server Status")
        status_card.pack(fill='x', pady=(0, 15))
        
        status_content = Frame(status_card, bg=self.colors['bg_secondary'])
        status_content.pack(fill="x", padx=15, pady=15)
        
        # Status indicator
        status_frame = Frame(status_content, bg=self.colors['bg_secondary'])
        status_frame.pack()
        
        self.server_status_indicator = Label(status_frame, text="●",
                                           font=('Arial', 24),
                                           bg=self.colors['bg_secondary'],
                                           fg=self.colors['error'])
        self.server_status_indicator.pack(side=LEFT, padx=(0, 10))
        
        self.server_status_label = Label(status_frame, text="Server Stopped",
                                       font=self.fonts['heading'],
                                       bg=self.colors['bg_secondary'],
                                       fg=self.colors['text_primary'])
        self.server_status_label.pack(side=LEFT)
        
        # Server control button
        control_frame = Frame(status_content, bg=self.colors['bg_secondary'])
        control_frame.pack(pady=(15, 0))
        
        self.server_button = self.create_modern_button(control_frame, "▶️ Start Server",
                                                      self.toggle_server, width=20)
        self.server_button.pack()
        
        # Server info card
        info_card = self.create_card_frame(container, "Server Information")
        info_card.pack(fill='x', pady=(0, 15))
        
        info_content = Frame(info_card, bg=self.colors['bg_secondary'])
        info_content.pack(fill="x", padx=15, pady=15)
        
        info_items = [
            ("Port", f"{SERVER_PORT}"),
            ("Protocol", "TCP/IP"),
            ("Status", "Waiting for connections"),
            ("Firewall", "Ensure port is allowed")
        ]
        
        for label, value in info_items:
            info_row = Frame(info_content, bg=self.colors['bg_secondary'])
            info_row.pack(fill="x", pady=2)
            
            Label(info_row, text=f"{label}:", font=self.fonts['body'],
                  bg=self.colors['bg_secondary'],
                  fg=self.colors['text_secondary'],
                  width=10, anchor="w").pack(side=LEFT)
            
            Label(info_row, text=value, font=self.fonts['body'],
                  bg=self.colors['bg_secondary'],
                  fg=self.colors['text_primary']).pack(side=LEFT)
        
        # Instructions box
        instructions_frame = Frame(info_content, bg='#BBDEFB', relief="solid", bd=1)
        instructions_frame.pack(fill="x", pady=(15, 0))
        
        inst_content = Frame(instructions_frame, bg='#BBDEFB')
        inst_content.pack(padx=15, pady=15)
        
        Label(inst_content, text="⚠️ Important Notes:",
              font=self.fonts['subheading'], bg='#BBDEFB',
              fg=self.colors['warning']).pack(anchor=W)
        
        notes = [
            "• Run as Administrator on Windows",
            "• Ensure firewall allows connections",
            "• Keep server running on target PC"
        ]
        
        for note in notes:
            Label(inst_content, text=note, font=self.fonts['small'],
                  bg='#BBDEFB',
                  fg=self.colors['text_secondary']).pack(anchor=W, pady=1)