@echo off
setlocal EnableExtensions
set "RC=1"
set "STEP=Open repository root"
pushd "%~dp0" || goto root_failed

set "STEP=Pull latest changes"
echo.
echo [1/6] Pull latest changes
git pull --ff-only
if errorlevel 1 goto failed

set "STEP=Open InfinityListBuilder"
cd /d "%~dp0InfinityListBuilder"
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

set "STEP=Rebuild pinned snapshot"
echo.
echo [2/6] Rebuild pinned snapshot
".venv\Scripts\python.exe" -m backend.import_data --download
if errorlevel 1 goto failed

set "STEP=Backend regression tests"
echo.
echo [3/6] Backend regression tests
".venv\Scripts\python.exe" -m pytest -ra
if errorlevel 1 goto failed

set "STEP=InfinityDB reference audit"
echo.
echo [4/6] InfinityDB reference audit
".venv\Scripts\python.exe" -m backend.infinitydb_audit
if errorlevel 1 goto failed

set "STEP=Frontend tests"
echo.
echo [5/6] Frontend tests
call npm.cmd --prefix frontend run test
if errorlevel 1 goto failed

set "STEP=Frontend end-to-end tests"
echo.
echo [6/6] Frontend end-to-end tests
call npm.cmd --prefix frontend run test:e2e
if errorlevel 1 goto failed

echo.
echo SUCCESS: All verification steps passed.
echo Reports: "%CD%\.snapshot"
set "RC=0"
goto finish

:failed
echo.
echo FAILED: %STEP%
goto finish

:root_failed
echo.
echo FAILED: Could not open the repository root.
goto done

:finish
popd
:done
if /i not "%~1"=="--no-pause" pause
exit /b %RC%
