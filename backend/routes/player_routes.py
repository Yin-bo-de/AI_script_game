"""
玩家相关API路由
"""
from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
from game_engine.game_manager import get_game_manager
from loguru import logger

router = APIRouter(prefix="/player", tags=["player"])


@router.post("/join")
async def join_player(join_data: Dict[str, Any]) -> Dict[str, Any]:
    """玩家加入游戏"""
    try:
        logger.info(f"Joining player with data: {join_data}")
        manager = get_game_manager()

        player_id = join_data.get("player_id")
        name = join_data.get("name")

        if not player_id:
            raise HTTPException(status_code=400, detail="player_id is required")

        player = manager.game_state.get_player(player_id)

        if not player:
            raise HTTPException(status_code=404, detail=f"Player {player_id} not found")

        if name:
            player.name = name
        logger.info(f"Player {player_id} joined with name {name}")
        return {
            "status": "joined",
            "player_id": player.player_id,
            "name": player.name,
            "role": player.role
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{player_id}")
async def get_player(player_id: str) -> Dict[str, Any]:
    """获取玩家信息"""
    try:
        logger.info(f"Fetching player {player_id}")
        manager = get_game_manager()
        player = manager.game_state.get_player(player_id)

        if not player:
            raise HTTPException(status_code=404, detail="Player not found")
        logger.info(f"Player {player_id} found: {player}")
        return player.get_summary()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{player_id}/clues")
async def get_player_clues(player_id: str) -> Dict[str, Any]:
    """获取玩家的线索"""
    try:
        logger.info(f"Fetching clues for player {player_id}")
        manager = get_game_manager()
        player = manager.game_state.get_player(player_id)

        if not player:
            raise HTTPException(status_code=404, detail="Player not found")

        clues = []
        for clue_id in player.memory.discovered_clues:
            clue = manager.game_state.get_clue(clue_id)
            if clue:
                clues.append({
                    "id": clue.id,
                    "content": clue.content,
                    "description": clue.description,
                    "type": clue.type,
                    "location": clue.location
                })
        logger.info(f"Clues found for player {player_id}: {clues}")
        return {
            "player_id": player_id,
            "clues": clues
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{player_id}/summary")
async def get_player_summary(player_id: str) -> Dict[str, Any]:
    """获取玩家摘要"""
    try:
        logger.info(f"Fetching summary for player {player_id}")
        manager = get_game_manager()
        player = manager.game_state.get_player(player_id)

        if not player:
            raise HTTPException(status_code=404, detail="Player not found")
        logger.info(f"Summary for player {player_id}: {player.get_summary()}")
        return player.get_summary()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list")
async def list_players() -> Dict[str, Any]:
    """列出所有玩家"""
    try:
        logger.info("Listing all players")
        manager = get_game_manager()

        players = [
            {
                "player_id": player.player_id,
                "name": player.name,
                "role": player.role,
                "is_active": player.is_active,
                "current_location": player.memory.current_location
            }
            for player in manager.game_state.players.values()
        ]
        logger.info(f"Players found: {players}")
        return {
            "players": players,
            "total_count": len(players),
            "active_count": len([p for p in players if p["is_active"]])
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{player_id}/move")
async def move_player(player_id: str, move_data: Dict[str, Any]) -> Dict[str, Any]:
    """移动玩家到新位置"""
    try:
        logger.info(f"Moving player {player_id} to new location")
        manager = get_game_manager()
        player = manager.game_state.get_player(player_id)

        if not player:
            raise HTTPException(status_code=404, detail="Player not found")

        new_location = move_data.get("location")
        if not new_location:
            raise HTTPException(status_code=400, detail="location is required")

        if new_location not in manager.game_state.locations:
            raise HTTPException(status_code=404, detail=f"Location {new_location} not found")

        player.move_to(new_location)
        manager.memory.record_player_action(player_id, "move_to", new_location)
        logger.info(f"Player {player_id} moved to {new_location}")
        return {
            "status": "moved",
            "player_id": player_id,
            "new_location": new_location
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{player_id}/suspicion")
async def set_suspicion(player_id: str, suspicion_data: Dict[str, Any]) -> Dict[str, Any]:
    """设置玩家的怀疑对象"""
    try:
        logger.info(f"Setting suspicion for player {player_id}")
        manager = get_game_manager()
        player = manager.game_state.get_player(player_id)

        if not player:
            raise HTTPException(status_code=404, detail="Player not found")

        target = suspicion_data.get("target")
        if target:
            player.set_suspicion(target)
            manager.memory.record_player_action(
                player_id,
                "set_suspicion",
                player.memory.current_location,
                {"target": target}
            )
        logger.info(f"Player {player_id} set suspicion to {target}")
        return {
            "status": "suspicion_set",
            "player_id": player_id,
            "suspicion_target": player.memory.suspicion_target
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
