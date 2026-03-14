#!/bin/bash

# AI驱动悬疑推理游戏 - macOS/Linux启动脚本

echo "=========================================="
echo "  AI驱动悬疑推理游戏"
echo "  红鲱鱼与金丝雀"
echo "=========================================="

# 检查.env文件
if [ ! -f ".env" ]; then
    echo ""
    echo "⚠️  警告：未找到.env文件"
    echo "请复制.env.example为.env并填入你的API密钥："
    echo "  cp .env.example .env"
    echo "  然后编辑.env文件，填入OPENAI_API_KEY或CLAUDE_API_KEY"
    echo ""
    exit 1
fi

echo ""
echo "🚀 启动后端服务..."
cd backend

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建Python虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "检查Python依赖..."
pip install -r ../requirements.txt

# 启动后端服务（在新窗口中）
osascript -e 'tell application "Terminal" to do script "cd '"$(pwd)"' && source venv/bin/activate && uvicorn main:app --reload --host 0.0.0.0 --port 8000"' 2>/dev/null || \
echo "后端服务启动中（在新终端窗口中）..." && \
nohup bash -c "source venv/bin/activate && uvicorn main:app --reload --host 0.0.0.0 --port 8000" > ../backend.log 2>&1 &

cd ..

echo ""
echo "🎨 启动前端服务..."
cd frontend

# 检查node_modules
if [ ! -d "node_modules" ]; then
    echo "安装前端依赖..."
    npm install
fi

# 启动前端开发服务器
echo ""
echo "=========================================="
echo "  ✅ 服务已启动！"
echo "  前端：http://localhost:3000"
echo "  后端：http://localhost:8000"
echo "  API文档：http://localhost:8000/docs"
echo "=========================================="
echo ""

npm run dev
