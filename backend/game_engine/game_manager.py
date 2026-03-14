"""
游戏管理器
协调整个游戏的流程，管理所有智能体
"""
import asyncio
import json
from typing import Dict, Optional, List
from pathlib import Path

from models.game_state import GameState
from models.player import Player
from models.clue import Clue, SplitClue
from llm_service.llm_client import LLMClient
from llm_service.prompt_builder import PromptBuilder
from agents.director_agent import DirectorAgent
from agents.screenwriter_agent import ScreenwriterAgent
from agents.actor_agent import ActorAgent
from agents.memory_agent import MemoryAgent
from game_engine.clue_manager import ClueManager
from game_engine.time_manager import TimeManager
from storage.memory_store import GameSessionStore
from config.settings import settings


class GameManager:
    """游戏管理器"""

    def __init__(self, game_config_path: str = None):
        self.game_state: Optional[GameState] = None
        self.game_config: Dict = {}
        self.llm_client: Optional[LLMClient] = None
        self.prompt_builder: Optional[PromptBuilder] = None
        self.director: Optional[DirectorAgent] = None
        self.screenwriter: Optional[ScreenwriterAgent] = None
        self.actor: Optional[ActorAgent] = None
        self.memory: Optional[MemoryAgent] = None
        self.clue_manager: Optional[ClueManager] = None
        self.time_manager: Optional[TimeManager] = None
        self.store = GameSessionStore()

        # 加载游戏配置
        if game_config_path:
            self.load_config(game_config_path)

    def load_config(self, config_path: str) -> None:
        """加载游戏配置"""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.game_config = json.load(f)

    def initialize(self) -> None:
        """初始化游戏"""
        # 创建游戏状态
        self._create_game_state()

        # 初始化LLM客户端
        self._initialize_llm_client()

        # 初始化Prompt构建器
        self.prompt_builder = PromptBuilder()

        # 初始化智能体
        self.director = DirectorAgent(
            self.llm_client,
            self.prompt_builder,
            self.game_state
        )
        self.screenwriter = ScreenwriterAgent(
            self.llm_client,
            self.prompt_builder
        )
        self.actor = ActorAgent(
            self.llm_client,
            self.prompt_builder,
            self.game_config.get("npcs", {})
        )

        # 初始化管理器
        self.memory = MemoryAgent(self.game_state)
        self.clue_manager = ClueManager(self.game_state)
        self.time_manager = TimeManager(self.game_state)

    def _create_game_state(self) -> None:
        """创建游戏状态"""
        # 创建线索
        clues = {}
        for clue_config in self.game_config.get("clues", []):
            clue = Clue(**clue_config)
            clues[clue.id] = clue

        # 创建拆分线索
        split_clues = {}
        for split_config in self.game_config.get("split_clues", []):
            pieces = [
                SplitClue(**piece) if not isinstance(piece, dict) else piece
                for piece in split_config.get("pieces", [])
            ]
            # 修正：SplitClue的pieces应该是CluePiece对象列表
            from models.clue import CluePiece
            piece_objects = [CluePiece(**piece) for piece in split_config.get("pieces", [])]
            split_clue = SplitClue(
                id=split_config["id"],
                pieces=piece_objects
            )
            split_clues[split_clue.id] = split_clue

        # 创建玩家
        players = {}
        for player_config in self.game_config.get("players", []):
            player = Player.from_config(
                player_config["id"],
                player_config
            )
            players[player.player_id] = player

        # 创建游戏状态
        locs = {}
        for loc in self.game_config.get("locations", []):
            locs[loc["id"]] = loc
        # 创建NPC字典
        npcs_dict = {}
        for npc in self.game_config.get("npcs", []):
            npcs_dict[npc["id"]] = npc
        self.game_state = GameState(
            game_id=self.game_config["game_id"],
            title=self.game_config["title"],
            core_truth=self.game_config["core_truth"],
            background=self.game_config["background"],
            ending_timeout=self.game_config["ending_timeout"],
            ending_success=self.game_config["ending_success"],
            max_duration_minutes=self.game_config.get("duration_minutes", 30),
            players=players,
            npcs=npcs_dict,
            clues=clues,
            split_clues=split_clues,
            locations=locs
        )

    def _initialize_llm_client(self) -> None:
        """初始化LLM客户端"""
        provider = settings.LLM_PROVIDER.lower()

        if provider == "openai":
            self.llm_client = LLMClient(
                provider="openai",
                api_key=settings.OPENAI_API_KEY,
                api_base=settings.OPENAI_API_BASE,
                model=settings.OPENAI_MODEL
            )
        elif provider == "claude":
            self.llm_client = LLMClient(
                provider="claude",
                api_key=settings.CLAUDE_API_KEY,
                api_base=settings.CLAUDE_API_BASE,
                model=settings.CLAUDE_MODEL
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

    async def start_game(self) -> Dict:
        """开始游戏"""
        if not self.game_state:
            raise ValueError("Game not initialized")

        self.game_state.status = "playing"
        self.time_manager.start()
        self.time_manager.start_timer_task()

        # 保存会话
        self.store.create_session(
            self.game_state.game_id,
            self.game_state.model_dump()
        )

        return {
            "status": "started",
            "game_id": self.game_state.game_id,
            "title": self.game_state.title,
            "background": self.game_state.background
        }

    async def process_player_action(
        self,
        player_id: str,
        action_data: Dict
    ) -> Dict:
        """处理玩家行动"""
        try:
            # 步骤1：记录玩家行动
            print(f"Processing action for player {player_id}: {action_data}")
            action = action_data.get("action")
            location = action_data.get("location")
            self.memory.record_player_action(player_id, action, location)

            # 步骤2：查询玩家知识
            player_summary = self.memory.get_player_summary(player_id)

            # 步骤3：导演决策
            player_actions = [
                {
                    "player_id": player_id,
                    "action": action,
                    "location": location,
                    "data": action_data
                }
            ]
            print(f"Player actions for director: {player_actions}")
            director_instruction = await self.director.make_decision(player_actions)
            print(f"Director instruction: {director_instruction}")

            # 步骤4：执行指令
            result = await self._execute_director_instruction(
                director_instruction,
                player_id
            )

            # 步骤5：更新记忆
            if "clue_id" in result:
                self.memory.update_player_knowledge(player_id, result["clue_id"])

            # 检查是否与NPC交互
            if action_data.get("type") == "npc_interaction":
                npc_id = action_data.get("npc_id")
                player_input = action_data.get("input", "")
                topics = action_data.get("topics", [])
                self.memory.record_npc_interaction(player_id, npc_id, topics)

            # 更新会话
            self.store.update_session(
                self.game_state.game_id,
                {"game_data": self.game_state.model_dump()}
            )

            # 检查结局条件
            print(f"Checking ending conditions for game {self.game_state.game_id}")
            ending_type = self.director.check_ending_conditions()
            if ending_type:
                return await self._trigger_ending(ending_type)

            return result

        except Exception as e:
            import traceback
            error_detail = {
                "error": str(e),
                "traceback": traceback.format_exc(),
                "player_id": player_id,
                "action_data": action_data
            }
            print(f"ERROR in process_player_action: {error_detail}")
            # 返回一个友好的错误响应
            return {
                "error": True,
                "message": f"处理行动时出错: {str(e)}",
                "scene_text": "您环顾四周，发现这里似乎有些异常...",
                "next_actions": ["look_around", "move"],
                "director_instruction": {
                    "to_screenwriter": {
                        "action": "generate_scene",
                        "scene_type": "默认场景",
                        "hint_strength": "weak"
                    }
                }
            }

    async def _execute_director_instruction(
        self,
        instruction: Dict,
        player_id: str
    ) -> Dict:
        """执行导演指令"""
        # 处理嵌套的director_instruction结构
        director_instruction = instruction.get("director_instruction", {})
        # 如果director_instruction仍然包含director_instruction字段，进一步提取
        if isinstance(director_instruction, dict) and "director_instruction" in director_instruction:
            director_instruction = director_instruction["director_instruction"]
        result = {}

        # 检查是否触发结局
        ending_trigger = director_instruction.get("ending_trigger")
        if ending_trigger and ending_trigger.get("trigger_ending"):
            ending_type = ending_trigger.get("ending_type")
            return await self._trigger_ending(ending_type)

        # 执行编剧指令
        to_screenwriter = director_instruction.get("to_screenwriter")
        if to_screenwriter:
            screenwriter_result = await self._execute_screenwriter_instruction(
                to_screenwriter,
                player_id
            )
            result.update(screenwriter_result)

        # 执行演员指令
        to_actor = director_instruction.get("to_actor")
        if to_actor:
            actor_result = await self._execute_actor_instruction(
                to_actor,
                player_id
            )
            result.update(actor_result)

        return result

    async def _execute_screenwriter_instruction(
        self,
        instruction: Dict,
        player_id: str
    ) -> Dict:
        """执行编剧指令"""
        action = instruction.get("action")

        if action == "generate_scene":
            context = self._build_screenwriter_context(player_id)
            result = await self.screenwriter.generate_scene(instruction, context)
            return result

        elif action == "generate_clue":
            clue_id = instruction.get("clue_to_reveal")
            clue = self.game_state.get_clue(clue_id)

            if clue:
                player = self.game_state.get_player(player_id)
                result = await self.screenwriter.generate_clue_description(
                    clue_id,
                    clue.content,
                    player.name if player else player_id,
                    instruction.get("location")
                )
                result["clue_id"] = clue_id
                return result

        return {}

    async def _execute_actor_instruction(
        self,
        instruction: Dict,
        player_id: str
    ) -> Dict:
        """执行演员指令"""
        action = instruction.get("action")

        if action == "npc_speak":
            npc_id = instruction.get("npc")
            result = await self.actor.handle_player_interaction(
                player_id,
                npc_id,
                "",  # 玩家输入（如果有）
                {"hint_type": instruction.get("hint_type")}
            )
            return result

        elif action == "npc_action":
            npc_id = instruction.get("npc")
            target_players = instruction.get("target_players", [])
            result = await self.actor.generate_npc_action(
                npc_id,
                instruction.get("hint_type", "generic"),
                target_players
            )
            return result

        return {}

    def _build_screenwriter_context(self, player_id: str) -> Dict:
        """构建编剧上下文"""
        player = self.game_state.get_player(player_id)
        if not player:
            return {}

        return {
            "player_name": player.name,
            "time_of_day": "下午",
            "already_seen": [],
            "current_location": player.memory.current_location
        }

    async def _trigger_ending(self, ending_type: str) -> Dict:
        """触发结局"""
        self.game_state.trigger_ending(ending_type)
        self.time_manager.stop()

        # 生成结局场景
        game_summary = {
            "players": self.memory.get_all_players_summary(),
            "game_time_minutes": self.game_state.game_time_minutes
        }

        ending_scene = await self.screenwriter.generate_ending_scene(
            ending_type,
            game_summary
        )

        return {
            "ending_triggered": True,
            "ending_type": ending_type,
            "scene": ending_scene,
            "game_summary": game_summary
        }

    async def cleanup(self) -> None:
        """清理资源"""
        if self.time_manager:
            self.time_manager.stop()

        if self.llm_client:
            await self.llm_client.close()

    def get_game_status(self) -> Dict:
        """获取游戏状态"""
        if not self.game_state:
            return {"status": "not_initialized"}

        return {
            "game_id": self.game_state.game_id,
            "status": self.game_state.status,
            "title": self.game_state.title,
            "time_remaining": self.time_manager.get_remaining_time() if self.time_manager else 0,
            "players_count": len(self.game_state.players),
            "active_players": len(self.game_state.get_all_active_players())
        }


# 全局游戏管理器实例
_global_game_manager: Optional[GameManager] = None


def get_game_manager(config_path: str = None) -> GameManager:
    """获取全局游戏管理器实例"""
    global _global_game_manager

    if _global_game_manager is None:
        _global_game_manager = GameManager(config_path)
        _global_game_manager.initialize()

    return _global_game_manager