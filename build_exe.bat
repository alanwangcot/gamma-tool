@echo off
setlocal

cd /d "%~dp0"

set "PYTHON=.venv\Scripts\python.exe"

if not exist "%PYTHON%" (
    echo [ERROR] Python virtual environment not found: %PYTHON%
    echo Please create .venv first.
    pause
    exit /b 1
)

echo [1/2] Installing build dependencies...
"%PYTHON%" -m pip install pyinstaller
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)

echo [2/2] Building standalone EXE...
"%PYTHON%" -m PyInstaller --noconfirm --clean --onefile --windowed --name gamma-tool --icon "icon.ico" --add-data "icon.ico;." main.py
if errorlevel 1 (
    echo [ERROR] Build failed.
    pause
    exit /b 1
)

if exist "presets.json" copy /Y "presets.json" "dist\presets.json" >nul

echo.
echo Build complete.
echo Output: %cd%\dist\gamma-hotkey.exe
pause
