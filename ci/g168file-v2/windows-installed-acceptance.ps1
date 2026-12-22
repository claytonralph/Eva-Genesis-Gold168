param([Parameter(Mandatory=$true)][string]$BuildDirectory)
$ErrorActionPreference='Stop'
$build=(Resolve-Path -LiteralPath $BuildDirectory).Path
$out=Join-Path $build 'installed-acceptance'
New-Item -ItemType Directory -Path $out | Out-Null
$install=Join-Path $env:LOCALAPPDATA 'Programs\VTM Labs\GOLD168'
$shortcut=Join-Path ([Environment]::GetFolderPath([Environment+SpecialFolder]::Programs)) 'GOLD168'
$receipt=[ordered]@{schema='gold168.hosted-installed-acceptance.v1';status='FAIL';platform='Windows';scope='Fresh hosted runner account, not separately authenticated standard user; silent install, run, remove';stages=[ordered]@{}}
$owned=$false
$failed=$false
function Run-Child([string]$exe,[string]$argLine) {
    $p=Start-Process -FilePath $exe -ArgumentList $argLine -PassThru
    if(-not $p.WaitForExit(240000)){Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue;throw "Timed out: $exe"}
    if($p.ExitCode -ne 0){throw "Exit $($p.ExitCode): $exe"}
}
try {
    if((Test-Path -LiteralPath $install) -or (Test-Path -LiteralPath $shortcut)){throw 'Pre-existing installation or shortcut; will not overwrite'}
    $identity=[Security.Principal.WindowsIdentity]::GetCurrent()
    $principal=New-Object Security.Principal.WindowsPrincipal($identity)
    $receipt.runner_account_is_admin=$principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    $exe=Join-Path $build 'installer\GOLD168-1.1-Prototype-Setup.exe'
    $receipt.installer_sha256=(Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant()
    $owned=$true
    Run-Child $exe ('/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG="'+(Join-Path $out 'installer.log')+'"')
    $installedExe=Join-Path $install 'GOLD168.exe'
    if(-not(Test-Path -LiteralPath $installedExe -PathType Leaf)){throw 'Default per-user installation is absent'}
    $receipt.stages.silent_install='PASS'
    $count=0
    foreach($line in (Get-Content -LiteralPath (Join-Path $build 'PORTABLE-SHA256SUMS.txt'))){
        if($line -notmatch '^([a-f0-9]{64})  (.+)$'){throw 'Invalid manifest row'}
        $hash=$Matches[1];$rel=$Matches[2]
        $path=Join-Path $install ($rel.Replace('/','\'))
        if(-not(Test-Path -LiteralPath $path -PathType Leaf)){throw "Missing installed file: $rel"}
        if((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() -ne $hash){throw "Installed payload mismatch: $rel"}
        $count++
    }
    if($count -eq 0){throw 'Empty portable manifest'}
    $receipt.installed_file_hashes=$count
    $receipt.stages.installed_payload_sha256='PASS'
    $links=@(Get-ChildItem -LiteralPath $shortcut -Filter '*.lnk' -Recurse -File)
    $shell=New-Object -ComObject WScript.Shell
    if(-not @($links|Where-Object {$shell.CreateShortcut($_.FullName).TargetPath -eq $installedExe}).Count){throw 'Start menu shortcut absent'}
    $receipt.stages.shortcut_target='PASS'
    $report=Join-Path $out 'installed-qualification.json'
    $oldPath=$env:PATH
    try {
        $env:PATH="$env:SystemRoot\System32;$env:SystemRoot"
        Run-Child $installedExe ('--qualification-report "'+$report+'"')
    } finally { $env:PATH=$oldPath }
    $q=Get-Content -LiteralPath $report -Raw|ConvertFrom-Json
    if($q.status -ne 'PASS' -or -not $q.packaged -or $q.checks.Count -ne 25 -or @($q.checks|Where-Object {$_.pass -ne $true}).Count -ne 0 -or $q.fixture_results.passed -ne 900 -or $q.fixture_results.failed -ne 0){throw 'Installed app qualification failed'}
    if(@($q.fixture_results.results).Count -ne 900 -or @($q.fixture_results.results|Select-Object -ExpandProperty id -Unique).Count -ne 900){throw 'Fixture membership invalid'}
    $receipt.fixture_passed=$q.fixture_results.passed
    $receipt.named_checks=$q.checks.Count
    $receipt.stages.installed_application='PASS'
} catch {$receipt.error=$_.Exception.Message;$failed=$true;Write-Host "FAIL: $($receipt.error)"}
finally {
    if($owned){
        try {
            $uninstall=Join-Path $install 'unins000.exe'
            if(-not(Test-Path -LiteralPath $uninstall -PathType Leaf)){throw 'Uninstaller is missing'}
            Run-Child $uninstall ('/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG="'+(Join-Path $out 'uninstaller.log')+'"')
            if(Test-Path -LiteralPath (Join-Path $install 'GOLD168.exe')){throw 'App remains after uninstall'}
            if((Test-Path -LiteralPath $shortcut) -and @(Get-ChildItem -LiteralPath $shortcut -Filter '*.lnk' -Recurse -File).Count){throw 'Shortcut remains after uninstall'}
            $receipt.stages.uninstall='PASS'
        }catch{$receipt.uninstall_error=$_.Exception.Message;$failed=$true}
    }
    if(-not $failed){$receipt.status='PASS'}
    $receipt|ConvertTo-Json -Depth 6|Set-Content -Encoding UTF8 (Join-Path $out 'summary.json')
    $receipt|ConvertTo-Json -Depth 6|Write-Host
}
if($failed){exit 1}
