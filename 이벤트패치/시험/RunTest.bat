@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0test_ps51.ps1"
echo.
echo Result saved to result.txt
pause
