# Compile only an already qualified Windows bundle; no automatic install/sign/publish.
param([Parameter(Mandatory=$true)][string]$BuildDirectory,
      [Parameter(Mandatory=$true)][string]$InnoCompiler, [string]$PythonExecutable)
$ErrorActionPreference='Stop'
$root=(Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$build=(Resolve-Path $BuildDirectory).Path
$bundle=Join-Path $build 'dist\GOLD168'
$manifest=Join-Path $build 'PORTABLE-SHA256SUMS.txt'
$report=Join-Path $build 'packaged-qualification.json'
$gateScript=Join-Path $root 'scripts/bundle_gate.py'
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
& $PythonExecutable -B (Join-Path $root 'scripts/verify_package.py')
if ($LASTEXITCODE -ne 0) { throw 'Source verification failed.' }
& $PythonExecutable -B $gateScript verify $bundle $manifest $report --kind pyinstaller
if ($LASTEXITCODE -ne 0) { throw 'Bundle qualification gate failed.' }
$out=Join-Path $build 'installer'
if (Test-Path $out) { throw 'Installer output already exists.' }
New-Item -ItemType Directory -Path $out | Out-Null
$compiler=(Resolve-Path $InnoCompiler).Path
$recipe=Join-Path $PSScriptRoot 'GOLD168.iss'
& $compiler "/DAppSource=$bundle" "/DOutputPath=$out" $recipe
if ($LASTEXITCODE -ne 0) { throw "Installer compilation failed: $LASTEXITCODE" }
$installer=Join-Path $out 'GOLD168-1.0-Prototype-Setup.exe'
if (-not (Test-Path $installer)) { throw 'Expected installer absent.' }
& $PythonExecutable -B $gateScript verify $bundle $manifest $report --kind pyinstaller
if ($LASTEXITCODE -ne 0) { throw 'Bundle changed during installer compilation; do not use the installer.' }
Get-FileHash -Algorithm SHA256 $installer | Format-List
Write-Host 'Installer compiled. Physical installation, launch and uninstall tests remain required.'
