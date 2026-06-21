@echo off
setlocal enabledelayedexpansion
title Environment Setup - Animal Classification

echo.
echo  ============================================================
echo    Animal Image Classification - Environment Setup
echo  ============================================================
echo.

:: Check Python
echo  [1/4] Checking Python...
where python >nul 2>&1
if errorlevel 1 (
    echo  [!] Python not found! Please install Python 3.9+
    echo      Download: https://www.python.org/downloads/
    echo      OR: https://mirrors.tuna.tsinghua.edu.cn/anaconda/
    pause
    exit /b 1
)
for /f "tokens=2" %%v in ('python --version 2^>^&1') do echo       Found Python %%v

:: Install dependencies
echo.
echo  [2/4] Installing Python packages...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo  [*] Mirror failed, trying default source...
    pip install -r requirements.txt
)
echo       Done!

:: Check CUDA (optional)
echo.
echo  [3/4] Checking GPU...
python -c "import torch; print('      CUDA available:', torch.cuda.is_available()); print('      Device count:', torch.cuda.device_count())" 2>nul
if errorlevel 1 echo       CPU mode (no GPU detected)

:: Check dataset
echo.
echo  [4/4] Checking dataset...
if exist "raw-img\cane\" (
    echo       Dataset found!
    python src/data_loader.py
) else (
    echo  [!] Dataset not found!
    echo.
    echo  ============================================================
    echo    HOW TO GET THE DATASET:
    echo  ============================================================
    echo.
    echo    Option 1 - Kaggle (recommended):
    echo      1. Visit: https://www.kaggle.com/datasets/alessiocorrado99/animals10
    echo      2. Click "Download" (requires Kaggle account)
    echo      3. Extract all files to: raw-img\
    echo         Final structure: raw-img\cane\, raw-img\gatto\, ...
    echo.
    echo    Option 2 - Kaggle API:
    echo      pip install kaggle
    echo      kaggle datasets download alessiocorrado99/animals10
    echo      tar -xf animals10.zip -C raw-img\
    echo.
    echo    Option 3 - Baidu Cloud (if provided by author)
    echo  ============================================================
)

echo.
echo  ============================================================
echo    Setup Complete!
echo  ============================================================
echo.
echo    Next steps:
echo      1. Ensure dataset is in raw-img\ folder
echo      2. Double-click run.bat to start everything
echo      3. Or run individual steps manually
echo.
pause
