# gui_components/event_handlers.py - Event handler methods

import datetime
import threading
import queue
from tkinter import messagebox, END

class EventHandlersMixin:
    """Mixin for event handler methods"""
    
    def start_network_scan(self):
        """Start scanning the network"""
        if self.scanner.scanning:
            self.scanner.stop_scan()
            self.scan_button.config(text="🔍 Scan Network")
            self.scan_status_label.config(text="Scan stopped")
            return
        
        for item in self.scan_tree.get_children():
            self.scan_tree.delete(item)
        
        self.scan_button.config(text="⏹️ Stop Scan")
        self.scan_status_label.config(text="Scanning...")
        self.scan_progress['value'] = 0
        
        def scan_worker():
            def progress_callback(checked, total):
                progress = (checked / total) * 100
                self.scan_queue.put(('progress', progress))
                self.scan_queue.put(('status', f"Scanning... {checked}/{total}"))
            
            results = self.scanner.scan_network(progress_callback)
            self.scan_queue.put(('complete', results))
        
        self.scan_thread = threading.Thread(target=scan_worker)
        self.scan_thread.daemon = True
        self.scan_thread.start()
    
    def update_scan_display(self):
        """Update the scan display from the queue"""
        try:
            while True:
                msg_type, data = self.scan_queue.get_nowait()
                
                if msg_type == 'progress':
                    self.scan_progress['value'] = data
                elif msg_type == 'status':
                    self.scan_status_label.config(text=data)
                elif msg_type == 'complete':
                    for result in data:
                        tag = 'available' if result['available'] else 'unavailable'
                        self.scan_tree.insert('', 'end', values=(result['ip'], 
                                                                result['hostname'],
                                                                result['status']), 
                                            tags=(tag,))
                    
                    self.scan_tree.tag_configure('available', foreground=self.colors['success'])
                    self.scan_tree.tag_configure('unavailable', foreground=self.colors['text_secondary'])
                    
                    self.scan_button.config(text="🔍 Scan Network")
                    self.scan_status_label.config(text=f"Scan complete. Found {len(data)} hosts")
                    self.scan_progress['value'] = 100
        
        except queue.Empty:
            pass
        
        self.root.after(100, self.update_scan_display)
    
    def use_current_time(self):
        """Update the time fields with current time"""
        now = datetime.datetime.now()
        self.year_var.set(str(now.year))
        self.month_var.set(f"{now.month:02d}")
        self.day_var.set(f"{now.day:02d}")
        self.hour_var.set(f"{now.hour:02d}")
        self.minute_var.set(f"{now.minute:02d}")
        self.second_var.set(f"{now.second:02d}")
    
    def set_remote_time(self):
        """Send time update to remote PC"""
        ip_address = self.ip_entry.get().strip()
        
        if not ip_address:
            messagebox.showerror("Error", "Please enter an IP address")
            return
        
        try:
            dt = datetime.datetime(
                year=int(self.year_var.get()),
                month=int(self.month_var.get()),
                day=int(self.day_var.get()),
                hour=int(self.hour_var.get()),
                minute=int(self.minute_var.get()),
                second=int(self.second_var.get())
            )
            
            # Import TimeClient here to avoid circular import
            from timeclient import TimeClient
            
            # Use safe status update
            self.update_status("Connecting...", self.colors['accent'])
            self.root.update()
            
            client = TimeClient(ip_address)
            response = client.send_time_update(dt)
            
            if response['status'] == 'success':
                self.update_status("✅ Time updated successfully!", self.colors['success'])
                messagebox.showinfo("Success", response['message'])
            else:
                self.update_status("❌ Failed to update time", self.colors['error'])
                messagebox.showerror("Error", response['message'])
                
        except ValueError as e:
            messagebox.showerror("Error", "Invalid date/time values")
        except Exception as e:
            self.update_status("❌ Error occurred", self.colors['error'])
            messagebox.showerror("Error", str(e))

    def toggle_server(self):
        """Start or stop the server"""
        # Import TimeServer here to avoid circular import
        from timeserver import TimeServer
        
        if not self.server or not self.server.running:
            self.server = TimeServer()
            self.server_thread = threading.Thread(target=self.server.start_server)
            self.server_thread.daemon = True
            self.server_thread.start()
            
            self.server_status_indicator.config(fg=self.colors['success'])
            self.server_status_label.config(text="Server Running")
            self.server_button.config(text="⏹️ Stop Server", bg=self.colors['error'])
        else:
            self.server.stop_server()
            self.server_status_indicator.config(fg=self.colors['error'])
            self.server_status_label.config(text="Server Stopped")
            self.server_button.config(text="▶️ Start Server", bg=self.colors['accent'])
    
    def fetch_ntp_time(self):
        """Fetch time using selected server"""
        server = self.ntp_server_var.get()
        try:
            result = self.ntp_client.get_ntp_time(server)
            if result.get('status') == 'success':
                # Add safety check
                if hasattr(self, 'ntp_time_label') and self.ntp_time_label:
                    self.ntp_time_label.config(text=result['formatted'],
                                            fg=self.colors['success'])
                
                self.update_status(f"Connected to {result['server']}", self.colors['success'])
                
                # Notify via system tray
                if hasattr(self, 'icon_manager') and self.icon_manager:
                    self.icon_manager.show_notification(
                        "NTP Sync",
                        f"Time fetched from {result['server']}"
                    )
            else:
                if hasattr(self, 'ntp_time_label') and self.ntp_time_label:
                    self.ntp_time_label.config(text="Sync Failed",
                                            fg=self.colors['error'])
                messagebox.showerror("Error", result.get('message', 'Unknown error'))
        except Exception as e:
            messagebox.showerror("Error", str(e))
        
    def set_time_on_selected(self):
        """Set time on the selected device from scan results"""
        selection = self.scan_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a device from the list")
            return
        
        item = self.scan_tree.item(selection[0])
        ip_address = item['values'][0]
        status = item['values'][2]
        
        if 'No Time Server' in status:
            messagebox.showerror("Error",
                               "Selected device does not have time server running.\n"
                               "Please start the server on target device first")
            return
        
        choice = messagebox.askyesnocancel(
            "Time Source",
            f"Set time on {ip_address}?\n\n"
            "Yes - Use NTP time (internet time)\n"
            "No - Set manually\n"
            "Cancel - Cancel operation"
        )
        
        if choice is None:
            return
        elif choice:
            self.notebook.select(1)
            self.ntp_ip_entry.delete(0, END)
            self.ntp_ip_entry.insert(0, ip_address)
            result = self.ntp_client.get_ntp_time(self.ntp_server_var.get())
            if result['status'] == 'success':
                self.root.after(1000, lambda: self.ntp_client.sync_remote_time(ip_address))
        else:
            self.notebook.select(0)
            self.ip_entry.delete(0, END)
            self.ip_entry.insert(0, ip_address)
            self.use_current_time()
    
    def refresh_selected(self):
        """Refresh the selected device from scan results"""
        selection = self.scan_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a device to refresh")
            return
        
        item = self.scan_tree.item(selection[0])
        ip_address = item['values'][0]
        
        result = self.scanner.check_host(ip_address, timeout=1)
        
        if result:
            tag = 'available' if result['available'] else 'unavailable'
            self.scan_tree.item(selection[0],
                              values=(result['ip'], result['hostname'], result['status']),
                              tags=(tag,))
            messagebox.showinfo("Refresh Complete", f"Status updated for {ip_address}")
        else:
            messagebox.showwarning("Host Unreachable", f"Could not reach {ip_address}")
    
    def target_frame_func(self):
        """Sync target with NTP time"""
        target_ip = self.ntp_ip_entry.get().strip()
        
        if not target_ip:
            messagebox.showerror("Error", "Please enter a target IP address")
            return
        
        try:
            self.update_status("Synchronizing with NTP...", self.colors['accent'])
            self.root.update()
            
            result = self.ntp_client.sync_remote_time(target_ip)
            
            if result['status'] == 'success':
                messagebox.showinfo("Success", f"Successfully synchronized {target_ip} with NTP time")
                self.update_status(f"Synchronized {target_ip}", self.colors['success'])
            else:
                messagebox.showerror("Error", result['message'])
                self.update_status("Synchronization failed", self.colors['error'])
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.update_status("Error occurred", self.colors['error'])