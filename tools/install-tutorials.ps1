# Mayuri'z: post the next "how to make" tutorial carousel (+ free PDF) every
# Thursday 16:00 (this PC's clock, IST), using tools/tutorial.py. When every
# tutorial has been posted, it asks the team on Telegram for the next pattern.
#
#   pwsh tools/install-tutorials.ps1           # install / refresh
#   pwsh tools/install-tutorials.ps1 -Remove
#
# Keys: %USERPROFILE%\.mayuriz\meta.env, woopsocial.env, bot.env (never committed).

param([string]$At = "16:00", [string]$Day = "Thursday", [switch]$Remove)
$ErrorActionPreference = "Stop"
$TaskName = "Mayuriz weekly tutorial"
$Script   = Join-Path $PSScriptRoot "tutorial.py"

if ($Remove) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "   OK  Removed '$TaskName'" -ForegroundColor Green
    exit 0
}
foreach ($f in "meta.env", "woopsocial.env", "bot.env") {
    if (-not (Test-Path (Join-Path $env:USERPROFILE ".mayuriz\$f"))) { Write-Host "   !!  Missing .mayuriz\$f" -ForegroundColor Yellow; exit 1 }
}
$py = (Get-Command py -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = (Get-Command python).Source }

$action   = New-ScheduledTaskAction -Execute $py -Argument "`"$Script`"" -WorkingDirectory (Split-Path $PSScriptRoot)
$trigger  = New-ScheduledTaskTrigger -Weekly -DaysOfWeek $Day -At $At
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 15) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
    -Description "Posts the next Mayuri'z how-to tutorial carousel + free PDF ($Day $At)" -Force | Out-Null
Write-Host "   OK  '$TaskName' posts ${Day}s at $At" -ForegroundColor Green
