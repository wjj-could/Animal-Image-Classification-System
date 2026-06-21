@echo off
setlocal enabledelayedexpansion

:: Force correct Python environment
set "PATH=D:\ac;D:\ac\Scripts;%PATH%"
set "PYTHON=D:\ac\python.exe"
set "ROOT=%~dp0"
cd /d "%ROOT%"

:: Check Python
%PYTHON% --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python not found at D:\ac\python.exe
    pause
    exit /b 1
)

:: Ensure seaborn installed
%PYTHON% -c "import seaborn" >nul 2>&1
if errorlevel 1 (
    echo  Installing seaborn...
    %PYTHON% -m pip install seaborn -q
)

title Animal Classification - Web Demo

echo.
echo  Cleaning up old processes...
call :kill_all 2>nul

cls
echo.
echo  ============================================================
echo    Animal Image Classification - Web Demo
echo    No dataset needed. No training needed.
echo  ============================================================
echo.

echo  Starting Gradio frontend...
call :launch "Gradio" "%PYTHON% web/app.py"

echo  Starting Streamlit frontend...
call :launch "Streamlit" "D:\ac\Scripts\streamlit.exe run web/app_streamlit.py --server.port 8501 --server.headless true"

echo.
echo  Waiting for frontends to be ready...
call :wait_port 7860
call :wait_port 8501

start http://localhost:7860
start http://localhost:8501

echo.
echo  ============================================================
echo    READY!
echo  ============================================================
echo.
echo    Gradio   : http://localhost:7860
echo    Streamlit: http://localhost:8501
echo  ============================================================
echo.
pause >nul
exit /b 0

:launch
start "%~1" /min cmd /c "cd /d "%ROOT%" & set PATH=D:\ac;D:\ac\Scripts;%%PATH%% & %~2"
exit /b 0

:wait_port
powershell -Command "$p=%1; do {Start-Sleep -s 2; try {$r=Invoke-WebRequest -Uri "http://localhost:$p" -TimeoutSec 2 -UseBasicParsing} catch {}} while ($r.StatusCode -ne 200)"
exit /b 0

:kill_all
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":7860.*LISTENING" 2^>nul') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8501.*LISTENING" 2^>nul') do taskkill /f /pid %%a >nul 2>&1
taskkill /fi "WINDOWTITLE eq Gradio*" >nul 2>&1
taskkill /fi "WINDOWTITLE eq Streamlit*" >nul 2>&1
timeout /t 2 >nul
exit /b 0
