@echo off
setlocal enabledelayedexpansion
title Animal Classification - First Time Setup

set "ROOT=%~dp0"
cd /d "%ROOT%"

echo.
echo  ============================================================
echo    Animal Classification - Environment Setup
echo  ============================================================
echo.

:: ===== Step 1: Check Python =====
echo  [1/4] Checking Python...
where python >nul 2>&1
if errorlevel 1 (
    echo.
    echo  [!] Python not found!
    echo.
    echo  Please install Python 3.9+ first:
    echo    https://www.python.org/downloads/
    echo.
    echo  OR use Anaconda:
    echo    https://mirrors.tuna.tsinghua.edu.cn/anaconda/
    echo.
    pause
    exit /b 1
)
python --version
echo       OK

:: ===== Step 2: Install dependencies =====
echo.
echo  [2/4] Installing Python packages...
echo       This may take a few minutes...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo       Mirror failed, trying default source...
    pip install -r requirements.txt
)
echo       Done

:: ===== Step 3: Check dataset =====
echo.
echo  [3/4] Checking dataset...
if exist "raw-img\cane\" (
    python src/data_loader.py
    echo       OK
) else (
    echo  [!] Dataset not found in raw-img\
    echo       Make sure raw-img folder is in the project root.
)

:: ===== Step 4: Check weights =====
echo.
echo  [4/4] Checking model weights...
if exist "weights\*.pth" (
    echo       Weights found. Ready to run frontend directly!
) else (
    echo       No weights found. Need to train first:
    echo         python src/train.py --model resnet18 --epochs 15
)

echo.
echo  ============================================================
echo    SETUP COMPLETE!
echo  ============================================================
echo.
echo    Next:
echo      - Start web demo:   ?? run_web.bat
echo      - Train + web:      ?? run.bat
echo      - Manual:           python web/app.py
echo.
pause
