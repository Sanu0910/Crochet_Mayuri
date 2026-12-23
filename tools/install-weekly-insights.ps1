# Mayuri'z: send the weekly Instagram numbers to the team Telegram group,
# Sundays 19:00 (this PC's clock, IST), using tools/weekly_insights.py.
#
#   pwsh tools/install-weekly-insights.ps1           # install / refresh
#   pwsh tools/install-weekly-insights.ps1 -Remove
#
# Keys: %USERPROFILE%\.mayuriz\meta.env, bot.env (never committed).

param([string]$At = "19:00", [switch]$Remove)
$ErrorActionPreference = "Stop"
$TaskName = "Mayuriz weekly Instagram numbers"
$Script   = Join-Path $PSScriptRoot "weekly_insights.py"

if ($Remove) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "   OK  Removed '$TaskName'" -ForegroundColor Green
    exit 0
}
foreach ($f in "meta.env", "bot.env") {
    if (-not (Test-Path (Join-Path $env:USERPROFILE ".mayuriz\$f"))) { Write-Host "   !!  Missing .mayuriz\$f" -ForegroundColor Yellow; exit 1 }
}
$py = (Get-Command py -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = (Get-Command python).Source }

$action   = New-ScheduledTaskAction -Execute $py -Argument "`"$Script`"" -WorkingDirectory (Split-Path $PSScriptRoot)
$trigger  = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At $At
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 10) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
    -Description "Weekly Instagram numbers to the Mayuri'z Telegram group (Sundays $At)" -Force | Out-Null
Write-Host "   OK  '$TaskName' runs Sundays at $At" -ForegroundColor Green
