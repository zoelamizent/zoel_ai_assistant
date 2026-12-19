@echo off
rem Creates a "Zoel" shortcut on your desktop that starts Zoel without a black window.
cd /d "%~dp0"
set "PYW="
for /f "usebackq delims=" %%P in (`python -c "import sys;print(sys.executable.replace('python.exe','pythonw.exe'))"`) do set "PYW=%%P"
if not defined PYW goto nopython
if not exist "%PYW%" goto nopython
powershell -NoProfile -ExecutionPolicy Bypass -Command "$d=[Environment]::GetFolderPath('Desktop'); $s=(New-Object -ComObject WScript.Shell).CreateShortcut(\"$d\Zoel.lnk\"); $s.TargetPath='%PYW%'; $s.Arguments='\"%CD%\app\zoel_app.py\"'; $s.WorkingDirectory='%CD%'; $s.IconLocation='%CD%\app\ui\zoel.ico'; $s.Description='Zoel AI assistant'; $s.Save()"
if errorlevel 1 (
  echo Could not create the shortcut.
  pause
  exit /b 1
)
echo A Zoel shortcut is now on your desktop. Double-click it to start Zoel.
pause
exit /b 0
:nopython
echo Python was not found. Install Python 3.10 or newer from python.org
echo and tick "Add python.exe to PATH" on the first screen of the installer.
pause
exit /b 1
