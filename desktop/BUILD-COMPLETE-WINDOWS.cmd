@echo off
setlocal
cd /d "%~dp0"
if not defined USERPROFILE (
  echo USERPROFILE is not defined. Run from a normal Windows user account.
  pause
  exit /b 1
)
set "OUT=%USERPROFILE%\GOLD168-complete-%RANDOM%-%RANDOM%"
set "LOG=%OUT%.log"
echo GOLD168 1.1 Prototype - Portable and graphical installer build
echo Requires local CPython, Tk, cryptography, PyInstaller and Inno Setup. No downloads.
echo Output: %OUT%
if "%~1"=="" (
  powershell.exe -NoProfile -File "%~dp0packaging\windows\BUILD-COMPLETE.ps1" -OutputDirectory "%OUT%" > "%LOG%" 2>&1
) else (
  powershell.exe -NoProfile -File "%~dp0packaging\windows\BUILD-COMPLETE.ps1" -OutputDirectory "%OUT%" -InnoCompiler "%~1" > "%LOG%" 2>&1
)
set "RC=%ERRORLEVEL%"
type "%LOG%"
if not "%RC%"=="0" (
  echo BUILD FAILED. Keep the log; do not distribute incomplete output.
) else (
  echo Build succeeded. Manual native installation checks remain required.
)
pause
exit /b %RC%
