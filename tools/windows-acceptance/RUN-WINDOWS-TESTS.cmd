@echo off
setlocal DisableDelayedExpansion
set "APP=%LOCALAPPDATA%\Programs\VTM Labs\GOLD168-1.0-Test"
if not exist "%APP%\python-path.txt" goto missing
set "PYGUI="
set /p "PYGUI="<"%APP%\python-path.txt"
if not defined PYGUI goto missing
for %%I in ("%PYGUI%") do set "PY=%%~dpIpython.exe"
if not exist "%PY%" goto missing
"%PY%" -I -B "%~dp0check_installed.py" "%APP%\source"
set "RESULT=%ERRORLEVEL%"
echo Exit code: %RESULT%
pause
exit /b %RESULT%
:missing
echo Cannot locate GOLD168 test installation or its Python interpreter.
pause
exit /b 1
