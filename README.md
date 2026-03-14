# AI驱动的个性化悬疑推理游戏

融合剧本杀的核心乐趣与大模型的动态生成能力，实现四智能体协作模式的悬疑推理游戏。

## 项目特性

- **四智能体架构**：导演、编剧、演员、记忆智能体协同工作
- **动态线索分配**：根据玩家行为智能分配线索
- **线索拆分机制**：支持将线索拆分给不同玩家，需要信息交换
- **时间限制系统**：30分钟游戏时长，时间耗尽触发结局
- **AI动态生成**：基于LLM的实时场景和对话生成

## 技术栈

### 后端
- Python 3.9+
- FastAPI (异步Web框架)
- OpenAI GPT-4 / Claude API
- Pydantic (数据验证)

### 前端
- React 18
- Vite (构建工具)
- Zustand (状态管理)
- Tailwind CSS (样式)
- Axios (HTTP客户端)

## 快速开始

### 环境准备

1. 克隆项目
```bash
git clone <repository-url>
cd AI_script_game
```

2. 创建虚拟环境（后端）
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. 安装依赖
```bash
# 后端
pip install -r ../requirements.txt

# 前端
cd ../frontend
npm install
```

4. 配置环境变量
```bash
cd ..
cp .env.example .env
# 编辑 .env 文件，填入你的API密钥
```

### 启动项目

#### 启动后端
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 启动前端
```bash
cd frontend
npm run dev
```

5. 访问应用
- 前端：http://localhost:3000
- 后端API文档：http://localhost:8000/docs

## 项目结构

```
AI_script_game/
├── backend/                   # 后端代码
│   ├── main.py               # FastAPI入口
│   ├── config/               # 配置文件
│   │   ├── settings.py       # 全局配置
│   │   ├── prompts/          # Prompt模板
│   │   └── game_config.json  # 剧本配置
│   ├── agents/               # 四智能体
│   │   ├── director_agent.py     # 导演智能体
│   │   ├── screenwriter_agent.py # 编剧智能体
│   │   ├── actor_agent.py        # 演员智能体
│   │   └── memory_agent.py       # 记忆智能体
│   ├── game_engine/          # 游戏引擎
│   │   ├── game_manager.py       # 游戏管理器
│   │   ├── clue_manager.py       # 线索管理器
│   │   └── time_manager.py       # 时间管理器
│   ├── models/               # 数据模型
│   │   ├── player.py
│   │   ├── clue.py
│   │   └── game_state.py
│   ├── llm_service/          # LLM服务
│   │   ├── llm_client.py
│   │   └── prompt_builder.py
│   ├── storage/              # 存储层
│   │   └── memory_store.py
│   └── routes/              # API路由
│       ├── game_routes.py
│       └── player_routes.py
├── frontend/                # 前端代码
│   ├── src/
│   │   ├── components/       # React组件
│   │   ├── store/           # Zustand状态管理
│   │   └── services/        # API服务
│   └── index.html
├── requirements.txt          # Python依赖
└── README.md
```

## 核心智能体说明

### 1. 导演智能体 (Director Agent)
- **职责**：全局叙事控制、剧情走向协调
- **能力**：知道核心真相、所有线索、每个玩家的知识状态
- **决策**：根据时间和玩家进度，决定下一步给谁什么线索、安排哪个NPC出场

### 2. 编剧智能体 (Screenwriter Agent)
- **职责**：生成场景描述、环境信息、线索发现文案
- **能力**：维持维多利亚时代语言风格、线索自然融入场景
- **输出**：scene_text（<150字）、clue_added、next_allowed_actions

### 3. 演员智能体 (Actor Agent)
- **职责**：扮演所有NPC（管家、老仆人等），与玩家对话
- **能力**：每个NPC有独立性格、说话方式、秘密
- **约束**：管家永远不能承认自己是凶手；老仆人渐进式透露信息

### 4. 记忆智能体 (Memory Agent)
- **职责**：追踪每个玩家的知识状态、行为历史、怀疑对象
- **数据结构**：实体-组件架构，每个玩家有独立的PlayerMemory实例
- **关键功能**：避免重复发放线索、检查拆分线索是否拼全、判断是否需要暗示

## 剧本配置

剧本配置位于 `backend/config/game_config.json`，包含：
- 玩家角色设定
- NPC配置
- 线索库（支持拆分线索）
- 场景描述
- 游戏参数

## 开发路线

### Phase 1: 核心智能体验证 ✅
- [x] 搭建Python项目，实现LLM客户端封装
- [x] 实现四智能体基础架构
- [x] 实现线索管理器（拆分分配逻辑）
- [x] 实现游戏引擎主逻辑
- [ ] 手动测试验证

### Phase 2: 游戏引擎与单机版
- [ ] 实现完整的FastAPI路由
- [ ] 实现React前端完整功能
- [ ] 端到端测试

### Phase 3: 演员智能体与多人版
- [ ] 实现WebSocket通信
- [ ] 迁移到Redis存储
- [ ] 多人联调测试

### Phase 4: 优化与扩展
- [ ] 性能优化（LLM缓存）
- [ ] 体验优化（动画、音效）
- [ ] 剧本创作工具
- [ ] 部署准备

## 测试

### 运行后端测试
```bash
cd backend
pytest
```

### 手动测试流程
1. 启动后端和前端
2. 打开浏览器访问 http://localhost:3000
3. 点击"开始游戏"
4. 选择玩家角色
5. 进行游戏操作（观察、搜查、对话）
6. 检查线索是否正确分配
7. 验证时间倒计时
8. 等待结局触发

## 剧本：红鲱鱼与金丝雀

- **时间**：1925年，英格兰乡间黑橡树庄园
- **玩家**：3人（侄子、律师、女仆）
- **核心真相**：管家格雷为十年前被主人害死的妹妹玛莉·刘易斯复仇
- **游戏时长**：30分钟

详见 `起始剧情.md`

## 贡献

欢迎贡献代码、报告问题或提出建议！

## 许可

MIT License

## 联系方式

如有问题，请通过以下方式联系：
- 创建Issue
- 提交Pull Request
- 邮件联系
