# gui_components/client_tab.py - Client tab UI methods

import tkinter as tk
from tkinter import ttk, Frame, Label, Entry, Button, StringVar, LabelFrame

# gui_components/client_tab.py - Client tab UI methods (Pure Grid)

import tkinter as tk
from tkinter import ttk, Frame, Label, Entry, Button, StringVar, LabelFrame

class ClientTabMixin:
    """Mixin for client tab UI setup using pure grid layout"""
    
    def setup_client_ui(self):
        """Setup the time setting client tab using grid geometry manager"""
        # Configure the client_tab to expand
        self.client_tab.grid_rowconfigure(0, weight=1)
        self.client_tab.grid_columnconfigure(0, weight=1)
        
        # Main container
        main_container = Frame(self.client_tab, bg=self.colors['bg_secondary'])
        main_container.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        # Configure main container for centering
        main_container.grid_columnconfigure(0, weight=1)
        
        # Content frame (centered)
        content_frame = Frame(main_container, bg=self.colors['bg_secondary'])
        content_frame.grid(row=0, column=0)
        
        # IP Address Section using LabelFrame
        ip_frame = LabelFrame(content_frame, text="Target PC", 
                             font=self.fonts['subheading'],
                             bg=self.colors['bg_secondary'],
                             fg=self.colors['text_primary'],
                             labelanchor='nw')
        ip_frame.grid(row=0, column=0, columnspan=2, pady=(0, 20), sticky="ew", padx=5)
        
        # IP input area
        ip_inner = Frame(ip_frame, bg=self.colors['bg_secondary'])
        ip_inner.grid(row=0, column=0, padx=20, pady=15)
        
        Label(ip_inner, text="IP Address:", font=self.fonts['body'],
              bg=self.colors['bg_secondary'], fg=self.colors['text_primary']).grid(row=0, column=0, padx=(0, 10))
        
        self.ip_entry = Entry(ip_inner, font=self.fonts['body'], width=20,
                            bg='#1a1a1a', fg='white', insertbackground='white',
                            relief='solid', bd=1)
        self.ip_entry.grid(row=0, column=1)
        self.ip_entry.insert(0, "192.168.1.100")
        
        # Date Selection using LabelFrame
        date_frame = LabelFrame(content_frame, text="Date Selection",
                               font=self.fonts['subheading'],
                               bg=self.colors['bg_secondary'],
                               fg=self.colors['text_primary'],
                               labelanchor='nw')
        date_frame.grid(row=1, column=0, padx=(5, 10), sticky="n")
        
        # Date fields container
        date_inner = Frame(date_frame, bg=self.colors['bg_secondary'])
        date_inner.grid(row=0, column=0, padx=20, pady=15)
        
        # Date fields
        date_fields = [
            ("Year:", 2000, 2100, None),
            ("Month:", 1, 12, "%02.0f"),
            ("Day:", 1, 31, "%02.0f")
        ]
        
        for i, (label, min_val, max_val, fmt) in enumerate(date_fields):
            Label(date_inner, text=label, font=self.fonts['body'],
                  bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                  width=8, anchor='e').grid(row=i, column=0, pady=5, sticky='e')
            
            var = StringVar()
            spin_config = {
                'from_': min_val,
                'to': max_val,
                'width': 8,
                'textvariable': var,
                'font': self.fonts['body']
            }
            if fmt:
                spin_config['format'] = fmt
                
            spin = ttk.Spinbox(date_inner, **spin_config)
            spin.grid(row=i, column=1, pady=5, padx=(5, 0))
            
            # Store variables
            if i == 0:
                self.year_var = var
            elif i == 1:
                self.month_var = var
            else:
                self.day_var = var
        
        # Time Selection using LabelFrame
        time_frame = LabelFrame(content_frame, text="Time Selection",
                               font=self.fonts['subheading'],
                               bg=self.colors['bg_secondary'],
                               fg=self.colors['text_primary'],
                               labelanchor='nw')
        time_frame.grid(row=1, column=1, padx=(10, 5), sticky="n")
        
        # Time fields container
        time_inner = Frame(time_frame, bg=self.colors['bg_secondary'])
        time_inner.grid(row=0, column=0, padx=20, pady=15)
        
        # Time fields
        time_fields = [
            ("Hour:", 0, 23),
            ("Minute:", 0, 59),
            ("Second:", 0, 59)
        ]
        
        for i, (label, min_val, max_val) in enumerate(time_fields):
            Label(time_inner, text=label, font=self.fonts['body'],
                  bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
                  width=8, anchor='e').grid(row=i, column=0, pady=5, sticky='e')
            
            var = StringVar()
            spin = ttk.Spinbox(time_inner, from_=min_val, to=max_val, width=8,
                              textvariable=var, font=self.fonts['body'],
                              format="%02.0f")
            spin.grid(row=i, column=1, pady=5, padx=(5, 0))
            
            # Store variables
            if i == 0:
                self.hour_var = var
            elif i == 1:
                self.minute_var = var
            else:
                self.second_var = var
        
        # Action buttons
        button_frame = Frame(content_frame, bg=self.colors['bg_secondary'])
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        current_btn = self.create_modern_button(
            button_frame, "📅 Use Current Time",
            self.use_current_time, width=18
        )
        current_btn.grid(row=0, column=0, padx=5)
        
        set_btn = self.create_modern_button(
            button_frame, "⏰ Set Remote Time",
            self.set_remote_time, width=18
        )
        set_btn.grid(row=0, column=1, padx=5)
        
        # Initialize with current time
        self.use_current_time()