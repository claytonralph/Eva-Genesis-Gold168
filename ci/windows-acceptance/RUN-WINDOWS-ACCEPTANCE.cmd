@echo off
setlocal EnableExtensions DisableDelayedExpansion
cd /d "%~dp0"
echo GOLD168 1.0 Prototype - Windows acceptance
set "SETUP=%CD%\GOLD168-1.0-Prototype-Setup.exe"
set "APP=%LOCALAPPDATA%\Programs\VTM Labs\GOLD168"
set "OUT=%CD%\results"
if exist "%APP%\GOLD168.exe" (
  echo STOP: an existing GOLD168 install is present. Use a clean test account or VM.
  goto fail
)
if exist "%OUT%" (
  echo STOP: results already exists. Preserve prior results and use a fresh extracted kit.
  goto fail
)
mkdir "%OUT%" || goto fail
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $expected=(Get-Content -LiteralPath 'installer-sha256.txt' -Raw).Trim(); $actual=(Get-FileHash -Algorithm SHA256 -LiteralPath $env:SETUP).Hash.ToLowerInvariant(); if($actual -ne $expected){throw 'Installer hash mismatch'}; Write-Output $actual | Set-Content (Join-Path $env:OUT 'installer-sha256.txt'); Write-Host 'PASS installer SHA-256'"
if errorlevel 1 goto fail
echo Keep the default destination and use a standard Windows account.
choice /M "Start the graphical installer"
if errorlevel 2 goto fail
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $p=Start-Process -FilePath $env:SETUP -Wait -PassThru; if($p.ExitCode -ne 0){throw ('Installer exit '+$p.ExitCode)}"
if errorlevel 1 goto fail
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $count=0; foreach($row in Get-Content -LiteralPath 'PORTABLE-SHA256SUMS.txt'){if($row -notmatch '^([0-9a-f]{64})  (.+)$'){throw 'Invalid manifest row'}; $hash=$Matches[1]; $name=$Matches[2]; if($name -match '(^/|\:|\\|(^|/)\.\.?(/|$))'){throw 'Invalid manifest path'}; $p=Join-Path $env:APP ($name.Replace('/','\')); if(-not (Test-Path -LiteralPath $p -PathType Leaf)){throw ('Missing installed file '+$name)}; if((Get-FileHash -Algorithm SHA256 -LiteralPath $p).Hash.ToLowerInvariant() -ne $hash){throw ('Installed file hash mismatch '+$name)}; $count++}; if($count -lt 100){throw 'Incomplete manifest'}; ('PASS installed payload hashes: '+$count) | Tee-Object -FilePath (Join-Path $env:OUT 'installed-payload.txt')"
if errorlevel 1 goto fail
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $exe=Join-Path $env:APP 'GOLD168.exe'; $report=Join-Path $env:OUT 'installed-qualification.json'; $arg='--qualification-report '+[char]34+$report+[char]34; $p=Start-Process -FilePath $exe -ArgumentList $arg -PassThru; if(-not $p.WaitForExit(180000)){Stop-Process -Id $p.Id; throw 'Qualification timed out'}; if($p.ExitCode -ne 0){throw ('Application exit '+$p.ExitCode)}; $q=Get-Content -LiteralPath $report -Raw | ConvertFrom-Json; if($q.status -ne 'PASS' -or $q.packaged -ne $true -or $q.checks.Count -ne 25 -or @($q.checks | Where-Object { $_.pass -ne $true }).Count -ne 0 -or $q.fixture_results.passed -ne 900 -or $q.fixture_results.failed -ne 0){throw 'Qualification report did not pass'}; 'PASS 900 fixtures and 25 packaged checks' | Tee-Object -FilePath (Join-Path $env:OUT 'installed-gui.txt'); Set-Content -LiteralPath (Join-Path $env:OUT 'sample.txt') -Value 'Generated GOLD168 test sample only.'"
if errorlevel 1 goto fail
echo AUTOMATED ACCEPTANCE PASS. Complete the manual checklist and uninstall test.
pause
exit /b 0
:fail
echo STOP: automated acceptance did not complete. Return any generated results and record the error.
pause
exit /b 1
