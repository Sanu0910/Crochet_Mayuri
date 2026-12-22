# Mayuri'z: make next week's two promo videos every Sunday morning, using
# tools/weekly_video.py, and post them: video 1 on Wednesday, video 2 on
# Saturday (11:00). Videos, covers and captions land in
# %USERPROFILE%\Videos\Mayuriz Weekly\<week>\ and the team gets Telegram notes.
#
#   pwsh tools/install-weekly-video.ps1                # render Sundays 10:00, post Wed + Sat 11:00
#   pwsh tools/install-weekly-video.ps1 -Day Saturday -At 21:00
#   pwsh tools/install-weekly-video.ps1 -Remove
#
# Needs: Node + video/node_modules (cd video; npm install), ffmpeg
# (winget install Gyan.FFmpeg), music in %USERPROFILE%\Music\Copyright Free Music
# (see tools/video_music.json). The Python venv is created here if missing.

param([string]$Day = "Sunday", [string]$At = "10:00", [string]$PostAt = "11:00", [switch]$Remove)
$ErrorActionPreference = "Stop"
$TaskName = "Mayuriz weekly videos"
$Repo     = Split-Path $PSScriptRoot
$Venv     = Join-Path $env:LOCALAPPDATA "MayurizVideo\venv"

if ($Remove) {
    foreach ($n in 1, 2) {
        Unregister-ScheduledTask -TaskName "Mayuriz weekly video $n post" -Confirm:$false -ErrorAction SilentlyContinue
    }
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Write-Host "   OK  Removed '$TaskName'" -ForegroundColor Green
    exit 0
}

if (-not (Test-Path "$Venv\Scripts\python.exe")) {
    Write-Host "   ..  creating $Venv (numpy + pillow)"
    py -m venv $Venv
    & "$Venv\Scripts\python.exe" -m pip install --quiet numpy pillow
}
if (-not (Test-Path (Join-Path $Repo "video\node_modules"))) {
    Write-Host "   !!  Run 'npm install' in video\ first" -ForegroundColor Yellow; exit 1
}

# Pull first so the newest pieces from the Telegram bot are included.
$cmd = "git -C '$Repo' pull --quiet origin main; & '$Venv\Scripts\python.exe' -X utf8 '$Repo\tools\weekly_video.py' *>> '$env:LOCALAPPDATA\MayurizVideo\weekly.log'"
$pwsh = (Get-Command pwsh -ErrorAction SilentlyContinue).Source
if (-not $pwsh) { $pwsh = (Get-Command powershell).Source }
$action   = New-ScheduledTaskAction -Execute $pwsh -Argument "-NoProfile -Command `"$cmd`"" -WorkingDirectory $Repo
$trigger  = New-ScheduledTaskTrigger -Weekly -DaysOfWeek $Day -At $At
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 2) -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger -Settings $settings `
    -Description "Renders next week's two Mayuri'z promo videos ($Day $At)" -Force | Out-Null
Write-Host "   OK  '$TaskName' runs every $Day at $At" -ForegroundColor Green

# Posting: video 1 on Wednesday, video 2 on Saturday (weekly_video.py --post N:
# only a video that passed every check, only once). StartWhenAvailable: PC off -> posts when back.
foreach ($f in "meta.env", "woopsocial.env", "bot.env") {
    if (-not (Test-Path (Join-Path $env:USERPROFILE ".mayuriz\$f"))) { Write-Host "   !!  Missing .mayuriz\${f}: posting tasks not installed" -ForegroundColor Yellow; exit 1 }
}
foreach ($post in @(@{ N = 1; Day = "Wednesday" }, @{ N = 2; Day = "Saturday" })) {
    $name = "Mayuriz weekly video $($post.N) post"
    $pcmd = "& '$Venv\Scripts\python.exe' -X utf8 '$Repo\tools\weekly_video.py' --post $($post.N) *>> '$env:LOCALAPPDATA\MayurizVideo\weekly.log'"
    $pact = New-ScheduledTaskAction -Execute $pwsh -Argument "-NoProfile -Command `"$pcmd`"" -WorkingDirectory $Repo
    $ptrg = New-ScheduledTaskTrigger -Weekly -DaysOfWeek $post.Day -At $PostAt
    $pset = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
            -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 1) -MultipleInstances IgnoreNew
    Register-ScheduledTask -TaskName $name -Action $pact -Trigger $ptrg -Settings $pset `
        -Description "Posts this week's Mayuri'z promo video $($post.N) to Instagram + Facebook" -Force | Out-Null
    Write-Host "   OK  '$name' posts every $($post.Day) at $PostAt" -ForegroundColor Green
}
