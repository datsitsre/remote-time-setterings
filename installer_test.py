#!/usr/bin/env python3
"""
Test script for the installer to verify navigation works correctly
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add the current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_installer():
    """Test the installer navigation"""
    
    # Import the installer
    try:
        from installer import InstallerGUI
    except ImportError as e:
        print(f"Error importing installer: {e}")
        return False
    
    # Create test window
    root = tk.Tk()
    root.title("Installer Test")
    
    try:
        # Create installer instance
        installer = InstallerGUI(root)
        
        # Test navigation buttons exist
        if not hasattr(installer, 'next_btn'):
            print("❌ Next button not found")
            return False
        
        if not hasattr(installer, 'prev_btn'):
            print("❌ Previous button not found")
            return False
        
        # Test initial state
        if installer.next_btn.cget('state') == 'disabled':
            print("❌ Next button should be enabled initially")
            return False
        
        if installer.prev_btn.cget('state') == 'normal':
            print("❌ Previous button should be disabled initially")
            return False
        
        print("✅ Navigation buttons created successfully")
        print("✅ Initial button states correct")
        
        # Test navigation functions
        try:
            installer.next_tab()
            current_tab = installer.notebook.index(installer.notebook.select())
            if current_tab != 1:
                print(f"❌ Next tab navigation failed. Expected tab 1, got {current_tab}")
                return False
            
            print("✅ Next tab navigation works")
            
            installer.prev_tab()
            current_tab = installer.notebook.index(installer.notebook.select())
            if current_tab != 0:
                print(f"❌ Previous tab navigation failed. Expected tab 0, got {current_tab}")
                return False
            
            print("✅ Previous tab navigation works")
            
        except Exception as e:
            print(f"❌ Navigation test failed: {e}")
            return False
        
        print("✅ All navigation tests passed!")
        
        # Show the installer for manual testing
        print("\n📝 Manual Testing:")
        print("- Click 'Next →' to navigate through tabs")
        print("- Click '← Previous' to go back")
        print("- Click 'Cancel' to close")
        print("- Close this window when done testing")
        
        root.mainloop()
        
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        return False
    finally:
        try:
            root.destroy()
        except:
            pass

def simple_installer_test():
    """Simple test without GUI"""
    print("🧪 Testing installer components...")
    
    # Test imports
    try:
        import tkinter
        print("✅ tkinter available")
    except ImportError:
        print("❌ tkinter not available")
        return False
    
    try:
        from tkinter import ttk
        print("✅ ttk available")
    except ImportError:
        print("❌ ttk not available")
        return False
    
    # Test installer class
    try:
        from installer import InstallerGUI
        print("✅ InstallerGUI class can be imported")
    except ImportError as e:
        print(f"❌ Cannot import InstallerGUI: {e}")
        return False
    
    print("✅ All component tests passed!")
    return True

if __name__ == "__main__":
    print("🚀 Remote Time/Date Setter Pro - Installer Test")
    print("=" * 50)
    
    # Run simple test first
    if not simple_installer_test():
        print("\n❌ Basic tests failed. Cannot proceed with GUI test.")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("🖥️  Starting GUI Test...")
    print("=" * 50)
    
    # Run GUI test
    if test_installer():
        print("\n✅ All tests completed successfully!")
    else:
        print("\n❌ Some tests failed.")
        sys.exit(1)
