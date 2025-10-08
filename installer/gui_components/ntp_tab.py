# gui_components/ntp_tab.py - NTP tab UI methods
# gui_components/ntp_tab.py - NTP tab UI methods (Pack Only)

from tkinter import Frame, Label, Entry, StringVar, BooleanVar, Spinbox, Checkbutton, FLAT, X, W, LEFT
from tkinter import ttk

class NTPTabMixin:
    """Mixin for NTP tab UI methods"""
    
    def setup_ntp_ui(self):
        """Setup the NTP sync UI with optimized spacing"""
        # Main container
        container = Frame(self.ntp_tab, bg=self.colors['bg_secondary'])
        container.pack(fill="both", expand=True, padx=12, pady=12)
        
        # Header
        header = Frame(container, bg=self.colors['bg_secondary'])
        header.pack(fill=X, pady=(0, 10))
        
        Label(header, text="🌐 Network Time Protocol Synchronization",
              font=self.fonts['heading'], bg=self.colors['bg_secondary'],
              fg=self.colors['text_primary']).pack()
        
        Label(header, text="Synchronize system time with atomic clock servers",
              font=self.fonts['small'], bg=self.colors['bg_secondary'],
              fg=self.colors['text_secondary']).pack()
        
        # NTP Server selection card
        server_card = self.create_card_frame(container, "NTP Server Configuration")
        server_card.pack(fill=X, pady=(0, 8))
        
        # Server content frame
        server_content = Frame(server_card, bg=self.colors['bg_secondary'])
        server_content.pack(fill=X, padx=8, pady=(2, 8))
        
        # Server selection row
        server_row = Frame(server_content, bg=self.colors['bg_secondary'])
        server_row.pack(fill=X, pady=(0, 8))
        
        Label(server_row, text="Select NTP Server:",
              font=self.fonts['body'], bg=self.colors['bg_secondary'],
              fg=self.colors['text_secondary']).pack(side=LEFT, padx=(0, 8))
        
        self.ntp_server_var = StringVar(value=self.ntp_client.ntp_servers[0])
        self.ntp_server_combo = ttk.Combobox(server_row,
                                            textvariable=self.ntp_server_var,
                                            state='readonly',
                                            font=self.fonts['body'],
                                            width=30)
        self.ntp_server_combo['values'] = self.ntp_client.ntp_servers
        self.ntp_server_combo.pack(side=LEFT, fill=X, expand=True)
        
        # Time display
        time_display_frame = Frame(server_content, bg=self.colors['bg_primary'])
        time_display_frame.pack(fill=X)
        time_display_frame.configure(relief=FLAT, bd=1,
                                   highlightbackground=self.colors['border'],
                                   highlightthickness=1)
        
        time_inner = Frame(time_display_frame, bg=self.colors['bg_primary'])
        time_inner.pack(padx=10, pady=8)
        
        Label(time_inner, text="Current NTP Time", font=self.fonts['small'],
              bg=self.colors['bg_primary'], fg=self.colors['text_secondary']).pack()
        
        self.ntp_time_label = Label(time_inner, text="Not Synchronized",
                                   font=self.fonts['heading'],
                                   bg=self.colors['bg_primary'],
                                   fg=self.colors['text_primary'])
        self.ntp_time_label.pack(pady=(2, 6))
        
        self.create_modern_button(time_inner, "🔄 Get NTP Time",
                                 self.fetch_ntp_time, width=20).pack()
        
        # Target synchronization card
        target_card = self.create_card_frame(container, "Target Synchronization")
        target_card.pack(fill=X, pady=(0, 8))
        
        # Target content frame
        target_content = Frame(target_card, bg=self.colors['bg_secondary'])
        target_content.pack(fill=X, padx=8, pady=(2, 8))
        
        # IP entry row
        ip_row = Frame(target_content, bg=self.colors['bg_secondary'])
        ip_row.pack(fill=X, pady=(0, 8))
        
        Label(ip_row, text="Target IP Address:",
              font=self.fonts['body'], bg=self.colors['bg_secondary'],
              fg=self.colors['text_secondary']).pack(side=LEFT, padx=(0, 8))
        
        self.ntp_ip_entry = Entry(ip_row, font=self.fonts['body'],
                                 bg='#ffffff', fg='#000000', insertbackground='black',
                                 relief='solid', bd=1)
        self.ntp_ip_entry.pack(side=LEFT, fill=X, expand=True)
        
        # Sync buttons
        sync_button_frame = Frame(target_content, bg=self.colors['bg_secondary'])
        sync_button_frame.pack()
        
        self.create_modern_button(sync_button_frame, "🖥️ Sync Target to NTP",
                                 self.target_frame_func, width=20).pack(side=LEFT, padx=(0, 6))
        
        self.create_modern_button(sync_button_frame, "💻 Sync Local PC to NTP",
                                 lambda: self.ntp_client.sync_local_time(),
                                 width=20).pack(side=LEFT)
        
        # Auto-sync card
        auto_sync_card = self.create_card_frame(container, "Automatic Synchronization")
        auto_sync_card.pack(fill=X)
        
        # Auto sync content
        auto_sync_content = Frame(auto_sync_card, bg=self.colors['bg_secondary'])
        auto_sync_content.pack(fill=X, padx=8, pady=(2, 8))
        
        self.auto_sync_var = BooleanVar(value=False)
        auto_check_frame = Frame(auto_sync_content, bg=self.colors['bg_secondary'])
        auto_check_frame.pack(fill=X)
        
        Checkbutton(auto_check_frame, text="Enable automatic synchronization every",
                   variable=self.auto_sync_var, font=self.fonts['body'],
                   bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                   activebackground=self.colors['bg_secondary'],
                   selectcolor=self.colors['bg_secondary'],
                   command=self.ntp_client.toggle_auto_sync).pack(side=LEFT)
        
        self.sync_interval = StringVar(value="60")
        Spinbox(auto_check_frame, from_=10, to=3600, width=6,
                textvariable=self.sync_interval, font=self.fonts['body'],
                bg='#1a1a1a', fg='white', insertbackground='white',
                relief='solid', bd=1).pack(side=LEFT, padx=4)
        
        Label(auto_check_frame, text="seconds", font=self.fonts['body'],
              bg=self.colors['bg_secondary'], fg=self.colors['text_secondary']).pack(side=LEFT)
