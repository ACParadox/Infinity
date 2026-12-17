@echo off
setlocal EnableExtensions
set "RC=1"
set "STEP=Open InfinityListBuilder"
pushd "%~dp0" || goto root_failed

set "STEP=Pull latest changes"
echo.
echo Pull latest changes
git pull --ff-only
if errorlevel 1 goto failed

set "STEP=Check prerequisites"
if not exist ".venv\Scripts\python.exe" (
    echo Missing InfinityListBuilder\.venv\Scripts\python.exe
    goto failed
)
where npm.cmd >nul 2>&1
if errorlevel 1 (
    echo npm.cmd was not found on PATH.
    goto failed
)

set "STEP=Full verification and M7 acceptance"
".venv\Scripts\python.exe" -m backend.verification
if errorlevel 1 goto failed
echo.
echo SUCCESS: All verification steps and M7 local acceptance passed.
set "RC=0"
goto finish

:failed
echo.
echo FAILED: %STEP%
echo For verification-stage failures see the current timestamped report in .snapshot.
goto finish

:root_failed
echo FAILED: Could not open the InfinityListBuilder directory.
goto done

:finish
popd
:done
exit /b %RC%
