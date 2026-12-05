@echo off
rem Lego Scraper kept alive: restarted 5 s after any exit.
rem Run by the scheduled task "LegoScraper" (at logon). Do not add "pause" here.
rem Logs: bot.log (rotated by the bot) and loop.log (exit codes, crash traces).
setlocal
pushd "%~dp0..\.."
set ROOT=%CD%
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
set EXE=%ROOT%\.venv\Scripts\lego-scraper.exe

if not exist "%EXE%" (
  echo %date% %time% [guard] %EXE% missing: create the venv first >> "%ROOT%\loop.log"
  exit /b 3
)
if not exist "%ROOT%\config.yaml" (
  echo %date% %time% [guard] %ROOT%\config.yaml missing >> "%ROOT%\loop.log"
  exit /b 2
)

echo %date% %time% loop started in %ROOT% >> "%ROOT%\loop.log"
:loop
"%EXE%" --config "%ROOT%\config.yaml" --log-file "%ROOT%\bot.log" run >> "%ROOT%\loop.log" 2>&1
set CODE=%ERRORLEVEL%
echo %date% %time% lego-scraper exited with code %CODE%, restarting >> "%ROOT%\loop.log"
rem Code 2 = invalid config: no point retrying every few seconds.
rem ping instead of timeout: timeout refuses to run without an interactive console.
if "%CODE%"=="2" (ping -n 301 127.0.0.1 >nul) else (ping -n 6 127.0.0.1 >nul)
goto loop
