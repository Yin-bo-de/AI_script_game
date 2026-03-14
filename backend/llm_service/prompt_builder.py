"""
Prompt构建器
用于构建各个智能体的Prompt
"""
from typing import Dict, List, Optional
import json
import os
from llm_service.llm_client import LLMMessage


class PromptBuilder:
    """Prompt构建器基类"""

    def __init__(self, config_dir: str = None):
        self.config_dir = config_dir or "config/prompts"
        self._load_prompt_templates()

    def _load_prompt_templates(self) -> None:
        """加载Prompt模板"""
        self.templates = {}

        template_files = {
            "director": "director_prompt.txt",
            "screenwriter": "screenwriter_prompt.txt",
            "actor": "actor_prompt.txt"
        }

        for agent_type, filename in template_files.items():
            filepath = os.path.join(self.config_dir, filename)
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    self.templates[agent_type] = f.read()

    def build_director_prompt(
        self,
        game_state: Dict,
        player_actions: List[Dict]
    ) -> List[LLMMessage]:
        """构建导演智能体Prompt"""
        template = self.templates.get("director", "")

        context = self._build_director_context(game_state, player_actions)

        messages = [
            LLMMessage(role="system", content=template),
            LLMMessage(role="user", content=context)
        ]

        return messages

    def build_screenwriter_prompt(
        self,
        instruction: Dict,
        context: Dict
    ) -> List[LLMMessage]:
        """构建编剧智能体Prompt"""
        template = self.templates.get("screenwriter", "")

        user_content = json.dumps({
            "instruction": instruction,
            "context": context
        }, ensure_ascii=False, indent=2)

        messages = [
            LLMMessage(role="system", content=template),
            LLMMessage(role="user", content=user_content)
        ]

        return messages

    def build_actor_prompt(
        self,
        instruction: Dict,
        context: Dict
    ) -> List[LLMMessage]:
        """构建演员智能体Prompt"""
        template = self.templates.get("actor", "")

        user_content = json.dumps({
            "instruction": instruction,
            "context": context
        }, ensure_ascii=False, indent=2)

        messages = [
            LLMMessage(role="system", content=template),
            LLMMessage(role="user", content=user_content)
        ]

        return messages

    def _build_director_context(
        self,
        game_state: Dict,
        player_actions: List[Dict]
    ) -> str:
        """构建导演智能体的上下文"""
        context = f"""
# 当前游戏状态

## 时间信息
- 游戏已进行：{game_state.get('game_time_minutes', 0)} 分钟
- 剩余时间：{game_state.get('time_remaining', 30)} 分钟

## 玩家状态
"""

        # 添加玩家状态
        players = game_state.get('players', {})
        for player_id, player_data in players.items():
            context += f"\n### 玩家 {player_id}\n"
            context += f"- 位置: {player_data.get('current_location', '未知')}\n"
            context += f"- 已发现线索: {', '.join(player_data.get('discovered_clues', []))}\n"
            context += f"- 最后操作: {player_data.get('last_action', '无')}\n"
            context += f"- 怀疑对象: {player_data.get('suspicion_target', '无')}\n"

        # 添加玩家操作
        if player_actions:
            context += "\n## 最近玩家操作\n"
            for action in player_actions:
                context += f"- 玩家{action.get('player_id')}: {action.get('action')}\n"

        # 添加拆分线索状态
        split_clues = game_state.get('split_clues_status', {})
        if split_clues:
            context += "\n## 拆分线索状态\n"
            for clue_id, status in split_clues.items():
                completed = sum(1 for v in status.values() if v)
                total = len(status)
                context += f"- {clue_id}: 已发现 {completed}/{total} 个碎片\n"

        context += "\n\n请根据以上状态，做出决策并输出JSON格式的指令。"
        return context
