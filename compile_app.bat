@echo off
echo ========================================
echo Compiling Quanta Studio (desktop .exe)
echo ========================================
echo.

cd /d "%~dp0"

if not exist .venv (
    echo ERROR: Virtual environment not found!
    echo Please run setup.bat first to set up the project.
    pause
    exit /b 1
)

echo Activating virtual environment...
call .venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

echo Checking build dependencies...
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
    if errorlevel 1 (
        echo ERROR: Failed to install PyInstaller
        pause
        exit /b 1
    )
)

if not exist QuantaStudio.spec (
    echo ERROR: QuantaStudio.spec not found!
    pause
    exit /b 1
)

if not exist desktop\start_app.ps1 (
    echo ERROR: desktop\start_app.ps1 not found!
    echo The desktop exe reuses the same launcher as start_app.bat.
    pause
    exit /b 1
)

if not exist desktop\quanta_studio.py (
    echo ERROR: desktop\quanta_studio.py not found!
    pause
    exit /b 1
)

echo Building frontend from TypeScript before packaging...
python scripts\ensure_frontend.py --force
if errorlevel 1 (
    echo ERROR: Frontend build failed. Install Node.js 18+ and re-run setup.bat
    pause
    exit /b 1
)

echo Cleaning previous desktop build artifacts...
if exist build\QuantaStudio rmdir /s /q build\QuantaStudio
if exist dist\QuantaStudio.exe del /f /q dist\QuantaStudio.exe

echo.
echo Building dist\QuantaStudio.exe ^(same shell as start_app.bat^)...
echo.
pyinstaller QuantaStudio.spec
if errorlevel 1 (
    echo.
    echo ERROR: Quanta Studio desktop build failed!
    pause
    exit /b 1
)

echo Copying config.json beside the executable...
if exist config.json (
    copy /Y config.json dist\config.json >nul
) else (
    echo WARNING: config.json not found in project root
)

if exist resources\quanta.ico (
    if not exist dist\resources mkdir dist\resources
    copy /Y resources\quanta.ico dist\resources\quanta.ico >nul
) else (
    echo WARNING: resources\quanta.ico not found
)

echo.
echo ========================================
echo Desktop build completed successfully!
echo ========================================
echo.
echo Run:     dist\QuantaStudio.exe
echo Config:  dist\config.json
echo Icon:    dist\resources\quanta.ico
echo.
echo Behavior matches start_app.bat ^(splash, tray, borderless WebView2, Start menu shortcut^).
echo Requires Microsoft Edge WebView2 runtime on the target PC.
echo This build does not replace compile.bat / dist\QuantumIDE.exe ^(console server^).
echo.
pause
