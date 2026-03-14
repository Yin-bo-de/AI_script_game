"""
游戏相关API路由
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from game_engine.game_manager import get_game_manager
from loguru import logger

router = APIRouter(prefix="/game", tags=["game"])


@router.get("/status")
async def get_game_status() -> Dict[str, Any]:
    """获取游戏状态"""
    try:
        logger.info("Fetching game status")
        manager = get_game_manager()
        logger.info(f"Game manager obtained: {manager}")
        return manager.get_game_status()
    except Exception as e:
        logger.error(f"Error fetching game status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start")
async def start_game() -> Dict[str, Any]:
    """开始游戏"""
    try:
        logger.info("Starting game")
        manager = get_game_manager()
        result = await manager.start_game()
        logger.info(f"Game started successfully: {result}")
        return result
    except Exception as e:
        logger.error(f"Error starting game: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/action")
async def process_action(action_data: Dict[str, Any]) -> Dict[str, Any]:
    """处理玩家行动"""
    try:
        logger.info(f"Received action data: {action_data}")
        manager = get_game_manager()
        logger.info(f"Game manager obtained: {manager}")
        player_id = action_data.get("player_id")
        if not player_id:
            raise HTTPException(status_code=400, detail="player_id is required")

        result = await manager.process_player_action(player_id, action_data)
        logger.info(f"Action processed for player {player_id}: {result}")
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/clues/{player_id}")
async def get_player_clues(player_id: str) -> Dict[str, Any]:
    """获取玩家的线索"""
    try:
        logger.info(f"Fetching clues for player {player_id}")
        manager = get_game_manager()
        player = manager.game_state.get_player(player_id)
        logger.info(f"Player obtained: {player}")
        if not player:
            raise HTTPException(status_code=404, detail="Player not found")

        return {
            "player_id": player_id,
            "clues": [
                {
                    "id": clue_id,
                    "content": manager.game_state.get_clue(clue_id).content
                }
                for clue_id in player.memory.discovered_clues
            ]
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/time")
async def get_game_time() -> Dict[str, int]:
    """获取游戏时间"""
    try:
        logger.info("Fetching game time")
        manager = get_game_manager()

        if not manager.time_manager:
            return {
                "elapsed": 0,
                "remaining": 30
            }

        return {
            "elapsed": manager.time_manager.get_elapsed_time(),
            "remaining": manager.time_manager.get_remaining_time()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/locations")
async def get_locations() -> Dict[str, Any]:
    """获取所有位置"""
    try:
        logger.info("Fetching locations")
        manager = get_game_manager()

        if not manager.game_state:
            return {"locations": []}

        return {
            "locations": [
                {
                    "id": loc_id,
                    "name": loc_data.get("name", loc_id),
                    "base_description": loc_data.get("base_description", ""),
                    "available_actions": loc_data.get("available_actions", [])
                }
                for loc_id, loc_data in manager.game_state.locations.items()
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/npcs")
async def get_npcs() -> Dict[str, Any]:
    """获取所有NPC"""
    try:
        logger.info("Fetching NPCs")
        manager = get_game_manager()
        logger.info(f"Game manager obtained: {manager}")

        if not manager.game_state:
            return {"npcs": []}

        return {
            "npcs": [
                {
                    "id": npc_id,
                    "name": npc_data.get("name", npc_id),
                    "personality": npc_data.get("personality", ""),
                    "speaking_style": npc_data.get("speaking_style", "")
                }
                for npc_id, npc_data in manager.game_state.npcs.items()
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/initialize")
async def initialize_game() -> Dict[str, Any]:
    """初始化游戏（开发用）"""
    try:
        logger.info("Initializing game")
        manager = get_game_manager()
        logger.info(f"Game manager obtained: {manager}")
        manager.initialize()
        return {
            "status": "initialized",
            "game_id": manager.game_state.game_id if manager.game_state else "",
            "title": manager.game_state.title if manager.game_state else ""
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
