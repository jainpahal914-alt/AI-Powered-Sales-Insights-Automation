@echo off
setlocal
cd /d "%~dp0"
set "dashboard_python=.venv\Scripts\python.exe"

if exist "%dashboard_python%" goto check_dependencies
echo Creating a Python environment for the dashboard...
where py.exe >nul 2>nul
if errorlevel 1 (
    python -m venv .venv
) else (
    py -m venv .venv
)
if errorlevel 1 goto failed

:check_dependencies
"%dashboard_python%" -c "import altair, openpyxl, pandas, streamlit; from importlib.metadata import version; from packaging.version import Version; assert Version(version('streamlit')) >= Version('1.50')" >nul 2>nul
if not errorlevel 1 goto launch
echo Installing the dashboard dependencies. This is needed on the first run.
"%dashboard_python%" -m pip install "streamlit>=1.50,<2" "openpyxl>=3.1.5,<4"
if errorlevel 1 goto failed

:launch
"%dashboard_python%" -m streamlit run dashboard.py --server.address localhost --server.maxUploadSize 25 --theme.base light --theme.primaryColor "#247F68" --browser.gatherUsageStats false
if errorlevel 1 goto failed
exit /b 0

:failed
echo.
echo The dashboard could not start. The error above may explain what to fix.
pause
exit /b 1
