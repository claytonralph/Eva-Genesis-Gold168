@echo off
setlocal
cd /d "%~dp0"
if not defined USERPROFILE (
  echo USERPROFILE is not defined. Run from a normal Windows user account.
  pause
  exit /b 1
)
set "OUT=%USERPROFILE%\GOLD168-build-%RANDOM%-%RANDOM%"
set "LOG=%OUT%.log"
echo GOLD168 1.1 - Native Windows build and automated qualification
echo Requires existing CPython 3.11+ with Tk, cryptography and PyInstaller. No downloads.
echo Output: %OUT%
echo Log: %LOG%
powershell.exe -NoProfile -File "%~dp0packaging\windows\BUILD-WINDOWS.ps1" -OutputDirectory "%OUT%" > "%LOG%" 2>&1
set "RC=%ERRORLEVEL%"
type "%LOG%"
if not "%RC%"=="0" (
  echo BUILD OR QUALIFICATION FAILED. Keep the log; do not distribute the output.
) else (
  echo Automated build and qualification succeeded. Manual native checks remain required.
)
pause
exit /b %RC%
