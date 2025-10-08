import socket
import struct
import datetime

class NTPClient:
    """NTP Client to get time from NTP servers"""

    #List of public NTP servers
    NTP_SERVERS = [
        'pool.ntp.org',
        'time.google.com',
        'time.cloudflare.com',
        'time.windows.com',
        'time.apple.com',
        'time.nist.gov',
        '0.poo;.ntp.org',
        '1.pool.ntp.org',
        '2.pool.ntp.org',
        '3.pool.ntp.org'
    ]

    def __init__(self):
        self.NTP_DELTA = 2208988800



    def sync_local_to_ntp(self):
        """Sync local"""
        pass

    def sync_target_to_ntp(self):
        """Sync target local"""
        pass

    def toggle_auto_sync(self):
        """Auto toggle"""
        pass
    
    def get_ntp_time(self, server='pool.ntp.org', port=123, timeout=3):
        """Get time from an NTP server"""
        try:
            # Create the request packet - mode 3 (client)
            ntp_query = bytearray(48)
            ntp_query[0] = 0x1B

            # Send request 
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(timeout)
            sock.sendto(ntp_query), (server, port)

            # Receive response
            response, _ = sock.recvfrom(1024)
            sock.close()

            
            if response:
                # Extract transmit timestamp (bytes 40-47)
                unpacked = struct.unpack('!12I', response[:48])
                timestamp = unpacked[10] + float(unpacked[11]) / 2**32

                # Convert NTP timestamp to Unix timestamp 
                unix_timestamp = timestamp - self.ntp_delta

                
                # Convert to datetime
                dt = datetime.datetime.fromtimestamp(unix_timestamp)

                
                return {
                    'success': True,
                    'datetime': dt,
                    'server': server,
                    'timestamp': unix_timestamp
                }
        except socket.timeout:
            return {'success': False, 'error': f'Timeout connecting to {server}'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
        
        return {'success': False, 'error': 'Unknown error'}

    
    def get_time_from_multiple_servers(self, servers=None):
        """Try multiple NTP servers and return the first successful response"""
        if servers is None:
            servers = self.NTP_SERVERS
            
        for server in servers:
            result = self.get_ntp_time(server)
            if result['success']:
                return result

            
        return {'success': False, 'error':'Failed to connect to any NTP server'}

    
    def get_time_with_validation(self, max_attempts=3):
        """Get NTP time with validation by checking multiple servers"""
        times = []
        servers_used = []

        
        # Get time from multiple servers
        for i in range(max_attempts):
            result = self.get_time_from_multiple_servers()
            if result['success']:
                times.append(result['timestamp'])
                servers_used.append(result['server'])

        if not times:
            return {'success': False, 'error': 'Could not get time from any NTP server'}

        
        # Chechk if times are consisten (within 1 second)
        if len(times) > 1:
            time_diff = max(times) - min(times)
            if time_diff > 1:
                return {
                    'success': False,
                    'error': f'Time inconsistency detected: {time_diff:.2f} seconds difference'
                }
        
        # Return the average time
        avg_timestamp = sum(times) / len(times)
        avg_datestamp = datetime.datetime.fromtimestamp(avg_timestamp)

        return {
            'success': True,
            'datetime': avg_datestamp,
            'servers': servers_used,
            'timestamp': avg_timestamp
        }