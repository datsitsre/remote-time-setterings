# gui_components/scanner_tab.py - Network scanner tab methods (Pack Only)

from tkinter import Frame, Label, ttk, BOTH, X, Y, LEFT, RIGHT, VERTICAL, NO

class ScannerTabMixin:
    """Mixin for network scanner tab UI methods"""
    
    def setup_scanner_ui(self):
        """Setup the network scanner UI using pack only"""
        # Main container
        container = Frame(self.scanner_tab, bg=self.colors['bg_secondary'])
        container.pack(fill="both", expand=True, padx=12, pady=12)
        
        # Control panel
        control_card = self.create_card_frame(container, "Network Discovery")
        control_card.pack(fill="x", pady=(0, 15))
        
        control_content = Frame(control_card, bg=self.colors['bg_secondary'])
        control_content.pack(fill="x", padx=15, pady=15)
        
        # Button and status row
        button_row = Frame(control_content, bg=self.colors['bg_secondary'])
        button_row.pack(fill="x")
        
        self.scan_button = self.create_modern_button(button_row, "🔍 Scan Network",
                                                    self.start_network_scan, width=15)
        self.scan_button.pack(side=LEFT, padx=(0, 10))
        
        self.scan_status_label = Label(button_row, text="Ready to scan",
                                      font=self.fonts['body'],
                                      bg=self.colors['bg_secondary'],
                                      fg=self.colors['text_secondary'])
        self.scan_status_label.pack(side=LEFT, padx=(0, 10))
        
        # Progress bar
        self.scan_progress = ttk.Progressbar(button_row, mode='determinate',
                                           style='Modern.Horizontal.TProgressbar')
        self.scan_progress.pack(side=LEFT, fill="x", expand=True)
        
        # Results section
        results_card = self.create_card_frame(container, "Discovered Devices")
        results_card.pack(fill="both", expand=True)
        
        results_content = Frame(results_card, bg=self.colors['bg_secondary'])
        results_content.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Treeview frame
        tree_frame = Frame(results_content, bg=self.colors['bg_secondary'])
        tree_frame.pack(fill="both", expand=True)
        
        # Create treeview with scrollbar
        columns = ('IP', 'Hostname', 'Status')
        self.scan_tree = ttk.Treeview(tree_frame, columns=columns,
                                     show='tree headings',
                                     style='Treeview')
        
        # Configure columns
        self.scan_tree.heading('#0', text='')
        self.scan_tree.column('#0', width=0, stretch=NO)
        self.scan_tree.heading('IP', text='IP Address')
        self.scan_tree.column('IP', width=120)
        self.scan_tree.heading('Hostname', text='Hostname')
        self.scan_tree.column('Hostname', width=200)
        self.scan_tree.heading('Status', text='Status')
        self.scan_tree.column('Status', width=200)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=VERTICAL,
                                 command=self.scan_tree.yview)
        self.scan_tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview and scrollbar
        self.scan_tree.pack(side=LEFT, fill="both", expand=True)
        scrollbar.pack(side=RIGHT, fill="y")
        
        # Action buttons
        action_frame = Frame(results_content, bg=self.colors['bg_secondary'])
        action_frame.pack(fill="x", pady=(10, 0))
        
        self.create_modern_button(action_frame, "⏰ Set Time on Selected",
                                 self.set_time_on_selected, width=20).pack(side=LEFT, padx=(0, 10))
        
        self.create_modern_button(action_frame, "🔄 Refresh Selected",
                                 self.refresh_selected, width=20).pack(side=LEFT)