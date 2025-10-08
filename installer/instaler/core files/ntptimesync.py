# ntptimesync.py - NTP Time Synchronization Module

from config import SERVER_PORT
import subprocess
import socket
import struct
import datetime
import platform

class NTPTimeSync:
    """
    NTP Time Synchronization Module
    Handles both local and remote time synchronization with NTP Servers
    """
    
    def __init__(self):
        self.ntp_servers = [
            'pool.ntp.org',
            'time.google.com',
            'time.cloudflare.com',
            'time.windows.com',
            'time.nist.gov',
            'time.apple.com'
        ]
        self.NTP_DELTA = 2208988800  # Difference between NTP epoch and Unix epoch
        self.last_ntp_time = None
        self.last_ntp_server = None
    
    def get_ntp_time(self, server=None):
        """
        Get time from NTP server
        Returns:
            dict with:
            - 'timestamp': Unix timestamp (float)
            - 'datetime': datetime object
            - 'formatted': formatted string
            - 'server': server used
            - 'status': 'success' or 'error'
        """
        servers_to_try = [server] if server else self.ntp_servers
        last_error = None
        
        for srv in servers_to_try:
            try:
                result = self._query_ntp_server(srv, timeout=3)
                
                # Store the datetime object
                self.last_ntp_time = result['datetime']
                self.last_ntp_server = result['server']
                
                # Add formatted time
                result['formatted'] = result['datetime'].strftime("%Y-%m-%d %H:%M:%S")
                result['status'] = 'success'
                
                return result
                
            except Exception as e:
                last_error = str(e)
                continue
        
        # All servers failed
        return {
            'status': 'error',
            'message': last_error or 'All NTP servers failed',
        }
    
    def _query_ntp_server(self, server, timeout):
        """Query a specific NTP server"""
        try:
            # Create UDP socket
            client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            client.settimeout(timeout)
            
            # NTP request packet (48 bytes)
            # First byte: LI=0, VN=3, Mode=3 (client)
            data = b'\x1b' + 47 * b'\0'
            
            # Send request
            client.sendto(data, (server, 123))
            
            # Receive response
            response, address = client.recvfrom(1024)
            
            if response:
                # Extract transmit timestamp (bytes 40-47)
                tx_timestamp = struct.unpack('!12I', response)[10]
                tx_timestamp -= self.NTP_DELTA
                
                # Convert to datetime
                ntp_datetime = datetime.datetime.fromtimestamp(tx_timestamp)
                
                client.close()
                return {
                    'server': server,
                    'datetime': ntp_datetime,
                    'timestamp': tx_timestamp
                }
        except socket.timeout:
            raise Exception(f"Timeout connecting to {server}")
        except Exception as e:
            raise Exception(f"Error connecting to {server}: {str(e)}")
        finally:
            try:
                client.close()
            except:
                pass
    
    def sync_local_time(self, ntp_time=None):
        """
        Synchronize local system time with NTP
        Args:
            ntp_time: datetime object or None (will fetch from NTP if None)
        Returns:
            dict with status and message
        """
        try:
            if not ntp_time:
                if self.last_ntp_time:
                    ntp_time = self.last_ntp_time
                else:
                    result = self.get_ntp_time()
                    if result['status'] == 'error':
                        return result
                    ntp_time = result['datetime']
            
            # Ensure ntp_time is a datetime object
            if isinstance(ntp_time, str):
                ntp_time = datetime.datetime.strptime(ntp_time, "%Y-%m-%d %H:%M:%S")
            elif isinstance(ntp_time, (int, float)):
                ntp_time = datetime.datetime.fromtimestamp(ntp_time)
            
            success = self._set_system_time(ntp_time)
            if success:
                return {
                    'status': 'success',
                    'message': 'Local time synchronized successfully',
                    'time': ntp_time
                }
            else:
                return {
                    'status': 'error',
                    'message': 'Failed to set system time. Run as Administrator/sudo'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def sync_remote_time(self, target_ip, port=SERVER_PORT, ntp_time=None):
        """
        Synchronize remote system time with NTP
        Args:
            target_ip: IP address of target system
            port: Port number for time server
            ntp_time: datetime object or None (will fetch from NTP if None)
        Returns:
            dict with status and message
        """
        try:
            if not ntp_time:
                if self.last_ntp_time:
                    ntp_time = self.last_ntp_time
                else:
                    result = self.get_ntp_time()
                    if result['status'] == 'error':
                        return result
                    ntp_time = result['datetime']
            
            # Import TimeClient here to avoid circular import
            from timeclient import TimeClient
            
            # Send time update to remote system
            client = TimeClient(target_ip, port)
            response = client.send_time_update(ntp_time)
            
            if response['status'] == 'success':
                response['time'] = ntp_time
                response['target'] = target_ip
            return response
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def _set_system_time(self, datetime_obj):
        """Set the system time based on the platform"""
        # Validate input
        if datetime_obj is None:
            print("Error: datetime_obj is None")
            return False
        
        if not hasattr(datetime_obj, 'strftime'):
            print(f"Error: Invalid datetime object - {type(datetime_obj)}")
            return False
        
        try:
            system = platform.system()
            if system == 'Windows':
                # Windows command
                date_cmd = f'date {datetime_obj.strftime("%m/%d/%Y")}'
                time_cmd = f'time {datetime_obj.strftime("%H:%M:%S")}'
                subprocess.run(date_cmd, shell=True, check=True)
                subprocess.run(time_cmd, shell=True, check=True)
            elif system == 'Linux' or system == 'Darwin':  # Darwin is macOS
                # Linux/macOS command (requires sudo)
                datetime_format = datetime_obj.strftime('%Y-%m-%d %H:%M:%S')
                if system == 'Linux':
                    cmd = f'sudo date -s "{datetime_format}"'
                else:  # macOS
                    cmd = f'sudo date "{datetime_obj.strftime("%m%d%H%M%Y.%S")}"'
                subprocess.run(cmd, shell=True, check=True)
            else:
                print(f"Unsupported platform: {system}")
                return False
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error executing system command: {e}")
            return False
        except Exception as e:
            print(f"Error setting system time: {e}")
            return False
    
    def toggle_auto_sync(self):
        """Toggle automatic synchronization (placeholder)"""
        pass
    
    def get_time_difference(self, local_time=None):
        """
        Get the time difference between local and NTP time
        Returns:
            float: difference in seconds (positive = local is ahead)
        """
        if not self.last_ntp_time:
            raise Exception("No NTP time available. Fetch NTP time first.")
        if not local_time:
            local_time = datetime.datetime.now()
        return (local_time - self.last_ntp_time).total_seconds()