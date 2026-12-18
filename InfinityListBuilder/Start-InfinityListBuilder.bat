@echo off
setlocal EnableExtensions
set "APP_URL=http://127.0.0.1:8002"

rem Reuse an already running instance instead of starting a second server.
call :wait_for_app 0
if not errorlevel 1 goto open_chrome

echo Starting InfinityListBuilder...
start "InfinityListBuilder server" cmd.exe /k powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0Start-InfinityListBuilder.ps1"
if errorlevel 1 goto failed

echo Waiting for the application to become ready...
call :wait_for_app 180
if errorlevel 1 (
    echo InfinityListBuilder did not respond within 3 minutes.
    echo Check the server window for startup errors.
    goto failed
)

:open_chrome
echo Opening InfinityListBuilder in Google Chrome...
powershell.exe -NoLogo -NoProfile -Command "try { Start-Process -FilePath 'chrome.exe' -ArgumentList $env:APP_URL -ErrorAction Stop } catch { Write-Host $_.Exception.Message; exit 1 }"
if errorlevel 1 (
    echo Could not launch Google Chrome. Open %APP_URL% manually.
    goto failed
)
exit /b 0

:wait_for_app
powershell.exe -NoLogo -NoProfile -Command "$deadline = (Get-Date).AddSeconds(%~1); do { try { $page = Invoke-WebRequest -Uri $env:APP_URL -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop; if ($page.StatusCode -eq 200 -and $page.Content -match '<title>Infinity List Builder</title>') { exit 0 } } catch {}; if ((Get-Date) -ge $deadline) { exit 1 }; Start-Sleep -Seconds 1 } while ($true)"
exit /b %ERRORLEVEL%

:failed
echo.
pause
exit /b 1
