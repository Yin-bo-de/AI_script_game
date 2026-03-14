"""
FastAPI主入口
"""
import sys
import os
from pathlib import Path

# 添加backend目录到Python路径
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from config.settings import settings
from routes.game_routes import router as game_router
from routes.player_routes import router as player_router
from game_engine.game_manager import get_game_manager


# 生命周期管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化游戏管理器
    print("Starting AI Mystery Game...")
    print(f"LLM Provider: {settings.LLM_PROVIDER}")
    print(f"Game Duration: {settings.GAME_DURATION_MINUTES} minutes")

    # 初始化游戏管理器
    try:
        config_path = "/Users/yinbo/AI_Project/AI_script_game/backend/config/game_config.json"
        manager = get_game_manager(config_path=config_path)
        print(f"Game initialized: {manager.game_state.title if manager.game_state else 'Loading...'}")
    except Exception as e:
        print(f"Warning: Could not initialize game manager: {e}")

    yield

    # 关闭时清理
    print("Shutting down...")
    try:
        manager = get_game_manager()
        await manager.cleanup()
    except Exception as e:
        print(f"Error during cleanup: {e}")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(game_router, prefix="/api")
app.include_router(player_router, prefix="/api")


# 健康检查
@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.VERSION
    }


# 根路径
@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "AI Mystery Game Backend",
        "version": settings.VERSION,
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )