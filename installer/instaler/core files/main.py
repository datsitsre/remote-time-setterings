from tkinter import *
import sys
from tkinter import messagebox, ttk
#from ntpclient import NTPClient
#from timeclient import TimeClient
from timeserver import TimeServer
from timesettergui import TimeSetterGUI
from ntptimesync import NTPTimeSync
from tkinter import PhotoImage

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
        # Run GUI
        root = Tk()
        app = TimeSetterGUI(root)
        root.mainloop()


if __name__ == "__main__":
    main()