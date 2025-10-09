from tkinter import *
import sys
from tkinter import messagebox, ttk
#from ntpclient import NTPClient
#from timeclient import TimeClient
from timeserver import TimeServer
from timesettergui import TimeSetterGUI
from ntptimesync import NTPTimeSync
from tkinter import PhotoImage
import os

def set_dpi_awareness():
    """Enable DPI awareness on Windows for crisp display"""
    try:
        if sys.platform == 'win32':
            import ctypes
            # Tell Windows we're DPI aware
            ctypes.windll.shcore.SetProcessDpiAwareness(2)  # PROCESS_PER_MONITOR_DPI_AWARE
    except Exception as e:
        print(f"Could not set DPI awareness: {e}")

def ensure_icon_exists():
    """Ensure icon file exists before starting GUI"""
    script_dir = os.path.dirname(os.path.abspath(__file__))
    icon_ico = os.path.join(script_dir, "icon.ico")
    icon_png = os.path.join(script_dir, "icon.png")
    
    if not os.path.exists(icon_ico) and not os.path.exists(icon_png):
        print("⚠️ Icon files not found!")
        print("Creating default icons...")
        
        try:
            from PIL import Image, ImageDraw
            import math
            
            # Create simple clock icon
            def create_clock(size):
                img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
                draw = ImageDraw.Draw(img)
                padding = max(2, size // 16)
                center = size // 2
                
                # Clock circle
                draw.ellipse([padding, padding, size-padding, size-padding],
                            fill='#0958CE', outline='#1565C0', width=max(2, size//32))
                
                # Clock hands
                hour_length = size // 4
                hour_angle = math.radians(300)
                draw.line([center, center, 
                          center + hour_length * math.cos(hour_angle),
                          center + hour_length * math.sin(hour_angle)],
                         fill='white', width=max(2, size//16))
                
                minute_length = size // 3
                minute_angle = math.radians(60)
                draw.line([center, center,
                          center + minute_length * math.cos(minute_angle),
                          center + minute_length * math.sin(minute_angle)],
                         fill='white', width=max(1, size//24))
                
                # Center dot
                dot_size = max(2, size // 16)
                draw.ellipse([center-dot_size, center-dot_size, 
                             center+dot_size, center+dot_size], fill='white')
                return img
            
            # Create PNG
            base_icon = create_clock(256)
            base_icon.save(icon_png, 'PNG')
            print(f"✓ Created: {icon_png}")
            
            # Create ICO
            sizes = [(16,16), (32,32), (48,48), (64,64), (128,128), (256,256)]
            icons = [create_clock(s[0]) for s in sizes]
            icons[0].save(icon_ico, format='ICO', sizes=sizes, append_images=icons[1:])
            print(f"✓ Created: {icon_ico}")
            
        except ImportError:
            print("⚠️ PIL not available. Install with: pip install Pillow")
            return False
        except Exception as e:
            print(f"❌ Error creating icons: {e}")
            return False
    
    return True



def main():
    """Main function to run the application"""
    if len(sys.argv) > 1 and sys.argv[1] == '--server':
         # Run in server mode from command line
        print("Starting time server...")
        server = TimeServer()
        try:
            server.start_server()
        except KeyboardInterrupt:
            print("\nShutting down server...")
            server.stop_server()
    else:
        # Set DPI awareness before creating any windows
        set_dpi_awareness()

        # Ensure icon files exist
        ensure_icon_exists()


        # Run GUI
        root = Tk()

        # IMPORTANT: Withdraw window briefly to set icon before showing
        root.withdraw()

        # Create app (this will set the icon)
        app = TimeSetterGUI(root)

        # Now show the window with icon properly set
        root.deiconify()

        # Satrt main loop
        root.mainloop()


if __name__ == "__main__":
    main()