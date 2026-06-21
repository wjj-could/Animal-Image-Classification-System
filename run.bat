@echo off
setlocal enabledelayedexpansion

:: ---- Force correct Python environment ----
set "PATH=D:\ac;D:\ac\Scripts;%PATH%"
set "PYTHON=D:\ac\python.exe"
set "PIP=D:\ac\python.exe -m pip"

set "ROOT=%~dp0"
cd /d "%ROOT%"

:: Check Python
%PYTHON% --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python not found at D:\ac\python.exe
    echo     Please edit this file and update PYTHON path.
    pause
    exit /b 1
)

:: Ensure seaborn is installed (fix for multi-Python machines)
%PYTHON% -c "import seaborn" >nul 2>&1
if errorlevel 1 (
    echo  Installing seaborn...
    %PIP% install seaborn -q
)

title Animal Classification

echo.
echo  Cleaning up old processes...
call :kill_all 2>nul

cls
echo.
echo  ============================================================
echo    Animal Image Classification System
echo  ============================================================
echo.

echo  [1/5] Checking dataset...
%PYTHON% src/data_loader.py
if errorlevel 1 (
    echo  [!] Dataset check failed!
    pause
    exit /b 1
)

echo.
echo  [2/5] Starting ResNet18 training (15 epochs, background)...
call :launch "ResNet18" "%PYTHON% src/train.py --model resnet18 --epochs 15 --batch_size 32 --input_size 128 > training_resnet18.log 2>&1"
echo       Started, ETA ~2.5h (CPU)

echo.
echo  [3/5] Starting multi-model training (15 epochs, background)...
call :launch "MultiModel" "%PYTHON% src/train_all.py --epochs 15 --batch_size 32 --input_size 128 > training_all.log 2>&1"
echo       Started, ETA ~6h (CPU)

echo.
echo  [4/5] Starting Gradio frontend...
call :launch "Gradio" "%PYTHON% web/app.py"
echo       Loading model...

echo.
echo  [5/5] Starting Streamlit frontend...
call :launch "Streamlit" "D:\ac\Scripts\streamlit.exe run web/app_streamlit.py --server.port 8501 --server.headless true"

echo.
echo  Waiting for frontends to be ready...
call :wait_port 7860
call :wait_port 8501

start http://localhost:7860
start http://localhost:8501

echo.
echo  ============================================================
echo    ALL DONE!
echo  ============================================================
echo.
echo    Gradio   : http://localhost:7860
echo    Streamlit: http://localhost:8501
echo.
echo    Training runs in background. Safe to close this window.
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
taskkill /fi "WINDOWTITLE eq ResNet18*" >nul 2>&1
taskkill /fi "WINDOWTITLE eq MultiModel*" >nul 2>&1
taskkill /fi "WINDOWTITLE eq Gradio*" >nul 2>&1
taskkill /fi "WINDOWTITLE eq Streamlit*" >nul 2>&1
timeout /t 2 >nul
exit /b 0
