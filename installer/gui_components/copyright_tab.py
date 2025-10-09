# gui_components/copyright_tab.py - Copyright/About tab methods (Pack Only)

from tkinter import Frame, Label, Canvas, BOTH, LEFT, CENTER
from tkinter import ttk
from config import SERVER_PORT

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

class CopyrightTabMixin:
    """Mixin for copyright/about tab UI methods"""
    
    def setup_copyright_ui(self):
        """Setup the copyright/about UI using pack only"""
        # Create scrollable frame
        canvas = Canvas(self.copyright_tab, bg=self.colors['bg_secondary'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.copyright_tab, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg=self.colors['bg_secondary'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Main container
        container = Frame(scrollable_frame, bg=self.colors['bg_secondary'])
        container.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        # Application header
        header_frame = Frame(container, bg=self.colors['bg_secondary'])
        header_frame.pack(pady=(0, 20))
        
        # App icon and title
        app_title_frame = Frame(header_frame, bg=self.colors['bg_secondary'])
        app_title_frame.pack()

        # Create image frame (you can replace this with an actual image) 
        image_frame = Frame(app_title_frame, bg=self.colors['bg_secondary'])
        image_frame.pack(side=LEFT, padx=(0, 15))
        
        
        # Clock emoji as icon
        Label(app_title_frame, text="⏰", font=('Arial', 48),
              bg=self.colors['bg_secondary'], fg=self.colors['accent']).pack(pady=(0, 10))

        # Create a custom image
        # Load image
        try:
            file_name =  r'D:\Hashcom\web_app_project\gui_network_test\images\logo.png'
            image = Image.open(file_name)
            image = image.resize((200, 200), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            image_label = Label(image_frame, image=photo, bg=self.colors['bg_secondary'])
            image_label.image = photo
            image_label.pack()
        except ImportError:
            pass
        except FileNotFoundError:
            print("file not found")    
              
        
        # Title and version
        Label(app_title_frame, text="Remote Time/Date Setter Pro",
              font=self.fonts['heading'], bg=self.colors['bg_secondary'],
              fg=self.colors['text_primary']).pack()
        
        Label(app_title_frame, text="Version 1.0.0",
              font=self.fonts['body'], bg=self.colors['bg_secondary'],
              fg=self.colors['text_secondary']).pack()
        
        # Copyright information card
        copyright_card = self.create_card_frame(container, "Copyright Information")
        copyright_card.pack(fill="x", pady=(0, 15))
        
        copyright_content = Frame(copyright_card, bg=self.colors['bg_secondary'])
        copyright_content.pack(fill="x", padx=15, pady=15)
        
        copyright_text = """© 2024 Hashcom Ghana Limited. All rights reserved.

This software is proprietary and confidential. Unauthorized copying, modification, 
distribution, or use of this software, in whole or in part, is strictly prohibited."""
        
        Label(copyright_content, text=copyright_text, font=self.fonts['body'],
              bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
              justify=LEFT, wraplength=500).pack()
        
        # Credits card
        credits_card = self.create_card_frame(container, "Credits & Acknowledgments")
        credits_card.pack(fill="x", pady=(0, 15))
        
        credits_content = Frame(credits_card, bg=self.colors['bg_secondary'])
        credits_content.pack(fill="x", padx=15, pady=15)
        
        credits_text = """Development Team:
• Lead Developer: Hashcom Development Team
• UI/UX Design: Hashcom Design Team
• Testing: Hashcom QA Team """
        
        Label(credits_content, text=credits_text, font=self.fonts['body'],
              bg=self.colors['bg_secondary'], fg=self.colors['text_primary'],
              justify=LEFT, wraplength=500).pack()
        
        # Technical information card
        tech_card = self.create_card_frame(container, "Technical Information")
        tech_card.pack(fill="x", pady=(0, 15))
        
        tech_content = Frame(tech_card, bg=self.colors['bg_secondary'])
        tech_content.pack(fill="x", padx=15, pady=15)
        
        tech_info = [
            ("Platform", "Cross-platform (Windows, Linux, macOS)"),
            ("Language", "Python 3.x"),
            ("GUI Framework", "Tkinter"),
            ("Protocol", "NTP (Network Time Protocol) RFC 5905"),
            ("Network", "TCP/IP Socket Communication"),
            ("Default Port", str(SERVER_PORT)),
        ]
        
        for label, value in tech_info:
            info_row = Frame(tech_content, bg=self.colors['bg_secondary'])
            info_row.pack(fill="x", pady=2)
            
            Label(info_row, text=f"{label}:", font=self.fonts['body'],
                  bg=self.colors['bg_secondary'], fg=self.colors['text_secondary'],
                  width=15, anchor="w").pack(side=LEFT)
            
            Label(info_row, text=value, font=self.fonts['body'],
                  bg=self.colors['bg_secondary'], fg=self.colors['text_primary']).pack(side=LEFT)
        
        # Disclaimer
        disclaimer_frame = Frame(container, bg=self.colors['bg_secondary'])
        disclaimer_frame.pack(pady=(20, 0))
        
        disclaimer_text = "⚠️ Disclaimer: This software modifies system time. Use with appropriate permissions and caution."
        Label(disclaimer_frame, text=disclaimer_text,
              font=self.fonts['small'], bg=self.colors['bg_secondary'],
              fg=self.colors['warning'], wraplength=500, justify=CENTER).pack()