@echo off
chcp 65001 >nul
cls
echo ========================================
echo   推送到 GitHub
echo ========================================
echo.

REM 檢查是否已初始化 git
if not exist .git (
    echo [1/5] 初始化 Git 倉庫...
    git init
    echo 完成
    echo.
) else (
    echo [1/5] Git 倉庫已存在
    echo.
)

echo [2/5] 檢查 Git 狀態...
git status
echo.

echo [3/5] 添加所有檔案...
git add .
echo 完成
echo.

echo [4/5] 提交變更...
set /p commit_msg="請輸入提交訊息 (直接按 Enter 使用預設): "
if "%commit_msg%"=="" set commit_msg=Initial commit: ODS to CSV converter tool
git commit -m "%commit_msg%"
echo.

echo [5/5] 設定遠端倉庫...
echo.
echo 請選擇：
echo 1. 已有 GitHub 倉庫，直接推送
echo 2. 需要建立新的 GitHub 倉庫
echo.
set /p choice="請輸入選項 (1 或 2): "

if "%choice%"=="1" (
    set /p repo_url="請輸入 GitHub 倉庫 URL (例如: https://github.com/username/repo.git): "
    git remote remove origin 2>nul
    git remote add origin %repo_url%
    echo.
    echo 正在推送到 GitHub...
    git branch -M main
    git push -u origin main
) else if "%choice%"=="2" (
    echo.
    echo ========================================
    echo   建立新 GitHub 倉庫步驟：
    echo ========================================
    echo.
    echo 1. 前往 https://github.com/new
    echo 2. 輸入倉庫名稱
    echo 3. 選擇 Public 或 Private
    echo 4. 不要勾選「Initialize this repository with a README」
    echo 5. 點擊「Create repository」
    echo 6. 複製倉庫 URL
    echo 7. 重新執行此腳本並選擇選項 1
    echo.
    pause
    exit
) else (
    echo 無效的選項
    pause
    exit
)

echo.
echo ========================================
if errorlevel 0 (
    echo   ✓ 推送成功！
    echo ========================================
) else (
    echo   ✗ 推送失敗
    echo ========================================
    echo.
    echo 可能原因：
    echo 1. 尚未設定 GitHub 認證
    echo 2. 倉庫 URL 錯誤
    echo 3. 沒有推送權限
    echo.
    echo 解決方法：
    echo 1. 設定 GitHub Personal Access Token
    echo 2. 或使用 GitHub Desktop
    echo 3. 或手動執行: git push -u origin main
)
echo.
pause
