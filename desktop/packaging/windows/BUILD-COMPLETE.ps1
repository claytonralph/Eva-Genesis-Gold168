# Build and qualify portable application, then compile the gated installer.
# Native Windows execution required. No downloads, signing or publication.
param([Parameter(Mandatory=$true)][string]$OutputDirectory,
      [string]$InnoCompiler, [string]$PythonExecutable)
$ErrorActionPreference='Stop'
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
if (-not $InnoCompiler) {
    $candidates=@()
    if ($env:LOCALAPPDATA) { $candidates+=(Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe') }
    if (${env:ProgramFiles(x86)}) { $candidates+=(Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe') }
    if ($env:ProgramFiles) { $candidates+=(Join-Path $env:ProgramFiles 'Inno Setup 6\ISCC.exe') }
    $InnoCompiler=$candidates | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
}
if (-not $InnoCompiler -or -not (Test-Path -LiteralPath $InnoCompiler -PathType Leaf)) { throw 'Inno Setup compiler not found. Install an approved local copy or supply -InnoCompiler explicitly.' }
$compiler=(Resolve-Path -LiteralPath $InnoCompiler).Path
& (Join-Path $PSScriptRoot 'BUILD-WINDOWS.ps1') -OutputDirectory $OutputDirectory -PythonExecutable $PythonExecutable
& (Join-Path $PSScriptRoot 'BUILD-INSTALLER.ps1') -BuildDirectory $OutputDirectory -InnoCompiler $compiler -PythonExecutable $PythonExecutable
$setup=Join-Path $OutputDirectory 'installer\GOLD168-1.0-Prototype-Setup.exe'
if (-not (Test-Path -LiteralPath $setup -PathType Leaf)) { throw 'Installer not found after build.' }
Write-Host "Portable and installer build workflow finished: $OutputDirectory"
Write-Host 'Manual clean-machine installation, uninstall and native UI qualification are still required.'
