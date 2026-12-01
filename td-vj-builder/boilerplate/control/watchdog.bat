@echo off
title VIGILANTE - TouchDesigner
cd /d "%~dp0"
where python >nul 2>nul && (python watchdog.py) || (py watchdog.py)
pause
