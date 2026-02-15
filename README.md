# Remote Time/Date Setter Pro

A comprehensive GUI application for remote time and date synchronization across network computers, featuring NTP synchronization, network scanning, and both client-server time setting capabilities.

## Features

- **Time Setting Client**: Set time on remote computers via network connection
- **NTP Synchronization**: Sync system time with NTP servers
- **Network Scanner**: Discover available time servers on your network
- **Server Mode**: Turn your computer into a time server for other machines
- **System Tray Integration**: Minimize to system tray for background operation
- **Dark Theme UI**: Modern dark-themed interface for comfortable usage

## Prerequisites

- Python 3.8 or higher
- Windows/Linux/macOS operating system
- Network connectivity for remote operations

## Installation

1. Clone the repository or download the project files:
```bash
git clone https://github.com/HashcomGhana/dtc-time-sync.git 
cd remote-time-setter-pro
python3 installer/installer.py
```

3. Install required dependencies:
```bash
pip install -r requirements.txt
```

If `requirements.txt` is not available, install these packages:
```bash
pip install pystray pillow
```

## Project Structure

```
project_root/
│
├── main.py                    # Main entry point
├── timesettergui.py          # Main GUI class
├── config.py                 # Configuration (SERVER_PORT)
├── networkscanner.py         # Network scanner module
├── timeserver.py             # Time server module
├── timeclient.py             # Time client module
├── ntptimesync.py           # NTP synchronization module
├── ntpclient.py             # NTP client module
├── getremote.py             # Remote time getter
└── installer/               # Installer Folder
    ├── __init__.py          # Package initializer
    ├── getremote.py     
    ├── ntpclient.py     
    ├── networkscannerpy     # Network scanner
    ├── timeclient.py        # Server mode tab UI
    ├── timeserver.py     # About/Copyright tab UI
    ├── timesettergui.py    # Event handler methods
    └── instaler/          # GUI components package
    └── core/              # Core installation files
    └── gui_test/              # Core installation files
    └── utils/              # Core installation files
    └── gui_components/          # GUI components package
         ├── __init__.py          # Package initializer
         ├── __init__.py          # Package initializer
         ├── ui_setup.py          # UI setup and styling
         ├── client_tab.py        # Client tab UI
         ├── ntp_tab.py           # NTP tab UI
         ├── scanner_tab.py       # Network scanner tab UI
         ├── server_tab.py        # Server mode tab UI
         ├── copyright_tab.py     # About/Copyright tab UI
         ├── event_handlers.py    # Event handler methods
         ├── utils.py             # Utility methods
         └── system_tray.py       # System tray functionality
```

## Usage

### Running the Application

Execute the main script:
```bash
python main.py
```

### Features Overview

#### 1. Time Setting Client Tab
- Enter the IP address of a remote computer running the time server
- Click "Get Remote Time" to fetch the current time from the server
- Review the fetched time and click "Set System Time" to apply it

#### 2. NTP Synchronization Tab
- Select an NTP server from the dropdown or enter a custom server
- Click "Sync with NTP Server" to synchronize your system time
- View synchronization status and results

#### 3. Network Scanner Tab
- Click "Scan Network" to discover available time servers
- View discovered servers with their IP addresses and hostnames
- Double-click to copy an IP address for use in the client tab

#### 4. Server Mode Tab
- Click "Start Server" to enable time server functionality
- Your computer will listen on the configured port (default: 8123)
- Other computers can connect to fetch your system time

#### 5. System Tray
- Minimize the application to system tray
- Right-click the tray icon for quick access to features
- Exit the application from the tray menu

## Configuration

Edit `config.py` to modify default settings:

```python
SERVER_PORT = 50908  # Default port for time server
```

## Security Considerations

- The time server operates on your local network
- Ensure your firewall allows connections on the configured port
- Use this tool only on trusted networks
- Administrator privileges may be required to set system time

## Troubleshooting

### Common Issues

1. **"Permission Denied" when setting time**
   - Run the application with administrator privileges
   - On Windows: Right-click and "Run as Administrator"
   - On Linux/macOS: Use `sudo python main.py`

2. **Cannot connect to remote server**
   - Verify the remote computer has the server running
   - Check firewall settings on both computers
   - Ensure you're using the correct IP address and port

3. **NTP synchronization fails**
   - Check your internet connection
   - Try a different NTP server

## Development

The application uses a modular architecture with GUI components separated into mixins for better maintainability. Each tab's functionality is contained in its own module within the `gui_components` package.

### Key Technologies
- **tkinter**: GUI framework
- **ttk**: Themed widgets for modern UI
- **socket**: Network communication
- **threading**: Asynchronous operations
- **pystray**: System tray integration

## Contributing


## License

This project is licensed under the MIT License - see the LICENSE file for details.
The software is owned by Hashcom Ghana Limited

## Acknowledgments

- Built with Python and tkinter
- NTP protocol implementation for accurate time synchronization

## Support


**Version**: 1.0.0  
**Last Updated**: October 2025