$ErrorActionPreference='Stop'
$work=Join-Path $env:PUBLIC ('G168-'+$env:GITHUB_RUN_ID+'-'+$env:GITHUB_RUN_ATTEMPT)
$art=Join-Path $env:RUNNER_TEMP 'gold168-standard-user-evidence'
$results=Join-Path $work 'results'
New-Item -ItemType Directory -Path $work,$art,$results -Force | Out-Null
$user='g168qa'+$env:GITHUB_RUN_ATTEMPT
$password=[Guid]::NewGuid().ToString('N')+'aA1!'
$secure=ConvertTo-SecureString $password -AsPlainText -Force
$account="$env:COMPUTERNAME\$user"
$created=$false
$heldProfile=$null
$start=Get-Date
$diagnostic=[ordered]@{schema='gold168.windows-profile-launch.v2';host=(Get-CimInstance Win32_OperatingSystem).Caption;launch='direct credentialed process with real profile loading';status='FAIL'}
try {
    python -B ci/post-release/download.py $work GOLD168-1.0-Windows-x64-Setup.exe GOLD168-1.0-Windows-x64-Portable.zip
    if($LASTEXITCODE -ne 0){throw 'Asset verification failed'}
    $diagnostic.release_asset_hashes_verified=$true
    Expand-Archive -LiteralPath (Join-Path $work 'GOLD168-1.0-Windows-x64-Portable.zip') -DestinationPath (Join-Path $work 'portable')
    Copy-Item ci/post-release/windows-standard-user.ps1 (Join-Path $work 'test.ps1')
    $localUser=New-LocalUser -Name $user -Password $secure -Description 'Disposable GOLD168 runner test account'
    $created=$true
    $sid=$localUser.SID.Value
    $diagnostic.target_sid=$sid
    $usersGroup=Get-LocalGroup -SID 'S-1-5-32-545'
    if(-not @(Get-LocalGroupMember -Group $usersGroup.Name|Where-Object {$_.SID.Value -eq $sid}).Count){
        Add-LocalGroupMember -Group $usersGroup.Name -Member $account
    }
    $adminsGroup=Get-LocalGroup -SID 'S-1-5-32-544'
    if(@(Get-LocalGroupMember -Group $adminsGroup.Name|Where-Object {$_.SID.Value -eq $sid}).Count){throw 'Disposable account unexpectedly belongs to Administrators'}
    $diagnostic.not_admin_group_member=$true
    & icacls $work /grant "$($account):(OI)(CI)RX" /T /Q | Out-Null
    if($LASTEXITCODE -ne 0){throw 'Test directory ACL failed'}
    & icacls $results /grant "$($account):(OI)(CI)M" /T /Q | Out-Null
    if($LASTEXITCODE -ne 0){throw 'Results directory ACL failed'}
    # Keep the profile loaded across the child process. If native profile loading
    # is unavailable on a hosted image, let credentialed logon attempt it itself.
    try {
        Add-Type -Path ci/post-release/WindowsProfileSession.cs
        $heldProfile=[Gold168ProfileSession]::new($user,$env:COMPUTERNAME,$password)
        $diagnostic.explicit_profile_load='PASS'
        Write-Host 'Real user profile loaded with Windows userenv API.'
    } catch {
        $diagnostic.explicit_profile_load='FAIL'
        $diagnostic.explicit_profile_error=$_.Exception.Message
        Write-Warning "Explicit profile load failed; direct logon will make its own profile attempt: $($_.Exception.Message)"
    }
    $profileKey="HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList\$sid"
    $diagnostic.profile_registry_before_launch=Test-Path $profileKey
    $diagnostic.profile_hive_before_launch=Test-Path "Registry::HKEY_USERS\$sid"
    $credential=New-Object System.Management.Automation.PSCredential($account,$secure)
    $exe="$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"
    $args="-NoLogo -NoProfile -NonInteractive -ExecutionPolicy RemoteSigned -File `"$work\test.ps1`" -Work `"$work`" -ExpectedSid $sid"
    # Start-Process with alternate credentials otherwise inherits runneradmin's environment.
    # Ask Windows for the actual authenticated user's environment block, while the
    # genuine profile is held open. Only transfer identity/profile settings.
    $userEnvironment=@{}
    if($heldProfile){
        $nativeEnvironment=$heldProfile.GetUserEnvironment()
        foreach($key in @('USERPROFILE','USERNAME','USERDOMAIN','USERDOMAIN_ROAMINGPROFILE','HOMEDRIVE','HOMEPATH','APPDATA','LOCALAPPDATA','TEMP','TMP')){
            if($nativeEnvironment.ContainsKey($key)){$userEnvironment[$key]=$nativeEnvironment[$key]}
        }
        $diagnostic.native_userprofile=$userEnvironment['USERPROFILE']
        $diagnostic.native_localappdata=$userEnvironment['LOCALAPPDATA']
        $diagnostic.native_appdata=$userEnvironment['APPDATA']
        $entry=Get-ItemProperty $profileKey
        $realProfile=[Environment]::ExpandEnvironmentVariables($entry.ProfileImagePath)
        if(-not $userEnvironment['USERPROFILE'] -or $userEnvironment['USERPROFILE'] -ne $realProfile){throw 'Native environment does not belong to the loaded account'}
    }
    $userEnvironment['PATH']="$env:SystemRoot\System32;$env:SystemRoot"
    $userEnvironment['PYTHONHOME']=$null
    $userEnvironment['PYTHONPATH']=$null
    $p=Start-Process -FilePath $exe -ArgumentList $args -Credential $credential -LoadUserProfile -WorkingDirectory $work -Environment $userEnvironment -RedirectStandardOutput (Join-Path $results 'stdout.log') -RedirectStandardError (Join-Path $results 'stderr.log') -PassThru
    $diagnostic.child_pid=$p.Id
    if(-not $p.WaitForExit(720000)){Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue;throw 'Standard user acceptance process timed out'}
    $diagnostic.child_exit_code=$p.ExitCode
    $reportPath=Join-Path $results 'summary.json'
    if(-not(Test-Path -LiteralPath $reportPath)){throw "Child exited $($p.ExitCode) without an acceptance receipt; inspect stdout/stderr"}
    $report=Get-Content $reportPath -Raw|ConvertFrom-Json
    $report|ConvertTo-Json -Depth 8|Write-Host
    if($p.ExitCode -ne 0 -or $report.status -ne 'PASS'){throw 'Standard user acceptance did not pass'}
    $diagnostic.status='PASS'
} catch {
    $diagnostic.error=$_.Exception.Message
    throw
} finally {
    if($heldProfile){
        try {$heldProfile.Dispose();$diagnostic.profile_unload='PASS'}catch{$diagnostic.profile_unload='FAIL';$diagnostic.profile_unload_error=$_.Exception.Message}
    }
    if($created){
        $diagnostic.profile_registry_after_launch=Test-Path "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList\$($localUser.SID.Value)"
        try {
            $events=@(Get-WinEvent -FilterHashtable @{LogName='Application';ProviderName='Microsoft-Windows-User Profiles Service';StartTime=$start} -ErrorAction Stop | Select-Object -First 30 TimeCreated,Id,LevelDisplayName,Message)
            $events|ConvertTo-Json -Depth 4|Set-Content -Encoding UTF8 (Join-Path $results 'profile-events.json')
        }catch{$diagnostic.profile_event_collection=$_.Exception.Message}
        try {Remove-LocalUser -Name $user -ErrorAction Stop;$diagnostic.test_account_removed=$true}catch{$diagnostic.test_account_removed=$false;$diagnostic.cleanup_error=$_.Exception.Message}
    }
    $diagnostic|ConvertTo-Json -Depth 6|Set-Content -Encoding UTF8 (Join-Path $results 'launch-diagnostics.json')
    Copy-Item (Join-Path $results '*') -Destination $art -Recurse -Force -ErrorAction Stop
    $password=$null
}
