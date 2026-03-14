# 快速开始指南

## 前置条件

1. Python 3.9+
2. Node.js 18+
3. OpenAI API Key 或 Claude API Key

## 安装步骤

### 1. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，填入你的API密钥
# 如果你使用OpenAI：
OPENAI_API_KEY=your_openai_api_key_here

# 如果你使用Claude：
CLAUDE_API_KEY=your_claude_api_key_here
LLM_PROVIDER=claude
```

### 2. 启动项目

#### macOS/Linux 用户

```bash
# 使用启动脚本
./start.sh
```

#### Windows 用户

```bash
# 双击运行 start.bat
# 或在命令行中执行
start.bat
```

#### 手动启动

**后端：**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r ../requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**前端：**
```bash
cd frontend
npm install
npm run dev
```

### 3. 访问游戏

- 游戏界面：http://localhost:3000
- 后端API：http://localhost:8000
- API文档：http://localhost:8000/docs

## 游戏玩法

1. **开始游戏**：点击"开始游戏"按钮
2. **选择玩家**：在URL中添加`?player_id=A/B/C`来选择角色
3. **进行游戏**：
   - 观察场景描述
   - 点击操作按钮进行行动
   - 与NPC对话
   - 收集线索
4. **时间限制**：游戏时长30分钟，时间耗尽自动触发结局

## 开发调试

### 查看后端日志

```bash
# 如果使用后台启动
tail -f backend.log

# 如果在前台启动，日志会直接显示在终端
```

### 测试API

使用浏览器访问 http://localhost:8000/docs 进行API测试

### 常见问题

**问题1：API调用失败**
- 检查.env文件中的API密钥是否正确
- 确认API密钥有足够的配额

**问题2：前端无法连接后端**
- 确认后端服务是否启动（访问 http://localhost:8000/health）
- 检查vite.config.js中的代理配置

**问题3：游戏状态丢失**
- 确认后端服务正常运行
- 检查是否有多个后端实例在运行

## 项目结构

```
AI_script_game/
├── backend/          # 后端代码（Python/FastAPI）
│   ├── agents/       # 四智能体
│   ├── game_engine/  # 游戏引擎
│   ├── llm_service/  # LLM服务
│   └── routes/       # API路由
├── frontend/         # 前端代码（React）
│   └── src/
│       ├── components/
│       └── store/
└── config/           # 配置文件
```

## 下一步

- 阅读完整文档：README.md
- 查看剧本设计：起始剧情.md
- 了解技术架构：技术方案.md
