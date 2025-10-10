from config import SERVER_PORT
import socket
import threading
import json
import subprocess
import datetime
import platform

class TimeServer:
    """Server component that runs on the target PC to receive time updates"""
    
    def __init__(self, port=SERVER_PORT):
        self.port = port
        self.running = False
        self.server_socket = None
    
    def start_server(self):
        """Start the time server to listen for incoming connections"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind(('', self.port))
            self.server_socket.listen(5)
            self.running = True
            
            print(f"Time server started on port {self.port}")
            print("Waiting for connections...")
            
            while self.running:
                try:
                    client_socket, address = self.server_socket.accept()
                    print(f"Connection from {address}")
                    
                    # Handle client in a separate thread
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                except socket.error:
                    break
                    
        except Exception as e:
            print(f"Server error: {e}")
        finally:
            if self.server_socket:
                self.server_socket.close()
    
    def handle_client(self, client_socket, address):
        """Handle incoming client connections"""
        try:
            # Receive data
            data = client_socket.recv(1024).decode('utf-8')
            request = json.loads(data)
            
            if request.get('action') == 'set_time':
                datetime_str = request.get('datetime')
                success = self.set_system_time(datetime_str)
                
                response = {
                    'status': 'success' if success else 'error',
                    'message': 'Time updated successfully' if success else 'Failed to update time'
                }
            else:
                response = {
                    'status': 'error',
                    'message': 'Invalid action'
                }
            
            # Send response
            client_socket.send(json.dumps(response).encode('utf-8'))
            
        except Exception as e:
            error_response = {
                'status': 'error',
                'message': str(e)
            }
            client_socket.send(json.dumps(error_response).encode('utf-8'))
        finally:
            client_socket.close()
    
    def set_system_time(self, datetime_str):
        """Set the system time based on the platform"""
        try:
            dt = datetime.datetime.fromisoformat(datetime_str)
            system = platform.system()
            
            if system == 'Windows':
                # Windows command
                date_cmd = f'date {dt.strftime("%m/%d/%Y")}'
                time_cmd = f'time {dt.strftime("%H:%M:%S")}'
                
                subprocess.run(date_cmd, shell=True, check=True)
                subprocess.run(time_cmd, shell=True, check=True)
                
            elif system == 'Linux' or system == 'Darwin':  # Darwin is macOS
                # Linux/macOS command (requires sudo)
                datetime_format = dt.strftime('%Y-%m-%d %H:%M:%S')
                if system == 'Linux':
                    cmd = f'sudo date -s "{datetime_format}"'
                else:  # macOS
                    cmd = f'sudo date "{dt.strftime("%m%d%H%M%Y.%S")}"'
                
                subprocess.run(cmd, shell=True, check=True)
                
            return True
            
        except Exception as e:
            print(f"Error setting system time: {e}")
            return False
    
    def stop_server(self):
        """Stop the server"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
            print(f"Server stopped running")

