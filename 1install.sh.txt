@echo off
REM Remote Time/Date Setter Pro - Windows Quick Installation Script
REM Batch script for Windows systems

setlocal enabledelayedexpansion

REM Configuration
set "APP_NAME=Remote Time/Date Setter Pro"
set "REPO_URL=https://github.com/your-repo/remote-time-setter-pro"
set "INSTALL_DIR=%PROGRAMFILES%\Remote Time Setter Pro"
set "USER_INSTALL_DIR=%USERPROFILE%\Applications\Remote Time Setter Pro"
set "DESKTOP_DIR=%USERPROFILE%\Desktop"
set "STARTMENU_DIR=%APPDATA%\Microsoft\Windows\Start Menu\Programs"

REM Colors (limited in batch)
set "GREEN=[92m"
set "RED=[91m"
set "YELLOW=[93m"
set "BLUE=[94m"
set "NC=[0m"

REM Functions (using labels)
:print_header
echo %BLUE%================================%NC%
echo %BLUE%  %APP_NAME%%NC%
echo %BLUE%  Quick Installation Script%NC%
echo %BLUE%================================%NC%
echo.
goto :eof

:print_success
echo %GREEN%✓ %~1%NC%
goto :eof

:print_error
echo %RED%✗ %~1%NC%
goto :eof

:print_warning
echo %YELLOW%⚠ %~1%NC%
goto :eof

:print_info
echo %BLUE%ℹ %~1%NC%
goto :eof

:check_admin
net session >nul 2>&1
if %errorLevel% == 0 (
    set "IS_ADMIN=true"
    call :print_info "Running with administrator privileges"
) else (
    set "IS_ADMIN=false"
    call :print_warning "Not running as administrator"
    echo Using user installation directory instead
    set "INSTALL_DIR=%USER_INSTALL_DIR%"
)
goto :eof

:check_dependencies
call :print_info "Checking system dependencies..."

