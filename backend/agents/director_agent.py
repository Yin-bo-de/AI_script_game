"""
导演智能体
全局叙事控制、剧情走向协调
"""
import json
from typing import Dict, List, Optional
from llm_service.llm_client import LLMClient
from llm_service.prompt_builder import PromptBuilder
from models.game_state import GameState


class DirectorAgent:
    """导演智能体"""

    def __init__(
        self,
        llm_client: LLMClient,
        prompt_builder: PromptBuilder,
        game_state: GameState
    ):
        self.llm_client = llm_client
        self.prompt_builder = prompt_builder
        self.game_state = game_state

    async def make_decision(self, player_actions: List[Dict]) -> Dict:
        """根据游戏状态做出决策"""
        # 构建游戏状态摘要
        game_state_summary = self._build_game_state_summary()

        # 构建Prompt
        messages = self.prompt_builder.build_director_prompt(
            game_state_summary,
            player_actions
        )

        # 调用LLM
        response = await self.llm_client.chat(
            messages=messages,
            temperature=0.7,
            max_tokens=600
        )

        # 解析响应
        try:
            instruction = self._parse_director_response(response)
            return {"director_instruction": instruction}
        except json.JSONDecodeError:
            # 如果解析失败，返回默认指令
            return self._get_default_instruction()

    def _build_game_state_summary(self) -> Dict:
        """构建游戏状态摘要"""
        return {
            "game_time_minutes": self.game_state.game_time_minutes,
            "time_remaining": self.game_state.get_time_remaining(),
            "players": {
                player_id: {
                    "current_location": player.memory.current_location,
                    "discovered_clues": list(player.memory.discovered_clues),
                    "last_action": player.memory.get_last_action()["action"] if player.memory.get_last_action() else "none",
                    "suspicion_target": player.memory.suspicion_target
                }
                for player_id, player in self.game_state.players.items()
            },
            "split_clues_status": {
                clue_id: self.game_state.check_split_clue_completion(clue_id)
                for clue_id in self.game_state.split_clues.keys()
            }
        }

    def _parse_director_response(self, response: str) -> Dict:
        """解析导演响应"""
        response = response.strip()

        # 提取JSON
        if "```json" in response:
            start = response.find("```json") + 7
            end = response.find("```", start)
            response = response[start:end].strip()
        elif "```" in response:
            start = response.find("```") + 3
            end = response.find("```", start)
            response = response[start:end].strip()

        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # 如果解析失败，返回默认指令
            return self._get_default_instruction()

    def _get_default_instruction(self) -> Dict:
        """获取默认指令"""
        time_remaining = self.game_state.get_time_remaining()

        if time_remaining <= 0:
            return {
                "ending_trigger": {
                    "trigger_ending": True,
                    "ending_type": "timeout"
                }
            }
        elif time_remaining <= 5:
            return {
                "to_screenwriter": {
                    "action": "generate_scene",
                    "scene_type": "最后提醒",
                    "hint_strength": "strong"
                }
            }
        else:
            return {
                "to_screenwriter": {
                    "action": "generate_scene",
                    "scene_type": "继续探索",
                    "hint_strength": "weak"
                }
            }

    def check_ending_conditions(self) -> Optional[str]:
        """检查结局条件"""
        # 检查是否触发真相揭露
        if self.game_state.core_truth_revealed:
            return "success"

        # 检查是否时间耗尽
        if self.game_state.get_time_remaining() <= 0:
            return "timeout"

        # 检查玩家是否放弃
        all_players_gave_up = all(
            player.memory.knowledge_state == "giving_up"
            for player in self.game_state.players.values()
        )
        if all_players_gave_up:
            return "failure"

        return None

    def get_clue_suggestion_for_player(self, player_id: str) -> Optional[str]:
        """为玩家建议线索"""
        player = self.game_state.get_player(player_id)
        if not player:
            return None

        # 获取玩家还不知道的线索
        all_clues = set(self.game_state.clues.keys())
        for split_clue in self.game_state.split_clues.values():
            for piece in split_clue.pieces:
                all_clues.add(piece.piece_id)

        known_clues = player.memory.discovered_clues
        unknown_clues = all_clues - known_clues

        if unknown_clues:
            # 返回第一个未知线索
            return list(unknown_clues)[0]

        return None

    def should_trigger_hint(self, split_clue_id: str) -> bool:
        """判断是否应该触发提示（针对拆分线索）"""
        completion_status = self.game_state.check_split_clue_completion(split_clue_id)

        # 如果有部分碎片被发现，但没有全部发现
        discovered_count = sum(1 for v in completion_status.values() if v)
        total_count = len(completion_status)

        if 0 < discovered_count < total_count:
            # 检查是否已经过了足够时间
            return self.game_state.game_time_minutes >= 15

        return False

    def get_npc_suggestion(self, player_id: str) -> Optional[Dict]:
        """获取NPC建议"""
        player = self.game_state.get_player(player_id)
        if not player:
            return None

        # 根据玩家位置和状态建议NPC
        current_location = player.memory.current_location

        # 如果玩家在厨房，建议老仆人
        if current_location == "厨房":
            return {
                "npc_id": "old_servant",
                "reason": "老仆人在厨房，可以询问十年前的事"
            }

        # 如果玩家在客厅，建议管家
        if current_location == "客厅":
            return {
                "npc_id": "butler",
                "reason": "管家在客厅，可以询问昨晚的事"
            }

        return None
