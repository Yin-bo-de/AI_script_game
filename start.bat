@echo off
REM AI驱动悬疑推理游戏 - Windows启动脚本

echo ==========================================
echo   AI驱动悬疑推理游戏
echo   红鲱鱼与金丝雀
echo ==========================================

REM 检查.env文件
if not exist ".env" (
    echo.
    echo 警告：未找到.env文件
    echo 请复制.env.example为.env并填入你的API密钥：
    echo   copy .env.example .env
    echo   然后编辑.env文件，填入OPENAI_API_KEY或CLAUDE_API_KEY
    echo.
    pause
    exit /b 1
)

echo.
echo 启动后端服务...
cd backend

REM 检查虚拟环境
if not exist "venv" (
    echo 创建Python虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 安装依赖
echo 检查Python依赖...
pip install -q -r ..\requirements.txt

REM 启动后端服务（在新窗口中）
start "AI Game Backend" cmd /k "uvicorn main:app --reload --host 0.0.0.0 --port 8000"

cd ..

echo.
echo 启动前端服务...
cd frontend

REM 检查node_modules
if not exist "node_modules" (
    echo 安装前端依赖...
    call npm install
)

REM 启动前端开发服务器
echo 前端服务启动于 http://localhost:3000
echo.
echo ==========================================
echo   服务已启动！
echo   前端：http://localhost:3000
echo   后端：http://localhost:8000
echo   API文档：http://localhost:8000/docs
echo ==========================================
echo.

npm run dev

pause
