# gui_components/__init__.py
"""
GUI Components Package for Remote Time/Date Setter Pro

This package contains modular GUI components organized as mixins for better
code organization and maintainability.
"""

# Import all mixins for easy access
from .ui_setup import UISetupMixin
from .client_tab import ClientTabMixin
from .ntp_tab import NTPTabMixin
from .scanner_tab import ScannerTabMixin
from .server_tab import ServerTabMixin
from .copyright_tab import CopyrightTabMixin
from .event_handlers import EventHandlersMixin
from .utils import UtilsMixin
#from .system_tray import SystemTrayMixin
from .taskbar_system import TaskbarAndTrayIconManager

# Version information
__version__ = "1.0.0"
__author__ = "Remote Time Setter Pro Team"

# Export all mixins
__all__ = [
    'UISetupMixin',
    'ClientTabMixin',
    'NTPTabMixin',
    'ScannerTabMixin',
    'ServerTabMixin',
    'CopyrightTabMixin',
    'EventHandlersMixin',
    'UtilsMixin',
    'SystemTrayMixin',
    'TaskbarAndTrayIconManager'
]

# Package-level constants
GUI_COMPONENTS_VERSION = "1.0.0"
SUPPORTED_PLATFORMS = ["Windows", "Linux", "macOS"]

# Feature flags
FEATURES = {
    'system_tray': True,
    'modern_styling': True,
    'network_scanning': True,
    'ntp_sync': True,
    'server_mode': True
}

def get_version():
    """Return the version of the GUI components package."""
    return __version__

def get_supported_platforms():
    """Return list of supported platforms."""
    return SUPPORTED_PLATFORMS.copy()

def get_available_features():
    """Return dictionary of available features."""
    return FEATURES.copy()

def check_dependencies():
    """Check if all optional dependencies are available."""
    dependencies = {
        'pystray': False,
        'PIL': False,
        'tkinter': False
    }
    
    try:
        import pystray
        dependencies['pystray'] = True
    except ImportError:
        pass
    
    try:
        from PIL import Image, ImageTk
        dependencies['PIL'] = True
    except ImportError:
        pass
    
    try:
        import tkinter
        dependencies['tkinter'] = True
    except ImportError:
        pass
    
    return dependencies

# Initialize module-level variables
_dependencies_checked = False
_available_dependencies = {}

def get_dependencies():
    """Get cached dependency check results."""
    global _dependencies_checked, _available_dependencies
    
    if not _dependencies_checked:
        _available_dependencies = check_dependencies()
        _dependencies_checked = True
    
    return _available_dependencies.copy()