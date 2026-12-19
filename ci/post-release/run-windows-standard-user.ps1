$ErrorActionPreference='Stop'
$work=Join-Path $env:PUBLIC ('G168-'+$env:GITHUB_RUN_ID)
$art=Join-Path $env:RUNNER_TEMP 'gold168-standard-user-evidence'
New-Item -ItemType Directory -Path $work,$art,(Join-Path $work 'results') -Force | Out-Null
$user='g168qa'+$env:GITHUB_RUN_ATTEMPT
$password=[Guid]::NewGuid().ToString('N')+'aA1!'
$secure=ConvertTo-SecureString $password -AsPlainText -Force
$account="$env:COMPUTERNAME\$user"
$created=$false
try {
    python -B ci/post-release/download.py $work GOLD168-1.0-Windows-x64-Setup.exe GOLD168-1.0-Windows-x64-Portable.zip
    if($LASTEXITCODE -ne 0){throw 'Asset verification failed'}
    Expand-Archive -LiteralPath (Join-Path $work 'GOLD168-1.0-Windows-x64-Portable.zip') -DestinationPath (Join-Path $work 'portable')
    Copy-Item ci/post-release/windows-standard-user.ps1 (Join-Path $work 'test.ps1')
    $localUser=New-LocalUser -Name $user -Password $secure -Description 'Disposable GOLD168 runner test account'
    $created=$true
    $usersGroup=Get-LocalGroup -SID 'S-1-5-32-545'
    if(-not @(Get-LocalGroupMember -Group $usersGroup.Name|Where-Object {$_.SID -eq $localUser.SID}).Count){
        Add-LocalGroupMember -Group $usersGroup.Name -Member $account
    }
    & icacls $work /grant "$($account):(OI)(CI)M" /T /Q | Out-Null
    if($LASTEXITCODE -ne 0){throw 'Test directory ACL failed'}
    $exe="$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"
    $args="-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $work\test.ps1 -Work $work -ExpectedSid $($localUser.SID.Value)"
    $taskName="GOLD168-QA-$env:GITHUB_RUN_ID"
    $action=New-ScheduledTaskAction -Execute $exe -Argument $args -WorkingDirectory $work
    $settings=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 12)
    Register-ScheduledTask -TaskName $taskName -Action $action -Settings $settings -User $account -Password $password -RunLevel Limited -Force | Out-Null
    Start-ScheduledTask -TaskName $taskName
    $deadline=(Get-Date).AddMinutes(13)
    do{
        Start-Sleep -Seconds 3
        $task=Get-ScheduledTask -TaskName $taskName
        $info=Get-ScheduledTaskInfo -TaskName $taskName
    }while((Get-Date) -lt $deadline -and ($task.State -eq 'Running' -or ($info.LastRunTime -lt (Get-Date).AddMinutes(-14))))
    if($task.State -eq 'Running'){Stop-ScheduledTask -TaskName $taskName;throw 'Scheduled standard user acceptance timed out'}
    $info|Select-Object LastRunTime,LastTaskResult|ConvertTo-Json|Set-Content (Join-Path $work 'results\task-result.json')
    $report=Get-Content (Join-Path $work 'results\summary.json') -Raw|ConvertFrom-Json
    $report|ConvertTo-Json -Depth 8|Write-Host
    if($info.LastTaskResult -ne 0 -or $report.status -ne 'PASS'){throw 'Standard user acceptance did not pass'}
}catch{
    $_.Exception.Message|Set-Content (Join-Path $work 'results\parent-error.txt')
    throw
}finally{
    if($taskName){Unregister-ScheduledTask -TaskName $taskName -Confirm:$false -ErrorAction SilentlyContinue}
    Copy-Item (Join-Path $work 'results\*') -Destination $art -Recurse -Force -ErrorAction SilentlyContinue
    if($created){Remove-LocalUser -Name $user -ErrorAction SilentlyContinue}
    $password=$null
}
