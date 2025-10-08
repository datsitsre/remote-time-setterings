# gui_components/imports.py - Centralized imports for GUI components

"""
This module centralizes all imports needed by GUI components to avoid circular imports
and ensure all modules are properly loaded.
"""

# Standard library imports
import datetime
import threading
import queue
import math
import random
from tkinter import *
from tkinter import ttk, messagebox

# Project imports - these will be imported when available
try:
    from config import SERVER_PORT
except ImportError:
    SERVER_PORT = 12345  # Default port if config not found

try:
    from timeserver import TimeServer
except ImportError:
    TimeServer = None
    
try:
    from timeclient import TimeClient
except ImportError:
    TimeClient = None
    
try:
    from networkscanner import NetworkScanner
except ImportError:
    NetworkScanner = None
    
try:
    from ntptimesync import NTPTimeSync
except ImportError:
    NTPTimeSync = None

# PIL/Pillow imports
try:
    from PIL import Image, ImageTk, ImageDraw
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    Image = None
    ImageTk = None
    ImageDraw = None