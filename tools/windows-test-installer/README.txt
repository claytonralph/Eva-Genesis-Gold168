HISTORICAL v1.0.0 ONLY: this bootstrap uses the superseded 46.0.4 control dependency and cannot package 1.1.0. Use the native desktop/packaging/windows workflow for 1.1.0. To reproduce the historical bootstrap, check out the matching historical source.

GOLD168 1.0 Prototype Windows test installer

Cross-compiled Windows x64 GUI bootstrap and launcher. Not a standalone native application. Requires an existing 64-bit CPython 3.11+ with Tcl/Tk; 3.13 recommended. Installs the frozen source archive and uses cryptography 46.0.4 as a functional control, downloading it from PyPI into a private venv if needed. No independent security clearance; use non-confidential test files. Native Windows execution and signing remain outstanding.

Build with Go 1.23.2 or compatible, on Linux:
  GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -H windowsgui" -o setup/GOLD168.exe launcher/main.go
  cd setup
  GO111MODULE=off GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -trimpath -ldflags="-s -w -H windowsgui" -o ../GOLD168-1.0-Windows-Test-Setup.exe .

Installation path: %LOCALAPPDATA%\Programs\VTM Labs\GOLD168-1.0-Test
Setup log: %LOCALAPPDATA%\GOLD168-1.0-Setup.log
To remove the test installation, close GOLD168, remove that exact folder and remove the GOLD168 1.0 Prototype (Test) Start menu shortcut. No uninstall registry entry. Failed installation files are preserved for diagnosis; remove only that exact test installation folder before retrying.

Repository build: run python -B tools/windows-test-installer/build.py /path/to/new/Setup.exe from the repository root with Go and Python installed. The wrapper regenerates the source.zip and launcher in a temporary directory, rather than committing binary inputs. The earlier commands above describe the original build steps. Use the separate desktop/packaging/windows workflow for a standalone PyInstaller/Inno Setup application.
