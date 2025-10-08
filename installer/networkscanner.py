from config import SERVER_PORT
import socket
import ipaddress
import concurrent.futures
#from getremote import get_remote_time_netapi


class NetworkScanner:
    """Network scanner to find available servers"""

    def __init__(self, port=SERVER_PORT):
        self.port = port
        self.scan_results = []
        self.scanning = False

    def get_local_ip_range(self):
        """Get the local network IP range"""
        try:
            # Get the local IP 
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            #time_default = get_remote_time_netapi(local_ip)

            
            # Create network object (assumers /24 subnet)
            network = ipaddress.IPv4Network(f"{local_ip}/24", strict=False)
            print(network)
            return network
        except Exception as e:
            print(f"Error getting local IP range: {e}")
            return None

    def check_host(self, ip, timeout=0.5):
        """Check if a host is available"""
        try:
            # First try to connect to the time server port
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((str(ip), self.port))
            sock.close()

            if result == 0:
                # Try to get hostname
                try:
                    hostname = socket.gethostbyaddr(str(ip))[0]
                except:
                    hostname = "Unknown"

                return {
                    'ip': str(ip),
                    'hostname': hostname,
                    'status': 'Time Server Active',
                    'available': True
                }
            else:
                # Check if host is at least pingable
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(timeout)
                # Try common port (135 on Windows, 22 On Linux)
                for port in [135, 445, 22, 80]:
                    result = sock.connect_ex(str(ip), port)
                    if result == 0:
                        sock.close()
                        try:
                            hostname = socket.gethostbyaddr(str(ip))[0]
                        except:
                            hostname = "Unknown"
                        return {
                            'ip': str(ip),
                            'hostname': hostname,
                            'status': 'Host Active (No Time Server)',
                            'available': False
                        }
                sock.close()

        except Exception as e:
            pass
        
        return None



    def scan_network(self, progress_callback=None):
        """Scan the network for available hosts"""
        self.scanning = True
        self.scan_results = []

        network = self.get_local_ip_range()
        if not network:
            return []

        total_hosts = network.num_addresses - 2
        checked = 0

        with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
            # Submit all IPs for checking
            future_to_ip = {
                executor.submit(self.check_host, ip): ip
                for ip in network.hosts()
            }

            # Process results as they complete
            for future in concurrent.futures.as_completed(future_to_ip):
                if not self.scanning:
                    executor.shutdown(wait=False)
                    break

                result = future.result()
                if result: 
                    self.scan_results.append(result)

                checked += 1
                if progress_callback:
                    progress_callback(checked, total_hosts)

        self.scanning = False
        return self.scan_results
    
    

    def stop_scan(self):
        """ Stop the ongoing scan """
        self.scanning = False

        