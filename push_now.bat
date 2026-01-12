@echo off
chcp 65001 >nul
cls
echo ========================================
echo   推送到 GitHub
echo   倉庫: ods-to-csv-converter
echo ========================================
echo.

REM 初始化 Git（如果還沒有的話）
if not exist .git (
    echo [1/6] 初始化 Git 倉庫...
    git init
    echo 完成
    echo.
) else (
    echo [1/6] Git 倉庫已存在
    echo.
)

echo [2/6] 添加所有檔案...
git add .
echo 完成
echo.

echo [3/6] 檢查狀態...
git status
echo.

echo [4/6] 提交變更...
git commit -m "Initial commit: ODS to CSV converter tool with GUI"
if errorlevel 1 (
    echo 警告: 提交失敗，可能沒有變更需要提交
    echo.
)
echo.

echo [5/6] 設定遠端倉庫...
git remote remove origin 2>nul
git remote add origin https://github.com/yuhaojen771/ods-to-csv-converter.git
echo 完成
echo.

echo [6/6] 推送到 GitHub...
git branch -M main
git push -u origin main

echo.
echo ========================================
if errorlevel 0 (
    echo   ✓ 推送成功！
    echo ========================================
    echo.
    echo 您的程式碼已上傳到：
    echo https://github.com/yuhaojen771/ods-to-csv-converter
    echo.
) else (
    echo   ✗ 推送失敗
    echo ========================================
    echo.
    echo 可能原因：
    echo 1. 尚未設定 GitHub 認證
    echo 2. 需要輸入帳號密碼或 Personal Access Token
    echo.
    echo 解決方法：
    echo 1. 如果要求輸入密碼，請使用 Personal Access Token
    echo    取得方式：GitHub - Settings - Developer settings - Personal access tokens
    echo 2. 或使用 GitHub Desktop 等圖形化工具
    echo 3. 或手動執行以下命令：
    echo    git push -u origin main
    echo.
)
echo ========================================
pause
