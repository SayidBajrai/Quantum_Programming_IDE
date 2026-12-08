@echo off
setlocal EnableExtensions
cd /d "%~dp0"

rem Quanta Studio desktop launcher.
rem Opens the IDE as an app window, keeps the console hidden, and stops
rem the local server when that window closes.

if /I "%~1"=="__RUN__" goto run

set "VBS=%TEMP%\QuantaStudio-%RANDOM%%RANDOM%.vbs"
>"%VBS%" echo Set sh = CreateObject("Wscript.Shell")
>>"%VBS%" echo sh.Run "cmd /d /c " ^& Chr(34) ^& "%~f0" ^& Chr(34) ^& " __RUN__", 0, False
wscript //nologo "%VBS%"
set "WERR=%ERRORLEVEL%"
del /f /q "%VBS%" >nul 2>&1
if not "%WERR%"=="0" goto run
exit /b 0

:run
set "QUANTA_ROOT=%~dp0"
if not exist "%~dp0desktop\start_app.ps1" (
    echo ERROR: desktop\start_app.ps1 not found.
    exit /b 1
)
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File "%~dp0desktop\start_app.ps1"
exit /b %ERRORLEVEL%
