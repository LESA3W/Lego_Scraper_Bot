# Stops the Lego Scraper cleanly: the scheduled task, its RUN_LOOP.bat console and the bot itself.
# Only processes whose command line points into this install folder are touched, so nothing
# else running on the machine (other bots, other Python scripts) can be hit by mistake.
# This script's own process and its parents are always spared: a remote shell that runs
# "stop.ps1 && schtasks /run ..." has the install folder in its command line too.
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Stop-ScheduledTask -TaskName 'LegoScraper' -ErrorAction SilentlyContinue

$all = Get-CimInstance Win32_Process
$byId = @{}
foreach ($p in $all) { $byId[[int]$p.ProcessId] = $p }
$spare = @{}
$id = $PID
while ($id -and $byId.ContainsKey($id) -and -not $spare.ContainsKey($id)) {
    $spare[$id] = $true
    $id = [int]$byId[$id].ParentProcessId
}

$mine = $all | Where-Object {
    -not $spare.ContainsKey([int]$_.ProcessId) -and
    $_.CommandLine -and $_.CommandLine.Contains($root) -and
    ($_.Name -in @('cmd.exe', 'lego-scraper.exe', 'python.exe'))
}
foreach ($p in $mine) {
    Write-Host "Stopping $($p.ProcessId) $($p.Name)"
    Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
}
if (-not $mine) { Write-Host 'Nothing was running.' }
