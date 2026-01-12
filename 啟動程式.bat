@echo off
chcp 65001 >nul
echo ========================================
echo   ODS 轉 CSV 資料轉換工具
echo ========================================
echo.

REM 檢查是否已安裝必要套件
python -c "import pandas, odfpy" 2>nul
if errorlevel 1 (
    echo 正在安裝必要套件...
    pip install -r requirements.txt
    echo.
)

echo 啟動程式...
python data_converter.py

if errorlevel 1 (
    echo.
    echo 程式執行時發生錯誤！
    pause
)
