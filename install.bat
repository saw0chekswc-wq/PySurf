@echo off
title PySurf Browser - Installation
echo ============================================
echo PySurf Browser Installation
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH!
    echo Please install Python 3.8+ from https://www.python.org/
    pause
    exit /b 1
)

echo Installing dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo ERROR: Failed to install dependencies!
    pause
    exit /b 1
)

echo.
echo ============================================
echo Installation completed successfully!
echo ============================================
echo.
echo You can now:
echo 1. Run start.bat to launch PySurf Browser
echo 2. Run create_shortcuts.bat to add shortcuts
echo.
pause
