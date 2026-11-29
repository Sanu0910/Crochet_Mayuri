# Mayuri'z: answer "LINK" comments on Instagram every 10 minutes, using
# tools/comment_replies.py (DM with the order link + a short public reply).
#
#   pwsh tools/install-comment-replies.ps1            # every 10 minutes
#   pwsh tools/install-comment-replies.ps1 -Minutes 5
#   pwsh tools/install-comment-replies.ps1 -Remove
#
# Keys: %USERPROFILE%\.mayuriz\meta.env and bot.env (never committed).
# Log: %LOCALAPPDATA%\MayurizSocial\social.log; state: comment_state.json there.

param([int]$Minutes = 10, [switch]$Remove)
$ErrorActionPreference = "Stop"
$TaskName = "Mayuriz comment replies"
$Script   = Join-Path $PSScriptRoot "comment_replies.py"

if ($Remove) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "   OK  Removed '$TaskName'" -ForegroundColor Green
    exit 0
}
if (-not (Test-Path (Join-Path $env:USERPROFILE ".mayuriz\meta.env"))) { Write-Host "   !!  Missing .mayuriz\meta.env" -ForegroundColor Yellow; exit 1 }
$py = (Get-Command py -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = (Get-Command python).Source }

$action   = New-ScheduledTaskAction -Execute $py -Argument "-X utf8 `"$Script`"" -WorkingDirectory (Split-Path $PSScriptRoot)
$trigger  = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) `
            -RepetitionInterval (New-TimeSpan -Minutes $Minutes)
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 5) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
    -Description "Answers 'LINK' comments on Mayuri'z Instagram with the order link (every $Minutes min)" -Force | Out-Null
Write-Host "   OK  '$TaskName' checks Instagram comments every $Minutes minutes" -ForegroundColor Green
