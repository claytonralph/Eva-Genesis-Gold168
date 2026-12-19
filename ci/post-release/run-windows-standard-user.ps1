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
    Add-Type -TypeDefinition @'
using System.Runtime.InteropServices;
using System.Text;
public static class G168Profile {
    [DllImport("userenv.dll", CharSet=CharSet.Unicode)]
    public static extern int CreateProfile(string sid, string name, StringBuilder path, uint pathLength);
}
'@
    $profilePath=New-Object System.Text.StringBuilder 512
    $hr=[G168Profile]::CreateProfile($localUser.SID.Value,$user,$profilePath,[uint32]$profilePath.Capacity)
    if($hr -ne 0){throw "CreateProfile HRESULT $hr"}
    Write-Host "Created disposable user profile: $profilePath"
    $usersGroup=Get-LocalGroup -SID 'S-1-5-32-545'
    if(-not @(Get-LocalGroupMember -Group $usersGroup.Name|Where-Object {$_.SID -eq $localUser.SID}).Count){
        Add-LocalGroupMember -Group $usersGroup.Name -Member $account
    }
    & icacls $work /grant "$($account):(OI)(CI)M" /T /Q | Out-Null
    if($LASTEXITCODE -ne 0){throw 'Test directory ACL failed'}
    $credential=New-Object System.Management.Automation.PSCredential($account,$secure)
    $exe="$env:SystemRoot\System32\WindowsPowerShell\v1.0\powershell.exe"
    $args="-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $work\test.ps1 -Work $work -ExpectedSid $($localUser.SID.Value)"
    $p=Start-Process -FilePath $exe -ArgumentList $args -Credential $credential -LoadUserProfile -WorkingDirectory $work -RedirectStandardOutput (Join-Path $work 'results\stdout.log') -RedirectStandardError (Join-Path $work 'results\stderr.log') -PassThru
    if(-not $p.WaitForExit(720000)){Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue;throw 'Standard user acceptance process timed out'}
    $report=Get-Content (Join-Path $work 'results\summary.json') -Raw|ConvertFrom-Json
    $report|ConvertTo-Json -Depth 8|Write-Host
    if($p.ExitCode -ne 0 -or $report.status -ne 'PASS'){throw 'Standard user acceptance did not pass'}
}finally{
    Copy-Item (Join-Path $work 'results\*') -Destination $art -Recurse -Force -ErrorAction SilentlyContinue
    if($created){Remove-LocalUser -Name $user -ErrorAction SilentlyContinue}
    $password=$null
}
