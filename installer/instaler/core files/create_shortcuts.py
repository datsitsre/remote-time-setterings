#!/usr/bin/env python3
"""
Create shortcuts for Remote Time/Date Setter Pro
Creates desktop shortcut and start menu entry with icon
"""

import os
import sys
import platform

def create_windows_shortcuts():
    """Create shortcuts on Windows"""
    try:
        import winshell
        from win32com.client import Dispatch
    except ImportError:
        print("Error: Required packages not installed")
        print("Install with: pip install pywin32 winshell")
        return False
    
    try:
        # Get paths
        desktop = winshell.desktop()
        programs = winshell.programs()
        
        # Get current directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(current_dir, "icon.ico")
        script_path = os.path.join(current_dir, "main.py")
        python_path = sys.executable
        
        # Create desktop shortcut
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortCut(os.path.join(desktop, "Remote Time Setter Pro.lnk"))
        shortcut.Targetpath = python_path
        shortcut.Arguments = f'"{script_path}"'
        shortcut.WorkingDirectory = current_dir
        shortcut.IconLocation = icon_path
        shortcut.Description = "Remote Time/Date Setter Pro - Network Time Synchronization Tool"
        shortcut.save()
        print("✓ Desktop shortcut created")
        
        # Create start menu folder
        start_menu_folder = os.path.join(programs, "Remote Time Setter Pro")
        if not os.path.exists(start_menu_folder):
            os.makedirs(start_menu_folder)
        
        # Create start menu shortcut
        shortcut = shell.CreateShortCut(os.path.join(start_menu_folder, "Remote Time Setter Pro.lnk"))
        shortcut.Targetpath = python_path
        shortcut.Arguments = f'"{script_path}"'
        shortcut.WorkingDirectory = current_dir
        shortcut.IconLocation = icon_path
        shortcut.Description = "Remote Time/Date Setter Pro - Network Time Synchronization Tool"
        shortcut.save()
        print("✓ Start menu shortcut created")
        
        # Create uninstall shortcut
        uninstall_script = os.path.join(current_dir, "uninstall_shortcuts.py")
        if os.path.exists(uninstall_script):
            shortcut = shell.CreateShortCut(os.path.join(start_menu_folder, "Uninstall.lnk"))
            shortcut.Targetpath = python_path
            shortcut.Arguments = f'"{uninstall_script}"'
            shortcut.WorkingDirectory = current_dir
            shortcut.IconLocation = "shell32.dll,-32"
            shortcut.Description = "Uninstall Remote Time Setter Pro shortcuts"
            shortcut.save()
        
        return True
        
    except Exception as e:
        print(f"Error creating Windows shortcuts: {e}")
        return False

def create_linux_desktop_entry():
    """Create .desktop file for Linux"""
    try:
        # Get paths
        home = os.path.expanduser("~")
        desktop_dir = os.path.join(home, "Desktop")
        applications_dir = os.path.join(home, ".local", "share", "applications")
        
        # Ensure directories exist
        os.makedirs(applications_dir, exist_ok=True)
        
        # Get current directory
        current_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(current_dir, "icon.png")
        script_path = os.path.join(current_dir, "main.py")
        
        # Create .desktop file content
        desktop_content = f"""[Desktop Entry]
Version=1.0
Type=Application
Name=Remote Time Setter Pro
Comment=Network Time Synchronization Tool
Exec=python3 "{script_path}"
Icon={icon_path}
Path={current_dir}
Terminal=false
Categories=Utility;System;Network;
Keywords=time;date;ntp;sync;network;
"""
        
        # Write to applications directory
        desktop_file = os.path.join(applications_dir, "remote-time-setter-pro.desktop")
        with open(desktop_file, 'w') as f:
            f.write(desktop_content)
        
        # Make executable
        os.chmod(desktop_file, 0o755)
        print("✓ Application menu entry created")
        
        # Copy to desktop if it exists
        if os.path.exists(desktop_dir):
            desktop_shortcut = os.path.join(desktop_dir, "remote-time-setter-pro.desktop")
            with open(desktop_shortcut, 'w') as f:
                f.write(desktop_content)
            os.chmod(desktop_shortcut, 0o755)
            print("✓ Desktop shortcut created")
        
        # Update desktop database
        try:
            os.system("update-desktop-database ~/.local/share/applications")
        except:
            pass
        
        return True
        
    except Exception as e:
        print(f"Error creating Linux desktop entry: {e}")
        return False

