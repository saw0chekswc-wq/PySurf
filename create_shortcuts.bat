@echo off
title PySurf Browser - Create Shortcuts
cls
echo ============================================
echo    PySurf Browser - Create Shortcuts
echo ============================================
echo.

set SCRIPT_DIR=%~dp0
set ICON_PATH=%SCRIPT_DIR%pysurf\Icons\PySurf_Icon.ico
set START_MENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs
set DESKTOP=%USERPROFILE%\Desktop

REM Check if icon exists
if not exist "%ICON_PATH%" (
    echo ERROR: Icon file not found!
    echo Expected: %ICON_PATH%
    pause
    exit /b 1
)

echo Creating shortcuts...
echo.

REM Create Start Menu shortcut
echo [1/2] Creating Start Menu shortcut...
powershell -Command "$WS = New-Object -ComObject WScript.Shell; $SC = $WS.CreateShortcut('%START_MENU%\PySurf Browser.lnk'); $SC.TargetPath = 'pythonw.exe'; $SC.Arguments = '\"%SCRIPT_DIR%PySurf.pyw\"'; $SC.WorkingDirectory = '%SCRIPT_DIR%'; $SC.IconLocation = '%ICON_PATH%'; $SC.Description = 'PySurf Web Browser'; $SC.Save()"

if errorlevel 1 (
    echo [FAIL] Could not create Start Menu shortcut
) else (
    echo [OK] Start Menu shortcut created!
)

echo.

REM Ask for Desktop shortcut
set /p DESKTOP_CHOICE="[2/2] Create Desktop shortcut? (Y/N): "
if /i "%DESKTOP_CHOICE%"=="Y" (
    powershell -Command "$WS = New-Object -ComObject WScript.Shell; $SC = $WS.CreateShortcut('%DESKTOP%\PySurf Browser.lnk'); $SC.TargetPath = 'pythonw.exe'; $SC.Arguments = '\"%SCRIPT_DIR%PySurf.pyw\"'; $SC.WorkingDirectory = '%SCRIPT_DIR%'; $SC.IconLocation = '%ICON_PATH%'; $SC.Description = 'PySurf Web Browser'; $SC.Save()"
    
    if errorlevel 1 (
        echo [FAIL] Could not create Desktop shortcut
    ) else (
        echo [OK] Desktop shortcut created!
    )
)

echo.
echo ============================================
echo Shortcuts created successfully!
echo ============================================
echo.
echo You can now launch PySurf from:
echo - Start Menu
if /i "%DESKTOP_CHOICE%"=="Y" (
    echo - Desktop
)
echo - Or double-click PySurf.pyw
echo.
pause
