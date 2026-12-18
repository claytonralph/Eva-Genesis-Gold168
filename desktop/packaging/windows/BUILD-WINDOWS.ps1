# Run on Windows from a pristine verified source extraction.
# Requires locally installed CPython 3.11+ with Tk and PyInstaller in that same Python.
# No package installation, network request, signing, or publication is performed.
param([Parameter(Mandatory=$true)][string]$OutputDirectory, [string]$PythonExecutable)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$out = [IO.Path]::GetFullPath($OutputDirectory)
if ($out.TrimEnd('\') -eq $root -or $out.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Use an output directory outside the source tree.' }
if (Test-Path $out) { throw 'Use a new output directory (must not exist).' }
if (-not $PythonExecutable) {
    if ($env:GOLD168_PYTHON) { $PythonExecutable=$env:GOLD168_PYTHON }
    else {
        if (-not (Get-Command py -ErrorAction SilentlyContinue)) { throw 'Set GOLD168_PYTHON to the selected Python executable.' }
        $PythonExecutable=(& py -3 -B -c "import sys; print(sys.executable)")
        if ($LASTEXITCODE -ne 0) { throw 'Python discovery failed.' }
    }
}
$PythonExecutable=(Resolve-Path -LiteralPath $PythonExecutable).Path
if (-not (Test-Path -LiteralPath $PythonExecutable -PathType Leaf)) { throw 'Selected Python executable missing.' }
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Command failed: $LASTEXITCODE" } }
Push-Location $root
try {
    & $PythonExecutable -B scripts/verify_package.py; Check-Exit
    New-Item -ItemType Directory -Path $out | Out-Null
    & $PythonExecutable -B scripts/native_preflight.py (Join-Path $out 'native-preflight.json') $out; Check-Exit
    $env:PYTHONDONTWRITEBYTECODE='1'
    & $PythonExecutable -B scripts/qualify_native_source.py (Join-Path $out 'source-suites'); Check-Exit
    & $PythonExecutable -B scripts/verify_package.py; Check-Exit
    & $PythonExecutable -B -c "import json,sys,platform,tkinter,PyInstaller,zlib; print(json.dumps(dict(python=sys.version,platform=platform.platform(),tk=tkinter.TkVersion,pyinstaller=PyInstaller.__version__,zlib=zlib.ZLIB_RUNTIME_VERSION)))" | Set-Content -Encoding UTF8 (Join-Path $out 'build-toolchain.json'); Check-Exit
    & $PythonExecutable -B -m PyInstaller --noconfirm --clean --windowed --onedir --name GOLD168 --icon (Join-Path $root 'assets/gold168.ico') --add-data ((Join-Path $root 'handover') + ';handover') --add-data ((Join-Path $root 'assets') + ';assets') --distpath (Join-Path $out 'dist') --workpath (Join-Path $out 'work') --specpath $out (Join-Path $root 'main.py'); Check-Exit
    $exe = Join-Path $out 'dist\GOLD168\GOLD168.exe'
    if (-not (Test-Path $exe)) { throw 'Expected executable missing.' }
    $bundle = Join-Path $out 'dist\GOLD168'
    Copy-Item -LiteralPath (Join-Path $root 'licensing') -Destination (Join-Path $bundle 'licensing') -Recurse
    & $PythonExecutable -B scripts/collect_runtime_notices.py (Join-Path $bundle 'licensing/runtime-notices') --bundle $bundle; Check-Exit
    $manifest = Join-Path $out 'PORTABLE-SHA256SUMS.txt'
    & $PythonExecutable -B scripts/bundle_gate.py snapshot $bundle $manifest; Check-Exit
    $report = Join-Path $out 'packaged-qualification.json'
    $proc = Start-Process -FilePath $exe -ArgumentList @('--qualification-report', ('"' + $report + '"')) -PassThru
    if (-not $proc.WaitForExit(180000)) { $proc.Kill(); throw 'Packaged GUI qualification timed out.' }
    if ($proc.ExitCode -ne 0 -or -not (Test-Path $report)) { throw "Packaged GUI qualification failed (exit $($proc.ExitCode))." }
    & $PythonExecutable -B scripts/bundle_gate.py verify $bundle $manifest $report --kind pyinstaller --receipt (Join-Path $out 'bundle-gate.json'); Check-Exit
    & $PythonExecutable -B scripts/archive_portable.py $bundle (Join-Path $out 'GOLD168-1.0-Windows-Portable.zip'); Check-Exit
    & $PythonExecutable -B scripts/bundle_gate.py verify $bundle $manifest $report --kind pyinstaller; Check-Exit
    & $PythonExecutable -B scripts/verify_package.py; Check-Exit
    Get-FileHash -Algorithm SHA256 $exe | Format-List
    Write-Host "Packaged GUI automated checks passed. Manual scaling, clean-machine and installer qualification still required."
} finally { Pop-Location }
