@echo off
setlocal
cd /d "%~dp0"
if exist "%USERPROFILE%\AppData\Local\Python\pythoncore-3.14-64\python.exe" (
  "%USERPROFILE%\AppData\Local\Python\pythoncore-3.14-64\python.exe" -B menu.py %1
  goto done
)
py -3 -c "import tkinter" >nul 2>&1
if not errorlevel 1 (
  py -3 -B menu.py %1
  goto done
)
python -c "import tkinter" >nul 2>&1
if not errorlevel 1 (
  python -B menu.py %1
  goto done
)
echo Install Python 3 with Tcl/Tk from python.org or open index.html.
pause
exit /b 1
:done
if errorlevel 1 pause
