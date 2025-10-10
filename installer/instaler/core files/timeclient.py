from config import SERVER_PORT
from gui_components import client_tab
import socket
import json

class TimeClient:
    """Client component to connect to a remote PC and set its time"""
    
    def __init__(self, host, port=SERVER_PORT):
        self.host = host
        self.port = port
    
    def send_time_update(self, datetime_obj):
        """Send time update to the remote server"""
        try:
            # Create socket connection
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.settimeout(10)  # 10 second timeout
            client_socket.connect((self.host, self.port))
            
            # Prepare request
            request = {
                'action': 'set_time',
                'datetime': datetime_obj.isoformat()
            }
            
            # Send request
            client_socket.send(json.dumps(request).encode('utf-8'))
            
            # Receive response
            response_data = client_socket.recv(1024).decode('utf-8')
            response = json.loads(response_data)
            
            client_socket.close()
            return response
            
        except socket.timeout:
            return {'status': 'error', 'message': 'Connection timeout'}
        except socket.error as e:
            return {'status': 'error', 'message': f'Connection error: {e}'}
        except Exception as e:
            return {'status': 'error', 'message': str(e)}