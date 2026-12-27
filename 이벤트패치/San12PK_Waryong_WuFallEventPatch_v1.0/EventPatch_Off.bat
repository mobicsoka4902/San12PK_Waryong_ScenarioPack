@echo off
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0event_patch.ps1" -Mode Off %*
pause
