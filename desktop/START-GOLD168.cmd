@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto usepython
py -3 -B -c "import sys, tkinter; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
if errorlevel 1 goto usepython
py -3 -B main.py
set "RC=%ERRORLEVEL%"
goto result
:usepython
where python >nul 2>nul
if errorlevel 1 goto missing
python -B -c "import sys, tkinter; sys.exit(0 if sys.version_info >= (3,11) else 1)" >nul 2>nul
if errorlevel 1 goto missing
python -B main.py
set "RC=%ERRORLEVEL%"
:result
if "%RC%"=="0" exit /b 0
echo GOLD168 exited with error %RC%. Keep this window and report the error above.
pause
exit /b %RC%
:missing
echo GOLD168 needs Python 3.11 or newer with Tcl/Tk enabled. Install it and try again.
pause
exit /b 1
