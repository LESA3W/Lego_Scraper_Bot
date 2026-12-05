# Registers the "LegoScraper" scheduled task: starts RUN_LOOP.bat at logon of the current user.
# Settings are explicit because the schtasks defaults are hostile to a permanent service:
# they stop the task on battery and kill it after 72 hours.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$bat = Join-Path $PSScriptRoot 'RUN_LOOP.bat'
$exe = Join-Path $root '.venv\Scripts\lego-scraper.exe'

Write-Host "Install folder: $root"
if (-not (Test-Path $exe)) { throw "Missing $exe : create the venv and pip install first." }
if (-not (Test-Path (Join-Path $root 'config.yaml'))) { throw "Missing config.yaml in $root" }

# Headless console: no window that someone could close by mistake (closing it sends
# Ctrl+C, exit 0xC000013A, and the task does not come back on its own).
$action = New-ScheduledTaskAction -Execute 'conhost.exe' `
    -Argument "--headless cmd.exe /c `"$bat`"" -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit (New-TimeSpan -Seconds 0) -RestartCount 999 `
    -RestartInterval (New-TimeSpan -Minutes 1) -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName 'LegoScraper' -Action $action -Trigger $trigger `
    -Principal $principal -Settings $settings -Force | Out-Null

$t = Get-ScheduledTask -TaskName 'LegoScraper'
$t.Actions | Format-List Execute, Arguments, WorkingDirectory
$t.Settings | Format-List DisallowStartIfOnBatteries, StopIfGoingOnBatteries, ExecutionTimeLimit, RestartCount
