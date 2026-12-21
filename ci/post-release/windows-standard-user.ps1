param([Parameter(Mandatory=$true)][string]$Work,[Parameter(Mandatory=$true)][string]$ExpectedSid)
$ErrorActionPreference='Stop'
$results=Join-Path $Work 'results'
$summary=[ordered]@{schema='gold168.windows-standard-user-acceptance.v1';status='FAIL';scope='Hosted Windows, real fresh local standard user; silent installer, automated UI qualification, uninstall; not consumer graphical wizard or signing certification';stages=[ordered]@{}}
$install=$null
$failure=$false
function Stage([string]$name){ $summary.stages[$name]='PASS'; Write-Host "PASS $name" }
function Run-Child([string]$exe,[string]$arguments,[int]$ms){
    if([string]::IsNullOrWhiteSpace($arguments)){throw "Missing command line for: $exe"}
    $p=Start-Process -FilePath $exe -ArgumentList $arguments -PassThru
    if(-not $p.WaitForExit($ms)){Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue;throw "Timeout: $exe"}
    if($p.ExitCode -ne 0){throw "Exit $($p.ExitCode): $exe"}
}
try{
    $identity=[Security.Principal.WindowsIdentity]::GetCurrent()
    $principal=New-Object Security.Principal.WindowsPrincipal($identity)
    if($identity.User.Value -ne $ExpectedSid -or $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Not the intended non-admin test account'}
    $summary.identity_sid=$identity.User.Value
    $summary.host=(Get-CimInstance Win32_OperatingSystem).Caption
    $summary.host_build=[Environment]::OSVersion.Version.ToString()
    $summary.standard_user=$true
    $summary.userprofile_environment_before=$env:USERPROFILE
    $profileKey="HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList\$ExpectedSid"
    $summary.profile_registry_present=Test-Path $profileKey
    $summary.profile_hive_loaded=Test-Path "Registry::HKEY_USERS\$ExpectedSid"
    if(-not $summary.profile_registry_present -or -not $summary.profile_hive_loaded){throw 'Real Windows profile registry or user hive unavailable'}
    $profileEntry=Get-ItemProperty $profileKey
    $profile=[Environment]::ExpandEnvironmentVariables($profileEntry.ProfileImagePath)
    $knownProfile=[Environment]::GetFolderPath([Environment+SpecialFolder]::UserProfile)
    $summary.profile_directory=$profile
    $summary.known_profile_directory=$knownProfile
    if(-not $profile -or -not(Test-Path -LiteralPath $profile -PathType Container) -or $knownProfile -ne $profile){throw 'Profile registry and native UserProfile folder disagree'}
    # Set USERPROFILE before Windows expands per-user known-folder registry values.
    # This is the actual loaded profile, independently checked above.
    $env:USERPROFILE=$profile
    $env:USERNAME=$identity.Name.Split('\')[-1]
    $env:USERDOMAIN=$identity.Name.Split('\')[0]
    $env:HOMEDRIVE=[IO.Path]::GetPathRoot($profile).TrimEnd('\')
    $env:HOMEPATH=$profile.Substring($env:HOMEDRIVE.Length)
    $summary.local_environment_before=$env:LOCALAPPDATA
    $summary.roaming_environment_before=$env:APPDATA
    $local=[Environment]::GetFolderPath([Environment+SpecialFolder]::LocalApplicationData,[Environment+SpecialFolderOption]::Create)
    $roaming=[Environment]::GetFolderPath([Environment+SpecialFolder]::ApplicationData,[Environment+SpecialFolderOption]::Create)
    $summary.profile_directory=$profile
    $summary.known_profile_directory=$knownProfile
    $summary.local_application_data=$local
    $summary.roaming_application_data=$roaming
    if(-not $profile -or -not(Test-Path -LiteralPath $profile -PathType Container) -or -not(Test-Path -LiteralPath (Join-Path $profile 'NTUSER.DAT') -PathType Leaf) -or $knownProfile -ne $profile -or -not $local -or -not $local.StartsWith($profile+'\',[StringComparison]::OrdinalIgnoreCase) -or -not $roaming -or -not $roaming.StartsWith($profile+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'Fresh real Windows user profile or known folders unavailable'}
    # Credentialed process startup can inherit environment variables from the parent.
    # Use only Windows-verified real profile and known-folder values, not synthetic paths.
    $env:USERPROFILE=$profile
    $env:LOCALAPPDATA=$local
    $env:APPDATA=$roaming
    $tempFolder=Join-Path $local 'Temp'
    New-Item -ItemType Directory -Path $tempFolder -Force|Out-Null
    $env:TEMP=$tempFolder
    $env:TMP=$tempFolder
    $summary.userprofile_environment=$env:USERPROFILE
    $env:PATH="$env:SystemRoot\System32;$env:SystemRoot"
    Remove-Item Env:PYTHONHOME,Env:PYTHONPATH -ErrorAction SilentlyContinue
    $summary.external_python_on_restricted_path=[bool](Get-Command python.exe -ErrorAction SilentlyContinue)
    if($summary.external_python_on_restricted_path){throw 'Unexpected external Python on restricted path'}
    Stage 'standard_user_and_restricted_path'
    $install=Join-Path $local 'Programs\VTM Labs\GOLD168'
    if(Test-Path $install){throw 'Pre-existing installation'}
    $installer=Join-Path $Work 'GOLD168-1.0-Windows-x64-Setup.exe'
    Run-Child $installer "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG=$results\installer.log" 180000
    if(-not(Test-Path (Join-Path $install 'GOLD168.exe'))){throw 'Default per-user installation is absent'}
    Stage 'silent_per_user_install'
    $portable=Join-Path $Work 'portable\GOLD168'
    $files=@(Get-ChildItem -LiteralPath $portable -Recurse -File)
    if($files.Count -ne 184){throw "Unexpected portable file count: $($files.Count)"}
    foreach($file in $files){
        $relative=$file.FullName.Substring($portable.Length+1)
        $target=Join-Path $install $relative
        if(-not(Test-Path $target -PathType Leaf)){throw "Missing installed file $relative"}
        if((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash){throw "Installed payload mismatch $relative"}
    }
    $summary.installed_file_hashes=$files.Count
    Stage 'installed_payload_sha256'
    $startMenu=[Environment]::GetFolderPath([Environment+SpecialFolder]::Programs)
    $links=@(Get-ChildItem -LiteralPath (Join-Path $startMenu 'GOLD168') -Filter '*.lnk' -Recurse -File)
    if($links.Count -lt 1){throw 'Missing Start Menu shortcut'}
    $shell=New-Object -ComObject WScript.Shell
    $exe=Join-Path $install 'GOLD168.exe'
    $valid=@($links|Where-Object {$shell.CreateShortcut($_.FullName).TargetPath -eq $exe})
    if($valid.Count -lt 1){throw 'Shortcut does not target installed application'}
    Stage 'start_menu_shortcut_target'
    $report=Join-Path $results 'installed-qualification.json'
    Run-Child $exe "--qualification-report $report" 240000
    $q=Get-Content $report -Raw|ConvertFrom-Json
    if($q.status -ne 'PASS' -or -not $q.packaged -or $q.checks.Count -ne 25 -or @($q.checks|Where-Object {$_.pass -ne $true}).Count -ne 0 -or $q.fixture_results.passed -ne 900 -or $q.fixture_results.failed -ne 0){throw 'Packaged qualification failed'}
    if(@($q.fixture_results.results).Count -ne 900 -or @($q.fixture_results.results|Select-Object -ExpandProperty id -Unique).Count -ne 900 -or @($q.fixture_results.results|Where-Object {$_.passed -ne $true}).Count -ne 0){throw 'Fixture receipt membership or individual outcomes invalid'}
    $summary.named_checks=$q.checks.Count
    $summary.fixture_passed=$q.fixture_results.passed
    Stage 'automated_installed_gui_qualification'
}catch{
    $summary.error=$_.Exception.Message
    Write-Host "FAIL $($summary.error)"
    $failure=$true
}finally{
    try{
        if($install -and (Test-Path (Join-Path $install 'GOLD168.exe'))){
            $uninstall=Join-Path $install 'unins000.exe'
            if(-not(Test-Path $uninstall)){throw 'Uninstaller is missing'}
            Run-Child $uninstall "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /LOG=$results\uninstaller.log" 180000
            if(Test-Path (Join-Path $install 'GOLD168.exe')){throw 'Installed executable remains'}
            if($startMenu -and (Test-Path (Join-Path $startMenu 'GOLD168')) -and @(Get-ChildItem -LiteralPath (Join-Path $startMenu 'GOLD168') -Filter '*.lnk' -Recurse -File).Count){throw 'Start menu shortcut remains'}
            Stage 'silent_uninstall_and_shortcut_removal'
        }else{throw 'Installation not present; uninstall not demonstrated'}
    }catch{
        $summary.uninstall_error=$_.Exception.Message
        Write-Host "FAIL uninstall: $($summary.uninstall_error)"
        $failure=$true
    }
    if(-not $failure){$summary.status='PASS'}
    $summary|ConvertTo-Json -Depth 8|Set-Content -Encoding UTF8 (Join-Path $results 'summary.json')
}
if($failure){exit 1}else{exit 0}
