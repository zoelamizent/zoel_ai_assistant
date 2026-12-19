@echo off
title Zoel
cd /d "%~dp0"
where python >nul 2>nul || (
  echo Python was not found. Install Python 3.10 or newer from python.org
  echo and tick "Add python.exe to PATH" on the first screen of the installer.
  pause
  exit /b 1
)
python app\zoel_app.py %*
if errorlevel 1 pause