REM Check Python
python --version >nul 2>&1
if %errorLevel% neq 0 (
    call :print_error "Python is required but not installed"
    echo Please install Python from https://python.org and try again
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set "PYTHON_VERSION=%%i"
call :print_success "Python %PYTHON_VERSION% found"

REM Check pip
pip --version >nul 2>&1
if %errorLevel% neq 0 (
    call :print_error "pip is required but not installed"
    echo Please install pip and try again
    pause
    exit /b 1
)

call :print_success "pip found"

REM Check tkinter
python -c "import tkinter" >nul 2>&1
if %errorLevel% neq 0 (
    call :print_warning "tkinter not found"
    call :print_info "tkinter should be included with Python installation"
    echo Please reinstall Python with tkinter support
    pause
    exit /b 1
)

call :print_success "All dependencies satisfied"
goto :eof

:download_application
call :print_info "Setting up application files..."

REM Create installation directory
if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

REM Check if git is available
git --version >nul 2>&1
if %errorLevel% == 0 (
    call :print_info "Git found, cloning repository..."
    if exist "%INSTALL_DIR%\.git" (
        call :print_info "Updating existing installation..."
        cd /d "%INSTALL_DIR%"
        git pull
    ) else (
        call :print_info "Cloning repository..."
        git clone "%REPO_URL%" "%INSTALL_DIR%"
    )
) else (
    call :print_warning "Git not found"
    call :print_info "Please download the application manually from:"
    echo %REPO_URL%
    echo Extract to: %INSTALL_DIR%
    echo.
    pause
)

REM Verify files exist
if not exist "%INSTALL_DIR%\main.py" (
    call :print_error "Application files not found in %INSTALL_DIR%"
    echo Please ensure main.py exists in the installation directory
    pause
    exit /b 1
)

call :print_success "Application files ready"
goto :eof

:install_python_dependencies
call :print_info "Installing Python dependencies..."

cd /d "%INSTALL_DIR%"

REM Install dependencies
if exist "requirements.txt" (
    pip install -r requirements.txt
) else (
    REM Install basic dependencies
    pip install pystray pillow pywin32 winshell
)

if %errorLevel% neq 0 (
    call :print_warning "Some dependencies may have failed to install"
    call :print_info "You may need to install them manually"
) else (
    call :print_success "Python dependencies installed"
)
goto :eof

:create_shortcuts
call :print_info "Creating application shortcuts..."

REM Create desktop shortcut
set "DESKTOP_SHORTCUT=%DESKTOP_DIR%\Remote Time Setter Pro.lnk"
set "STARTMENU_SHORTCUT=%STARTMENU_DIR%\Remote Time Setter Pro.lnk"

REM Use PowerShell to create shortcuts
powershell -Command "& {$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP_SHORTCUT%'); $Shortcut.TargetPath = 'python'; $Shortcut.Arguments = '\"%INSTALL_DIR%\main.py\"'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.IconLocation = '%INSTALL_DIR%\icon.ico'; $Shortcut.Description = 'Remote Time/Date Setter Pro'; $Shortcut.Save()}"

if %errorLevel% == 0 (
    call :print_success "Desktop shortcut created"
) else (
    call :print_warning "Failed to create desktop shortcut"
)

REM Create start menu shortcut
powershell -Command "& {$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%STARTMENU_SHORTCUT%'); $Shortcut.TargetPath = 'python'; $Shortcut.Arguments = '\"%INSTALL_DIR%\main.py\"'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.IconLocation = '%INSTALL_DIR%\icon.ico'; $Shortcut.Description = 'Remote Time/Date Setter Pro'; $Shortcut.Save()}"

if %errorLevel% == 0 (
    call :print_success "Start menu shortcut created"
) else (
    call :print_warning "Failed to create start menu shortcut"
)

goto :eof

:create_server_launcher
call :print_info "Creating server launcher..."

REM Create server launcher batch file
echo @echo off > "%INSTALL_DIR%\start_server.bat"
echo REM Remote Time/Date Setter Pro - Server Launcher >> "%INSTALL_DIR%\start_server.bat"
echo. >> "%INSTALL_DIR%\start_server.bat"
echo cd /d "%INSTALL_DIR%" >> "%INSTALL_DIR%\start_server.bat"
echo echo Starting Remote Time/Date Setter Pro Server... >> "%INSTALL_DIR%\start_server.bat"
echo echo Press Ctrl+C to stop the server >> "%INSTALL_DIR%\start_server.bat"
echo echo Server will listen on port 12345 >> "%INSTALL_DIR%\start_server.bat"
echo echo. >> "%INSTALL_DIR%\start_server.bat"
echo python server_launcher.py >> "%INSTALL_DIR%\start_server.bat"
echo pause >> "%INSTALL_DIR%\start_server.bat"

call :print_success "Server launcher created"
goto :eof

:setup_autostart
call :print_info "Setting up autostart (optional)..."

set /p "AUTOSTART=Do you want to start the application automatically at login? (y/N): "
if /i "%AUTOSTART%"=="y" (
    REM Add to Windows startup
    set "STARTUP_DIR=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
    set "STARTUP_SHORTCUT=%STARTUP_DIR%\Remote Time Setter Pro.lnk"
    
    powershell -Command "& {$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%STARTUP_SHORTCUT%'); $Shortcut.TargetPath = 'python'; $Shortcut.Arguments = '\"%INSTALL_DIR%\main.py\"'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.IconLocation = '%INSTALL_DIR%\icon.ico'; $Shortcut.Description = 'Remote Time/Date Setter Pro'; $Shortcut.Save()}"
    
    if %errorLevel% == 0 (
        call :print_success "Autostart configured"
    ) else (
        call :print_warning "Failed to configure autostart"
    )
) else (
    call :print_info "Skipping autostart setup"
)
goto :eof

:create_uninstaller
call :print_info "Creating uninstaller..."

REM Create uninstaller batch file
echo @echo off > "%INSTALL_DIR%\uninstall.bat"
echo REM Remote Time/Date Setter Pro - Uninstaller >> "%INSTALL_DIR%\uninstall.bat"
echo. >> "%INSTALL_DIR%\uninstall.bat"
echo echo Uninstalling Remote Time/Date Setter Pro... >> "%INSTALL_DIR%\uninstall.bat"
echo. >> "%INSTALL_DIR%\uninstall.bat"
echo REM Remove desktop shortcut >> "%INSTALL_DIR%\uninstall.bat"
echo if exist "%DESKTOP_DIR%\Remote Time Setter Pro.lnk" del "%DESKTOP_DIR%\Remote Time Setter Pro.lnk" >> "%INSTALL_DIR%\uninstall.bat"
echo echo Removed desktop shortcut >> "%INSTALL_DIR%\uninstall.bat"
echo. >> "%INSTALL_DIR%\uninstall.bat"
echo REM Remove start menu shortcut >> "%INSTALL_DIR%\uninstall.bat"
echo if exist "%STARTMENU_DIR%\Remote Time Setter Pro.lnk" del "%STARTMENU_DIR%\Remote Time Setter Pro.lnk" >> "%INSTALL_DIR%\uninstall.bat"
echo echo Removed start menu shortcut >> "%INSTALL_DIR%\uninstall.bat"
echo. >> "%INSTALL_DIR%\uninstall.bat"
echo REM Remove startup shortcut >> "%INSTALL_DIR%\uninstall.bat"
echo if exist "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Remote Time Setter Pro.lnk" del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Remote Time Setter Pro.lnk" >> "%INSTALL_DIR%\uninstall.bat"
echo echo Removed startup shortcut >> "%INSTALL_DIR%\uninstall.bat"
echo. >> "%INSTALL_DIR%\uninstall.bat"
echo echo Uninstallation complete >> "%INSTALL_DIR%\uninstall.bat"
echo echo To completely remove the application, delete the installation directory: >> "%INSTALL_DIR%\uninstall.bat"
echo echo "%INSTALL_DIR%" >> "%INSTALL_DIR%\uninstall.bat"
echo pause >> "%INSTALL_DIR%\uninstall.bat"

call :print_success "Uninstaller created"
goto :eof

:show_installation_summary
echo.
echo %GREEN%================================%NC%
echo %GREEN%  Installation Complete!%NC%
echo %GREEN%================================%NC%
echo.
echo %BLUE%Installation Details:%NC%
echo   📁 Location: %INSTALL_DIR%
echo   🖥️  Desktop shortcut: %DESKTOP_DIR%\Remote Time Setter Pro.lnk
echo   📋 Start menu: %STARTMENU_DIR%\Remote Time Setter Pro.lnk
echo.
echo %BLUE%Usage:%NC%
echo   🚀 Launch GUI: Double-click desktop shortcut or run python "%INSTALL_DIR%\main.py"
echo   🖧 Start server: Run "%INSTALL_DIR%\start_server.bat"
echo   🗑️  Uninstall: Run "%INSTALL_DIR%\uninstall.bat"
echo.
echo %BLUE%Quick Start:%NC%
echo   1. Launch the application from your desktop or start menu
echo   2. Choose 'NTP Sync' tab to synchronize with internet time
echo   3. Use 'Network Scanner' to find other devices
echo   4. Use 'Server Mode' to allow remote time setting
echo.

set /p "LAUNCH=Would you like to launch the application now? (y/N): "
if /i "%LAUNCH%"=="y" (
    call :print_info "Launching application..."
    cd /d "%INSTALL_DIR%"
    start python main.py
    call :print_success "Application launched"
)
goto :eof

REM Main installation process
:main
call :print_header

call :print_info "Starting installation process..."
echo.

REM Check admin privileges
call :check_admin

REM Installation steps
call :check_dependencies
call :download_application
call :install_python_dependencies
call :create_shortcuts
call :create_server_launcher
call :setup_autostart
call :create_uninstaller

call :show_installation_summary

call :print_success "Installation completed successfully!"
pause
exit /b 0

REM Handle script interruption
:interrupt
call :print_error "Installation interrupted"
pause
exit /b 1

REM Run main function
call :main %*