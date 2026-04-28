@echo off
echo ========================================
echo 宠物领养平台 - 后端服务启动
echo ========================================
echo.

cd /d "%~dp0backend"

echo [1/3] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请确保已安装Python并添加到PATH
    echo.
    pause
    exit /b 1
)
echo [OK] Python已就绪

echo.
echo [2/3] 检查并安装依赖...
if not exist "venv" (
    echo 创建虚拟环境...
    python -m venv venv
)

echo 激活虚拟环境...
call venv\Scripts\activate.bat

echo 安装依赖包...
pip install -r requirements.txt

echo.
echo [3/3] 初始化数据库并启动服务...
echo.

if not exist "instance\pet_adoption.db" (
    echo 初始化数据库...
    flask init-db
    echo.
    echo 导入示例数据...
    flask seed-data
)

echo.
echo ========================================
echo 后端服务启动中...
echo 服务地址: http://localhost:5000
echo API文档: http://localhost:5000/api
echo ========================================
echo.

python run.py
