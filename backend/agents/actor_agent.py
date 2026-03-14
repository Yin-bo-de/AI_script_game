"""
演员智能体
扮演所有NPC，与玩家对话
"""
import json
import asyncio
from typing import Dict, Optional, List
from llm_service.llm_client import LLMClient, LLMMessage
from llm_service.prompt_builder import PromptBuilder


class ActorAgent:
    """演员智能体"""

    def __init__(
        self,
        llm_client: LLMClient,
        prompt_builder: PromptBuilder,
        npc_configs: Dict[str, Dict]
    ):
        self.llm_client = llm_client
        self.prompt_builder = prompt_builder
        self.npc_configs = npc_configs
        self.npc_states: Dict[str, Dict] = {}

        # 初始化NPC状态
        for npc in npc_configs:
            npc_id = npc["id"]
            self.npc_states[npc_id] = {
                "already_said": [],
                "mood": "normal",
                "interaction_count": 0
            }

    async def handle_player_interaction(
        self,
        player_id: str,
        npc_id: str,
        player_input: str,
        context: Optional[Dict] = None
    ) -> Dict:
        """处理玩家与NPC的交互"""
        # 更新NPC状态
        self._update_npc_state(npc_id)

        # 构建指令
        instruction = {
            "action": "npc_speak",
            "npc": npc_id,
            "target_players": [player_id],
            "hint_type": context.get("hint_type") if context else None,
            "trigger": context.get("trigger") if context else None
        }

        # 构建上下文
        npc_context = {
            "npc_state": self.npc_states.get(npc_id, {}),
            "player_input": player_input,
            "player_id": player_id
        }

        if context:
            npc_context.update(context)

        # 构建Prompt
        messages = self.prompt_builder.build_actor_prompt(
            instruction,
            npc_context
        )

        # 调用LLM
        response = await self.llm_client.chat(
            messages=messages,
            temperature=0.8,
            max_tokens=400
        )

        # 解析响应
        try:
            result = self._parse_response(response)
            self._update_npc_from_result(npc_id, result)
            return result
        except json.JSONDecodeError:
            # 如果解析失败，返回简单的文本响应
            return {
                "npc_response": response,
                "npc_state_update": {},
                "hint_delivered": False
            }

    async def generate_npc_action(
        self,
        npc_id: str,
        action_type: str,
        target_players: List[str],
        context: Optional[Dict] = None
    ) -> Dict:
        """生成NPC动作"""
        instruction = {
            "action": "npc_action",
            "npc": npc_id,
            "target_players": target_players,
            "action_type": action_type
        }

        npc_context = {
            "npc_state": self.npc_states.get(npc_id, {}),
            "action_type": action_type
        }

        if context:
            npc_context.update(context)

        # 构建Prompt
        messages = self.prompt_builder.build_actor_prompt(
            instruction,
            npc_context
        )

        # 调用LLM
        response = await self.llm_client.chat(
            messages=messages,
            temperature=0.7,
            max_tokens=300
        )

        # 解析响应
        try:
            result = self._parse_response(response)
            return result
        except json.JSONDecodeError:
            return {
                "action_description": response,
                "npc_state_update": {}
            }

    def _update_npc_state(self, npc_id: str) -> None:
        """更新NPC状态"""
        if npc_id in self.npc_states:
            self.npc_states[npc_id]["interaction_count"] += 1

    def _update_npc_from_result(self, npc_id: str, result: Dict) -> None:
        """根据结果更新NPC状态"""
        if npc_id in self.npc_states and "npc_state_update" in result:
            state_update = result["npc_state_update"]

            if "already_said" in state_update:
                new_topics = [
                    topic for topic in state_update["already_said"]
                    if topic not in self.npc_states[npc_id]["already_said"]
                ]
                self.npc_states[npc_id]["already_said"].extend(new_topics)

            if "mood" in state_update:
                self.npc_states[npc_id]["mood"] = state_update["mood"]

    def _parse_response(self, response: str) -> Dict:
        """解析LLM响应"""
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
            # 如果解析失败，返回简单的文本响应
            return {
                "npc_response": response,
                "npc_state_update": {},
                "hint_delivered": False
            }

    def get_npc_config(self, npc_id: str) -> Optional[Dict]:
        """获取NPC配置"""
        return self.npc_configs.get(npc_id)

    def get_npc_state(self, npc_id: str) -> Optional[Dict]:
        """获取NPC状态"""
        return self.npc_states.get(npc_id)

    def reset_npc_state(self, npc_id: str) -> None:
        """重置NPC状态"""
        if npc_id in self.npc_configs:
            self.npc_states[npc_id] = {
                "already_said": [],
                "mood": "normal",
                "interaction_count": 0
            }
