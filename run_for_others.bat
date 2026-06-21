@echo off
setlocal enabledelayedexpansion
set "ROOT=%~dp0"
cd /d "%ROOT%"
title Animal Classification

echo.
echo  Cleaning old processes...
call :kill_all 2>nul

cls
echo.
echo  ============================================================
echo    Animal Image Classification System
echo  ============================================================
echo.

echo  Checking dataset...
python src/data_loader.py

echo.
echo  Starting Gradio...
start "Gradio" /min cmd /c "cd /d "%ROOT%" & python web/app.py"

echo  Starting Streamlit...
start "Streamlit" /min cmd /c "cd /d "%ROOT%" & streamlit run web/app_streamlit.py --server.port 8501 --server.headless true"

echo.
echo  Waiting for frontends...
call :wait_port 7860
call :wait_port 8501

start http://localhost:7860
start http://localhost:8501

echo.
echo  ============================================================
echo    Gradio   : http://localhost:7860
echo    Streamlit: http://localhost:8501
echo  ============================================================
pause >nul
exit /b 0

:wait_port
powershell -Command "$p=%1; do {Start-Sleep -s 2; try {$r=Invoke-WebRequest -Uri "http://localhost:$p" -TimeoutSec 2 -UseBasicParsing} catch {}} while ($r.StatusCode -ne 200)"
exit /b 0

:kill_all
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":7860.*LISTENING" 2^>nul') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":8501.*LISTENING" 2^>nul') do taskkill /f /pid %%a >nul 2>&1
exit /b 0