def create_macos_app():
    """Create .app bundle for macOS"""
    try:
        # Get paths
        current_dir = os.path.dirname(os.path.abspath(__file__))
        app_name = "Remote Time Setter Pro.app"
        applications_dir = "/Applications"
        
        # Create app structure
        app_path = os.path.join(current_dir, app_name)
        contents_dir = os.path.join(app_path, "Contents")
        macos_dir = os.path.join(contents_dir, "MacOS")
        resources_dir = os.path.join(contents_dir, "Resources")
        
        # Create directories
        os.makedirs(macos_dir, exist_ok=True)
        os.makedirs(resources_dir, exist_ok=True)
        
        # Create launcher script
        launcher_content = f"""#!/bin/bash
cd "{current_dir}"
python3 main.py
"""
        launcher_path = os.path.join(macos_dir, "launcher")
        with open(launcher_path, 'w') as f:
            f.write(launcher_content)
        os.chmod(launcher_path, 0o755)
        
        # Create Info.plist
        plist_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>launcher</string>
    <key>CFBundleIconFile</key>
    <string>icon.icns</string>
    <key>CFBundleIdentifier</key>
    <string>com.timesetter.remotetimedate</string>
    <key>CFBundleName</key>
    <string>Remote Time Setter Pro</string>
    <key>CFBundleVersion</key>
    <string>1.0.0</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0.0</string>
</dict>
</plist>
"""
        plist_path = os.path.join(contents_dir, "Info.plist")
        with open(plist_path, 'w') as f:
            f.write(plist_content)
        
        # Copy icon if available
        icon_source = os.path.join(current_dir, "icon.png")
        if os.path.exists(icon_source):
            # Convert PNG to ICNS (requires iconutil)
            try:
                os.system(f"sips -s format icns '{icon_source}' --out '{os.path.join(resources_dir, 'icon.icns')}'")
            except:
                pass
        
        print(f"✓ App bundle created: {app_path}")
        print(f"  Drag {app_name} to Applications folder to install")
        
        return True
        
    except Exception as e:
        print(f"Error creating macOS app: {e}")
        return False

def main():
    """Main function to create shortcuts based on platform"""
    print("Creating shortcuts for Remote Time/Date Setter Pro...")
    print(f"Platform: {platform.system()}")
    
    # Check if icon exists
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if not os.path.exists(os.path.join(current_dir, "icon.ico")) and not os.path.exists(os.path.join(current_dir, "icon.png")):
        print("\n⚠️  Warning: No icon file found!")
        print("Run 'python create_icon.py' first to generate icons")
        response = input("Continue without icon? (y/n): ")
        if response.lower() != 'y':
            return
    
    # Create shortcuts based on platform
    system = platform.system()
    
    if system == "Windows":
        success = create_windows_shortcuts()
    elif system == "Linux":
        success = create_linux_desktop_entry()
    elif system == "Darwin":  # macOS
        success = create_macos_app()
    else:
        print(f"Platform {system} not supported")
        success = False
    
    if success:
        print("\n✅ Shortcuts created successfully!")
        print("\nYou can now:")
        print("- Launch from desktop shortcut")
        print("- Find in Start Menu / Application Menu")
        print("- Pin to taskbar/dock for quick access")
    else:
        print("\n❌ Failed to create shortcuts")

if __name__ == "__main__":
    main()