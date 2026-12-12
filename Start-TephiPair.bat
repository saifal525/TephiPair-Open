@echo off
setlocal
cd /d "%~dp0"
py -3.12 -c "import tkinter" >nul 2>&1
if not errorlevel 1 (
  py -3.12 bootstrap.py %*
) else (
  python -c "import tkinter,sys;assert sys.version_info[:2]==(3,12)" >nul 2>&1
  if errorlevel 1 (
    echo Please install Python 3.12 with Tcl/Tk from https://www.python.org/downloads/
    pause
    exit /b 1
  )
  python bootstrap.py %*
)
if errorlevel 1 (
 echo Setup or launch failed. Check the README troubleshooting guide.
 pause
 exit /b 1
)
