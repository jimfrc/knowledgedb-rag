@echo off

:: 启动服务脚本
echo ====================
echo 知识管理系统启动脚本
echo ====================

:: 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误：未检测到Python，请先安装Python 3.12或更高版本
    pause
    exit /b 1
)

:: 检查Node.js是否安装
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误：未检测到Node.js，请先安装Node.js
    pause
    exit /b 1
)

:: 设置颜色
echo 正在准备启动服务...

:: 启动后端服务
echo.
echo 1. 启动后端服务...
start "Backend Server" cmd /k "cd backend && ..\.venv\Scripts\activate && python main.py"

:: 等待后端服务启动
ping 127.0.0.1 -n 3 >nul

:: 启动前端服务
echo.
echo 2. 启动前端服务...
start "Frontend Server" cmd /k "cd frontend && npm run dev"

:: 等待前端服务启动
ping 127.0.0.1 -n 3 >nul

echo.
echo ====================
echo 服务启动完成！
echo ====================
echo 后端服务运行在: http://localhost:8000
echo 前端服务运行在: http://localhost:5174 (或其他可用端口)
echo.
echo 请在浏览器中访问前端服务地址开始使用知识管理系统。
echo.
echo 按任意键关闭此窗口...
pause >nul