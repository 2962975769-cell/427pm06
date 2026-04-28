@echo off
echo ========================================
echo 宠物领养平台 - 前端服务启动
echo ========================================
echo.

cd /d "%~dp0frontend"

echo [1/3] 检查Node.js环境...
node --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Node.js，请确保已安装Node.js并添加到PATH
    echo.
    pause
    exit /b 1
)
echo [OK] Node.js已就绪

echo.
echo [2/3] 安装依赖...
if not exist "node_modules" (
    echo 正在安装依赖包，请稍候...
    npm install
) else (
    echo 依赖已存在，跳过安装
)

echo.
echo [3/3] 启动开发服务器...
echo.
echo ========================================
echo 前端服务启动中...
echo 服务地址: http://localhost:3000
echo ========================================
echo.

npm run dev
