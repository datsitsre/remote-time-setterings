"""Main installation logic"""

import os
import threading
from tkinter import messagebox
import shutil
import tkinter as tk
import math
import platform

class InstallationManager:
    """Manages the installation process"""
    
    def __init__(self, gui_instance):
        self.gui = gui_instance
    
    def start_installation(self):
        """Start the installation process"""
        if self.gui.installation_complete:
            self.gui.next_tab()
            return
        
        if hasattr(self.gui, 'install_btn'):
            self.gui.install_btn.config(state='disabled', text="Installing...")
        
        if hasattr(self.gui, 'log_text'):
            self.gui.log_text.delete(1.0, 'end')
        
        self.gui.prev_btn.config(state='disabled')
        self.gui.next_btn.config(state='disabled')
        
        self.gui.installation_thread = threading.Thread(target=self.install_application)
        self.gui.installation_thread.daemon = True
        self.gui.installation_thread.start()
    
    def install_application(self):
        """Main installation logic"""
        try:
            self.update_progress(0, "Starting installation...")
            self.log_message("Starting Remote Time/Date Setter Pro installation")
            
            install_dir = self.gui.install_path.get()
            self.log_message(f"Creating installation directory: {install_dir}")
            os.makedirs(install_dir, exist_ok=True)
            self.log_message(f"Created installation directory: {install_dir}")
            
            self.update_progress(20, "Copying application files...")
            from .file_operations import FileOperations
            file_ops = FileOperations(self.gui)
            file_ops.copy_application_files(install_dir)
            
            if self.gui.install_dependencies.get():
                self.update_progress(40, "Installing Python dependencies...")
                from ..utils.dependencies import DependencyManager
                deps_manager = DependencyManager(self.gui)
                deps_manager.install_python_dependencies()
            else:
                self.log_message("Skipping Python dependencies installation")
            
            if self.gui.create_shortcuts.get():
                self.update_progress(60, "Creating shortcuts...")
                from ..utils.shortcuts import ShortcutManager
                shortcut_manager = ShortcutManager(self.gui)
                shortcut_manager.create_application_shortcuts(install_dir)
            else:
                self.log_message("Skipping shortcut creation")
            
            if self.gui.auto_start.get():
                self.update_progress(80, "Setting up auto-start...")
                from ..utils.system import SystemManager
                system_manager = SystemManager(self.gui)
                system_manager.setup_auto_start(install_dir)
            else:
                self.log_message("Skipping auto-start setup")
            
            if self.gui.add_to_path.get():
                self.update_progress(90, "Adding to system PATH...")
                from ..utils.system import SystemManager
                system_manager = SystemManager(self.gui)
                system_manager.add_to_system_path(install_dir)
            else:
                self.log_message("Skipping PATH addition")
            
            self.update_progress(100, "Installation complete!")
            self.log_message("Installation completed successfully!")
            
            self.gui.root.after(0, self.update_completion_tab)
            
        except Exception as e:
            self.log_message(f"Installation failed: {str(e)}")
            self.update_progress(0, f"Installation failed: {str(e)}")
            messagebox.showerror("Installation Error", f"Installation failed: {str(e)}")
        finally:
            self.gui.root.after(0, self.enable_navigation)
    
    def update_progress(self, value, status):
        """Update progress bar and status"""
        self.gui.root.after(0, lambda: self.gui.progress.config(value=value))
        self.gui.root.after(0, lambda: self.gui.status_label.config(text=status))
    
    def log_message(self, message):
        """Add message to installation log"""
        log_entry = f"[INFO] {message}\n"
        self.gui.root.after(0, lambda: self.gui.log_text.insert('end', log_entry))
        self.gui.root.after(0, lambda: self.gui.log_text.see('end'))
    
    def enable_navigation(self):
        """Re-enable navigation buttons"""
        try:
            self.gui.prev_btn.config(state='normal')
            self.gui.next_btn.config(state='normal')
            
            if hasattr(self.gui, 'install_btn') and not self.gui.installation_complete:
                self.gui.install_btn.config(state='normal', text="Start Installation")
            
            self.gui.update_navigation()
        except Exception as e:
            print(f"Error enabling navigation: {e}")
    
    def update_completion_tab(self):
        """Update completion tab with installation results"""
        install_type = "Full Installation" if self.gui.install_type.get() == "full" else "Server Only"
        
        summary = f"""Installation Type: {install_type}
Installation Path: {self.gui.install_path.get()}
Shortcuts Created: {'Yes' if self.gui.create_shortcuts.get() else 'No'}
Auto-start: {'Yes' if self.gui.auto_start.get() else 'No'}
Dependencies: {'Installed' if self.gui.install_dependencies.get() else 'Skipped'}

Remote Time/Date Setter Pro has been successfully installed!"""
        
        self.gui.summary_label.config(text=summary)
        self.gui.installation_complete = True
        
        if hasattr(self.gui, 'install_btn'):
            self.gui.install_btn.config(state='disabled', text="Installation Complete",
                                       bg=self.gui.colors['success'])
        
        if hasattr(self.gui, 'status_label'):
            self.gui.status_label.config(text="Installation completed successfully!")
        
        self.gui.notebook.select(self.gui.notebook.index("end") - 1)
        self.gui.update_navigation()

        
    def create_application_icon_during_install(self, install_dir):
        """Create application icon files during installation"""
        try:
            self.log_message("Creating application icons...")
            
            # Create temporary hidden window
            temp_root = tk.Tk()
            temp_root.withdraw()
            
            # Create 64x64 icon
            size = 64
            icon = tk.PhotoImage(width=size, height=size)
            
            # Fill with background
            for x in range(size):
                for y in range(size):
                    icon.put("#E3F2FD", (x, y))
            
            # Draw clock face
            center_x, center_y = size // 2, size // 2
            radius = size // 2 - 8
            
            def put_pixel(img, x, y, color):
                if 0 <= x < size and 0 <= y < size:
                    img.put(color, (x, y))
            
            # Draw filled circle (clock face)
            for x in range(size):
                for y in range(size):
                    dx = x - center_x
                    dy = y - center_y
                    if dx*dx + dy*dy <= radius*radius:
                        put_pixel(icon, x, y, "#ffffff")
            
            # Draw circle outline
            for angle in range(360):
                x = int(center_x + radius * math.cos(math.radians(angle)))
                y = int(center_y + radius * math.sin(math.radians(angle)))
                for i in range(-2, 3):
                    for j in range(-2, 3):
                        put_pixel(icon, x + i, y + j, "#0958CE")
            
            # Draw clock hands
            # Hour hand
            hour_length = radius * 0.5
            for t in range(int(hour_length)):
                x = int(center_x + t * 0.5)
                y = int(center_y - t * 0.8) 
                for i in range(-2, 3):
                    for j in range(-2, 3):
                        put_pixel(icon, x + i, y + j, "#0958CE")
            
            # Minute hand
            minute_length = radius * 0.7
            for t in range(int(minute_length)):
                x = int(center_x + t * 0.8)
                y = int(center_y - t * 0.6)
                for i in range(-1, 2):
                    for j in range(-1, 2):
                        put_pixel(icon, x + i, y + j, "#0958CE")
            
            # Center dot
            for i in range(-3, 4):
                for j in range(-3, 4):
                    if i*i + j*j <= 9:
                        put_pixel(icon, center_x + i, center_y + j, "#0958CE")
            
            # Save PNG
            png_path = os.path.join(install_dir, "icon.png")
            icon.write(png_path, format="png")
            
            # Create ICO for Windows
            if platform.system() == "Windows":
                ico_path = os.path.join(install_dir, "icon.ico")
                try:
                    from PIL import Image
                    img = Image.open(png_path)
                    img.save(ico_path, format='ICO', sizes=[(64, 64), (32, 32), (16, 16)])
                    self.log_message("Created multi-size ICO file")
                except ImportError:
                    # Fallback: copy PNG as ICO
                    shutil.copy2(png_path, ico_path)
                    self.log_message("Created basic ICO file (install Pillow for better icons)")
            
            temp_root.destroy()
            self.log_message("Application icons created successfully")
            return True
            
        except Exception as e:
            self.log_message(f"Error creating application icons: {e}")
            return False
