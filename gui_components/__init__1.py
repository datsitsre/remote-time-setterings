# gui_components/__init__.py - Package initializer

"""
GUI Components Package for Remote Time/Date Setter Pro

This package contains all UI components and methods organized into separate modules:
- ui_setup.py: UI setup and styling methods
- client_tab.py: Client tab UI methods
- ntp_tab.py: NTP synchronization tab methods
- scanner_tab.py: Network scanner tab methods
- server_tab.py: Server mode tab methods
- copyright_tab.py: Copyright/About tab methods
- event_handlers.py: Event handler methods
- utils.py: Utility methods and helper functions
"""

from .ui_setup import UISetupMixin
from .client_tab import ClientTabMixin
from .ntp_tab import NTPTabMixin
from .scanner_tab import ScannerTabMixin
from .server_tab import ServerTabMixin
from .copyright_tab import CopyrightTabMixin
from .event_handlers import EventHandlersMixin
from .utils import UtilsMixin
from .system_tray2 import SystemTrayMixin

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
]