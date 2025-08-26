#!/usr/bin/env python3
"""
Remote Time/Date Setter Pro - Server Only Launcher
Lightweight server launcher for minimal installations
"""

import sys
import os
import signal
import threading
import time
import logging
from datetime import datetime

# Add current directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

try:
    from timeserver import TimeServer
    from config import SERVER_PORT
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Please ensure all required files are in the same directory as this script.")
    sys.exit(1)

class ServerLauncher:
    """Server-only launcher with enhanced features"""
    
    def __init__(self):
        self.server = None
        self.running = False
        self.setup_logging()
        self.setup_signal_handlers()
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_dir = os.path.join(current_dir, "logs")
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, "server.log")
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        self.logger = logging.getLogger(__name__)
    
    def setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown"""
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, shutting down...")
            self.stop_server()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def start_server(self):
        """Start the time server"""
        try:
            self.logger.info("Starting Remote Time/Date Setter Pro Server...")
            self.logger.info(f"Server will listen on port {SERVER_PORT}")
            
            self.server = TimeServer(SERVER_PORT)
            self.running = True
            
            # Start server in a separate thread
            server_thread = threading.Thread(target=self.server.start_server)
            server_thread.daemon = True
            server_thread.start()
            
            self.logger.info("Server started successfully")
            
            # Keep main thread alive
            while self.running:
                time.sleep(1)
                
        except Exception as e:
            self.logger.error(f"Failed to start server: {e}")
            return False
        
        return True
    
    def stop_server(self):
        """Stop the time server"""
        if self.server:
            self.logger.info("Stopping server...")
            self.server.stop_server()
            self.running = False
            self.logger.info("Server stopped")
    
    def show_status(self):
        """Show server status"""
        if self.server and self.running:
            print(f"✅ Server is running on port {SERVER_PORT}")
            print(f"📅 Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"📊 Log file: {os.path.join(current_dir, 'logs', 'server.log')}")
        else:
            print("❌ Server is not running")
    
    def show_help(self):
        """Show help information"""
        help_text = """
Remote Time/Date Setter Pro - Server Only Mode

Usage:
    python server_launcher.py [options]

Options:
    --help, -h      Show this help message
    --status, -s    Show server status
    --port PORT     Use custom port (default: from config.py)
    --daemon, -d    Run as daemon (background process)
    --stop          Stop running server
    --version, -v   Show version information

Examples:
    python server_launcher.py                    # Start server
    python server_launcher.py --status           # Check status
    python server_launcher.py --port 8080        # Use custom port
    python server_launcher.py --daemon           # Run in background

The server will listen for incoming time synchronization requests from
Remote Time/Date Setter Pro clients on the network.

For full GUI application, use main.py instead.
"""
        print(help_text)
    
    def show_version(self):
        """Show version information"""
        print("Remote Time/Date Setter Pro - Server Only")
        print("Version: 1.0.0")
        print("Python:", sys.version)
        print("Platform:", sys.platform)
    
    def run_as_daemon(self):
        """Run server as daemon (Unix-like systems only)"""
        if sys.platform == "win32":
            self.logger.error("Daemon mode not supported on Windows")
            return False
        
        try:
            # Fork process
            pid = os.fork()
            if pid > 0:
                # Parent process
                print(f"Server started as daemon with PID: {pid}")
                return True
            
            # Child process
            os.setsid()
            os.umask(0)
            
            # Redirect standard streams
            sys.stdout.flush()
            sys.stderr.flush()
            
            # Start server
            self.start_server()
            
        except OSError as e:
            self.logger.error(f"Failed to create daemon: {e}")
            return False
        
        return True
    
    def stop_running_server(self):
        """Stop a running server instance"""
        # This is a placeholder - in a real implementation,
        # you might use PID files or other IPC mechanisms
        print("Stop functionality not yet implemented")
        print("Use Ctrl+C to stop the server if running in foreground")

def main():
    """Main function"""
    launcher = ServerLauncher()
    
    # Parse command line arguments
    args = sys.argv[1:]
    
    if not args:
        # Default: start server
        launcher.start_server()
        return
    
    # Handle command line options
    i = 0
    while i < len(args):
        arg = args[i]
        
        if arg in ['--help', '-h']:
            launcher.show_help()
            return
        
        elif arg in ['--status', '-s']:
            launcher.show_status()
            return
        
        elif arg == '--port':
            if i + 1 < len(args):
                try:
                    port = int(args[i + 1])
                    # Update SERVER_PORT (this is a bit hacky but works)
                    import config
                    config.SERVER_PORT = port
                    print(f"Using custom port: {port}")
                    i += 1
                except ValueError:
                    print("Error: Invalid port number")
                    return
            else:
                print("Error: --port requires a port number")
                return
        
        elif arg in ['--daemon', '-d']:
            if launcher.run_as_daemon():
                return
            else:
                sys.exit(1)
        
        elif arg == '--stop':
            launcher.stop_running_server()
            return
        
        elif arg in ['--version', '-v']:
            launcher.show_version()
            return
        
        else:
            print(f"Unknown option: {arg}")
            print("Use --help for usage information")
            return
        
        i += 1
    
    # If we get here, start the server
    launcher.start_server()

if __name__ == "__main__":
    main()
