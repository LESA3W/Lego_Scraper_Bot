# Stops the Lego Scraper cleanly: the scheduled task, its RUN_LOOP.bat console and the bot itself.
# Only processes whose command line points into this install folder are touched, so nothing
# else running on the machine (other bots, other Python scripts) can be hit by mistake.
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Stop-ScheduledTask -TaskName 'LegoScraper' -ErrorAction SilentlyContinue
$mine = Get-CimInstance Win32_Process | Where-Object {
    $_.CommandLine -and $_.CommandLine.Contains($root) -and
    ($_.Name -in @('cmd.exe', 'lego-scraper.exe', 'python.exe'))
}
foreach ($p in $mine) {
    Write-Host "Stopping $($p.ProcessId) $($p.Name)"
    Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
}
if (-not $mine) { Write-Host 'Nothing was running.' }
