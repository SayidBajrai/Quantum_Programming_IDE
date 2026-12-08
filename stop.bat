@echo off
setlocal EnableDelayedExpansion

echo ========================================
echo Stopping Quantum Programming IDE Server
echo ========================================
echo.

set "PORT=5010"
set "FOUND=0"
set "PIDFILE=%TEMP%\quanta-stop-pid.txt"

for /f "tokens=5" %%P in ('netstat -ano ^| findstr "LISTENING" ^| findstr ":%PORT% "') do (
    call :kill_listener %%P
)

netstat -ano | findstr "LISTENING" | findstr ":%PORT% " >nul 2>&1
if errorlevel 1 (
    if "%FOUND%"=="0" (
        echo Nothing is listening on port %PORT%.
    ) else (
        echo.
        echo Port %PORT% is free.
    )
    exit /b 0
)

echo.
echo ERROR: Port %PORT% is still in use.
exit /b 1

:kill_listener
set "LISTEN_PID=%~1"
if defined SEEN_%LISTEN_PID% exit /b 0
set "SEEN_%LISTEN_PID%=1"
set "FOUND=1"

REM start.bat uses Flask's debug reloader. That python parent restarts the
REM listener, so stop the parent when the listener was spawned by python.
set "TARGET=%LISTEN_PID%"
set "QUANTA_LISTEN_PID=%LISTEN_PID%"
powershell -NoProfile -Command "$proc = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $env:QUANTA_LISTEN_PID) -ErrorAction SilentlyContinue; $target = [int]$env:QUANTA_LISTEN_PID; if ($proc) { $parent = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $proc.ParentProcessId) -ErrorAction SilentlyContinue; if ($parent -and $parent.Name -like 'python*') { $target = [int]$parent.ProcessId } }; Set-Content -LiteralPath $env:TEMP\quanta-stop-pid.txt -Value $target -Encoding ascii" >nul 2>&1
if exist "%PIDFILE%" set /p TARGET=<"%PIDFILE%"
if exist "%PIDFILE%" del /q "%PIDFILE%" >nul 2>&1

if defined KILLED_!TARGET! exit /b 0
set "KILLED_!TARGET!=1"

echo Stopping PID !TARGET! on port %PORT%...
taskkill /F /T /PID !TARGET! >nul 2>&1
if errorlevel 1 echo Warning: could not stop PID !TARGET!.
exit /b 0
