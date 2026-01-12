@echo off
chcp 65001 >nul
cls
echo ========================================
echo   打包成單一 EXE 檔案
echo ========================================
echo.
echo 重要提醒：
echo - 請先關閉防毒軟體（否則會被刪除）
echo - Windows Defender 請暫停即時保護
echo.
pause
echo.

echo [1/4] 清理舊檔案...
if exist build rmdir /s /q build 2>nul
if exist dist rmdir /s /q dist 2>nul
del /q *.spec 2>nul
echo Done.
echo.

echo [2/4] 檢查 PyInstaller...
python -c "import PyInstaller" 2>nul
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)
echo Done.
echo.

echo [3/4] 打包成單一檔案...
echo 請等待 3-10 分鐘（單檔模式較慢）
echo.

pyinstaller --onefile --windowed --clean data_converter.py

echo.
echo [4/4] 檢查結果...
timeout /t 2 >nul

if exist "dist\data_converter.exe" (
    echo.
    echo ========================================
    echo   成功！
    echo ========================================
    echo.
    echo 執行檔: dist\data_converter.exe
    echo 檔案大小: 
    dir dist\data_converter.exe | find "data_converter.exe"
    echo.
    echo 現在可以：
    echo 1. 重新開啟防毒軟體
    echo 2. 將 data_converter.exe 加入白名單
    echo.
    echo 發布時需要的檔案：
    echo   - data_converter.exe (改名為 ODS轉CSV工具.exe)
    echo   - 聯絡單建檔範本.csv
    echo.
    start explorer dist
) else (
    echo.
    echo ========================================
    echo   失敗或被防毒軟體刪除
    echo ========================================
    echo.
    echo 請檢查：
    echo 1. 防毒軟體是否真的已關閉
    echo 2. Windows Defender 即時保護是否已關閉
    echo 3. 檢查 dist 資料夾內是否有 .exe 檔案被隔離
    echo.
    echo 建議：
    echo 1. 到 Windows 安全性 查看 保護歷程記錄
    echo 2. 如果被隔離，請還原並加入允許清單
    echo 3. 重新執行此批次檔
    echo.
)
echo ========================================
pause
