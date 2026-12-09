@echo off
setlocal EnableExtensions
echo ========================================
echo Quantum Programming IDE Setup
echo ========================================
echo.

REM Always run from the folder that contains this script (works from any cwd / shortcut)
cd /d "%~dp0"

REM Safer logs on non-English Windows installs
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8

REM ---------------------------------------------------------------------------
REM Resolve Python: prefer `python`, then the Windows `py -3` launcher
REM ---------------------------------------------------------------------------
set "USE_PY_LAUNCHER=0"
python -c "import sys" >nul 2>&1
if errorlevel 1 (
    py -3 -c "import sys" >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Python is not installed or not in PATH
        echo Install Python 3.10 or higher from https://www.python.org/
        echo During setup, enable "Add python.exe to PATH".
        pause
        exit /b 1
    )
    set "USE_PY_LAUNCHER=1"
)

if "%USE_PY_LAUNCHER%"=="1" (
    for /f "tokens=*" %%V in ('py -3 --version 2^>^&1') do echo Found %%V
    py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"
) else (
    for /f "tokens=*" %%V in ('python --version 2^>^&1') do echo Found %%V
    python -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"
)
if errorlevel 1 (
    echo ERROR: Python 3.10 or higher is required
    echo Please upgrade from https://www.python.org/
    pause
    exit /b 1
)
echo.

REM ---------------------------------------------------------------------------
REM Resolve Node.js / npm early (frontend TypeScript + Monaco)
REM ---------------------------------------------------------------------------
where node >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Install Node.js 18+ from https://nodejs.org/ then re-run setup.bat
    pause
    exit /b 1
)
where npm >nul 2>&1
if errorlevel 1 (
    echo ERROR: npm was not found even though node is installed
    echo Reinstall Node.js from https://nodejs.org/ ^(includes npm^) then re-run setup.bat
    pause
    exit /b 1
)
for /f "tokens=*" %%V in ('node --version 2^>^&1') do echo Found Node.js %%V
echo.

REM Check required project files
if not exist "backend\requirements.txt" (
    echo ERROR: requirements.txt not found at backend\requirements.txt
    echo Current directory: %CD%
    echo Please ensure you are running this script from the project root directory.
    pause
    exit /b 1
)
if not exist "package.json" (
    echo ERROR: package.json not found
    echo Current directory: %CD%
    pause
    exit /b 1
)
if not exist "scripts\ensure_frontend.py" (
    echo ERROR: scripts\ensure_frontend.py not found
    echo Current directory: %CD%
    pause
    exit /b 1
)

REM ---------------------------------------------------------------------------
REM Create virtual environment
REM ---------------------------------------------------------------------------
echo Creating virtual environment...
if exist .venv (
    echo Virtual environment already exists. Removing old one...
    rmdir /s /q .venv 2>nul
    if exist .venv (
        echo ERROR: Could not remove .venv
        echo Close any running Quanta Studio / Flask server ^(stop.bat^), then re-run setup.bat
        pause
        exit /b 1
    )
)

if "%USE_PY_LAUNCHER%"=="1" (
    py -3 -m venv .venv
) else (
    python -m venv .venv
)
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    echo Tip: ensure the "venv" module is available ^(reinstall Python and include pip/venv^)
    pause
    exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Virtual environment was created but .venv\Scripts\python.exe is missing
    pause
    exit /b 1
)

echo Virtual environment created!
echo.

REM Use the venv interpreter directly (more reliable than activate.bat on other PCs)
set "VENV_PY=%CD%\.venv\Scripts\python.exe"

echo Upgrading pip...
"%VENV_PY%" -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: Failed to upgrade pip
    pause
    exit /b 1
)

echo Installing Python dependencies...
echo Installing from: %CD%\backend\requirements.txt
"%VENV_PY%" -m pip install -r "backend\requirements.txt"
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    echo Please check that backend\requirements.txt exists and is readable.
    echo Also check your internet connection ^(packages are downloaded from PyPI^).
    pause
    exit /b 1
)

echo.
echo Building frontend from TypeScript...
"%VENV_PY%" scripts\ensure_frontend.py --force
if errorlevel 1 (
    echo ERROR: Frontend TypeScript build failed
    echo Ensure Node.js 18+ is installed and that package-lock.json is present, then re-run setup.bat
    pause
    exit /b 1
)

echo.
echo ========================================
echo Setup completed successfully!
echo ========================================
echo.
echo To start the server, run: start.bat
echo Then open http://127.0.0.1:5010/home
echo.
pause
endlocal
