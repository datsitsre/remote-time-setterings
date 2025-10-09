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