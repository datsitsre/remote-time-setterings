# gui_components/ui_setup.py - UI Setup and styling methods

from tkinter import ttk, Frame, Label, PhotoImage
import tkinter as tk
import os
import sys
import math

try:
    import pystray
    from PIL import Image, ImageDraw, ImageTk
    PIL_AVAILABLE = True
    PYSTRAY_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    PYSTRAY_AVAILABLE = False

class UISetupMixin:
    """Mixin for UI setup and styling methods"""

    def set_window_icon(self):
        """Set the window icon for the application"""
        try:
            # First, try to load an external .ico file
            icon_path = 'icon.ico'
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
                return
            
            # If no .ico file, try to load a PNG and convert it
            png_path = 'icon.png'
            if os.path.exists(png_path) and PIL_AVAILABLE:
                img = Image.open(png_path)
                # Resize to standard icon size
                img = img.resize((32, 32), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.root.iconphoto(True, photo)
                return
            
            # If no external icon files, create a programmatic icon
            self.create_default_icon()
            
        except Exception as e:
            print(f"Error setting icon: {e}")
            # Fall back to creating default icon
            self.create_default_icon()
    
    def create_default_icon(self):
        """Create a default clock icon programmatically"""
        try:
            # Create a small clock icon using PhotoImage
            icon = PhotoImage(width=32, height=32)
            
            # Define colors
            bg_color = "#2563eb"  # Accent color
            fg_color = "#ffffff"  # White
            
            # Draw clock circle (filled)
            for y in range(32):
                for x in range(32):
                    # Calculate distance from center
                    dx = x - 16
                    dy = y - 16
                    distance = (dx * dx + dy * dy) ** 0.5
                    
                    # Draw filled circle
                    if distance <= 14:
                        icon.put(bg_color, to=(x, y))
                    # Draw white border
                    elif distance <= 15 and distance > 13:
                        icon.put(fg_color, to=(x, y))
            
            # Draw clock hands
            # Hour hand (shorter, pointing to 10)
            for i in range(8):
                x = 16 - i // 2
                y = 16 - i
                if 0 <= x < 32 and 0 <= y < 32:
                    icon.put(fg_color, to=(x, y))
                    icon.put(fg_color, to=(x+1, y))
            
            # Minute hand (longer, pointing to 2)
            for i in range(10):
                x = 16 + i
                y = 16 - i // 2
                if 0 <= x < 32 and 0 <= y < 32:
                    icon.put(fg_color, to=(x, y))
                    icon.put(fg_color, to=(x, y+1))
            
            # Center dot
            for dx in range(-1, 2):
                for dy in range(-1, 2):
                    icon.put(fg_color, to=(16+dx, 16+dy))
            
            # Set the icon
            self.root.iconphoto(True, icon)
            
        except Exception as e:
            print(f"Error creating default icon: {e}")
    
    def on_window_resize(self, event):
        """Handle window resize events"""
        # Adjust font sizes based on window size
        width = self.root.winfo_width()
        if width < 700:
            self.fonts['title'].configure(size=16)
            self.fonts['heading'].configure(size=10)
        else:
            self.fonts['title'].configure(size=18)
            self.fonts['heading'].configure(size=11)
    
    def setup_styles(self):
        """Configure ttk styles for modern appearance"""
        style = ttk.Style()
        
        # Configure notebook style for light theme
        style.configure('Modern.TNotebook', 
                       background=self.colors['bg_primary'],
                       borderwidth=0)
        style.configure('Modern.TNotebook.Tab',
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['text_primary'],
                       padding=[20, 10],
                       borderwidth=0)
        style.map('Modern.TNotebook.Tab',
                 background=[('selected', self.colors['accent']),
                           ('!selected', self.colors['bg_secondary'])],
                 foreground=[('selected', "#030303"),  # White text on selected tab
                           ('!selected', self.colors['text_primary'])])
        
        # Configure button styles
        style.configure('Modern.TButton',
                       background=self.colors['accent'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       padding=[15, 8])
        style.map('Modern.TButton',
                 background=[('active', self.colors['accent_hover'])])
        
        # Configure entry style
        style.configure('Modern.TEntry',
                       fieldbackground=self.colors['accent'],
                       borderwidth=1,
                       relief='solid')
        
        # Configure progress bar
        style.configure('Modern.Horizontal.TProgressbar',
                       background=self.colors['accent'],
                       borderwidth=0,
                       lightcolor=self.colors['accent'],
                       darkcolor=self.colors['accent'])
        
        # Configure Treeview for light theme
        style.configure('Treeview',
                       background='white',
                       foreground=self.colors['text_primary'],
                       fieldbackground='white')
        style.configure('Treeview.Heading',
                       background=self.colors['bg_secondary'],
                       foreground=self.colors['text_primary'])

    def create_status_bar(self, parent):
        """Create the status bar with dark theme"""
        # Status bar container
        status_frame = tk.Frame(parent, bg="#000000", height=25)
        status_frame.grid(row=1, column=0, sticky="ew", pady=(0, 0))
        status_frame.grid_propagate(False)
        
        # Create and store status label
        self.status_label = tk.Label(status_frame, text="Ready", 
                                   bg="#B3C5E7", fg="#0e0e0f",
                                   font=self.fonts['small'], anchor='w', padx=10)
        self.status_label.pack(side='left', fill='both', expand=True)
        
        # Global status on the right (if needed)
       # self.global_status_label = tk.Label(status_frame, text="", 
       #                                   bg="#BBC0B9", fg="#a52222",
       #                                   font=self.fonts['small'], anchor='e', padx=10)
       # self.global_status_label.pack(side='right')