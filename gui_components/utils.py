# gui_components/utils.py - Utility methods with dark theme

from tkinter import Frame, Label, Button

class UtilsMixin:
    """Mixin for utility methods"""
    
    def create_card_frame(self, parent, title=""):
        """Create a card-style frame with title for dark theme"""
        card = Frame(parent, bg=self.colors['bg_secondary'], 
                    relief='flat', borderwidth=1)
        card.configure(highlightbackground=self.colors['border'],
                      highlightcolor=self.colors['border'],
                      highlightthickness=1)
        
        if title:
            title_label = Label(card, text=title, font=self.fonts['subheading'],
                              bg=self.colors['bg_secondary'], 
                              fg=self.colors['text_primary'])
            title_label.pack(anchor='w', padx=10, pady=(10, 5))
        
        return card
    
    def create_modern_button(self, parent, text, command, width=None, height=None):
        """Create a modern styled button for dark theme"""
        btn = Button(parent, text=text, command=command,
                    font=self.fonts['button'],
                    bg=self.colors['accent'],
                    fg='white',
                    relief='flat',
                    cursor='hand2',
                    activebackground=self.colors['accent_hover'],
                    activeforeground='white',
                    bd=0,
                    highlightthickness=0)
        
        if width:
            btn.config(width=width)
        if height:
            btn.config(height=height)
        
        # Add hover effects
        def on_enter(e):
            btn.config(bg=self.colors['accent_hover'])
        
        def on_leave(e):
            btn.config(bg=self.colors['accent'])
        
        btn.bind('<Enter>', on_enter)
        btn.bind('<Leave>', on_leave)
        
        return btn