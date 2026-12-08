@echo off
REM Build frontend/static/js from frontend/src TypeScript.
REM Usage: scripts\build-frontend.bat [--force]
cd /d "%~dp0.."
python "%~dp0ensure_frontend.py" %*
exit /b %ERRORLEVEL%
