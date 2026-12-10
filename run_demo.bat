@echo off
REM CloudSentry Stage I demo: builds the 3-commit story with real scanners, then starts the web app.
REM Usage: run_demo.bat          (rebuild demo data, ~40 s, then start)
REM        run_demo.bat quick    (reuse existing demo data if present)
setlocal
cd /d "%~dp0"
set PYTHONUTF8=1
set PORT=5000
where python >nul 2>nul || (echo Python not found. Install Python 3.10+ and re-run. & exit /b 1)
python -m pip install -q -r requirements.txt
echo.
python -m cloudsentry.doctor
echo.
if /I "%1"=="quick" if exist demo\demo.db goto serve
echo Building demo story (3 commits, each scanned)...
python demo\make_demo.py || (echo Demo build failed. & exit /b 1)
:serve
echo.
echo Starting CloudSentry on http://127.0.0.1:%PORT%   (login: demo@cloudsentry.dev / demo123)
set CS_TRIVY_OFFLINE=1
start "" cmd /c "timeout /t 5 /nobreak >nul & start http://127.0.0.1:%PORT%"
python -m webapp
