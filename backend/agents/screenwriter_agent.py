"""
编剧智能体
生成场景描述、环境信息、线索发现文案
"""
import json
from typing import Dict, List, Optional
from llm_service.llm_client import LLMClient
from llm_service.prompt_builder import PromptBuilder


class ScreenwriterAgent:
    """编剧智能体"""

    def __init__(
        self,
        llm_client: LLMClient,
        prompt_builder: PromptBuilder
    ):
        self.llm_client = llm_client
        self.prompt_builder = prompt_builder
        self.scene_templates = self._load_scene_templates()

    def _load_scene_templates(self) -> Dict[str, List[str]]:
        """加载场景模板（简化版）"""
        return {
            "书房": [
                "书房里光线昏暗，只有窗外的月光勉强照亮了书桌。",
                "老亨利的书房还是那副老样子，只是现在多了一份死寂。",
            ],
            "客厅": [
                "客厅的壁炉还在燃烧，温暖的光芒映照在老旧的家具上。",
            ],
            "厨房": [
                "厨房里弥漫着烤面包和咖啡的香气。",
            ],
            "走廊": [
                "走廊里光线昏暗，两侧挂满了祖先的画像。",
            ],
            "管家房间": [
                "管家的房间整洁得令人不安。",
            ]
        }

    async def generate_scene(
        self,
        instruction: Dict,
        context: Dict
    ) -> Dict:
        """生成场景描述"""
        # 构建Prompt
        messages = self.prompt_builder.build_screenwriter_prompt(
            instruction,
            context
        )

        # 调用LLM
        response = await self.llm_client.chat(
            messages=messages,
            temperature=0.8,
            max_tokens=300
        )

        # 解析响应
        try:
            return self._parse_scene_response(response)
        except json.JSONDecodeError:
            # 如果解析失败，返回简单的文本响应
            return {
                "scene_text": response,
                "next_allowed_actions": ["look_around", "move_to"]
            }

    async def generate_clue_description(
        self,
        clue_id: str,
        clue_content: str,
        player_name: str,
        location: str
    ) -> Dict:
        """生成线索描述"""
        instruction = {
            "action": "generate_clue",
            "clue_to_reveal": clue_id,
            "location": location
        }

        context = {
            "player_name": player_name,
            "clue_content": clue_content
        }

        # 构建Prompt
        messages = self.prompt_builder.build_screenwriter_prompt(
            instruction,
            context
        )

        # 调用LLM
        response = await self.llm_client.chat(
            messages=messages,
            temperature=0.8,
            max_tokens=300
        )

        # 解析响应
        try:
            return self._parse_scene_response(response)
        except json.JSONDecodeError:
            # 如果解析失败，返回简单的文本响应
            return {
                "scene_text": response,
                "clue_added": {
                    "clue_id": clue_id,
                    "content": clue_content
                },
                "next_allowed_actions": ["examine_clue", "continue"]
            }

    async def generate_ending_scene(
        self,
        ending_type: str,
        game_summary: Dict
    ) -> Dict:
        """生成结局场景"""
        instruction = {
            "action": "generate_ending",
            "ending_type": ending_type
        }

        context = {
            "players": game_summary.get("players", []),
            "game_time_minutes": game_summary.get("game_time_minutes", 0)
        }

        # 构建Prompt
        messages = self.prompt_builder.build_screenwriter_prompt(
            instruction,
            context
        )

        # 调用LLM
        response = await self.llm_client.chat(
            messages=messages,
            temperature=0.8,
            max_tokens=500
        )

        # 解析响应
        try:
            return self._parse_ending_response(response)
        except json.JSONDecodeError:
            # 如果解析失败，返回简单的文本响应
            return {
                "ending_scene": response,
                "truth_revealed": "真相已被揭示",
                "what_happened": "游戏结束"
            }

    def _parse_scene_response(self, response: str) -> Dict:
        """解析场景响应"""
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
            # 尝试解析JSON
            parsed = json.loads(response)
            
            # 检查scene_text是否也是JSON格式
            if 'scene_text' in parsed and isinstance(parsed['scene_text'], str):
                # 处理scene_text
                scene_text = parsed['scene_text'].strip()
                
                # 尝试从scene_text中提取纯文本
                if scene_text.startswith('{'):
                    # 尝试解析JSON
                    try:
                        # 处理可能不完整的JSON
                        # 尝试找到scene_text键的值
                        if '"scene_text":' in scene_text:
                            # 提取scene_text的值
                            start_idx = scene_text.find('"scene_text":') + len('"scene_text":')
                            # 跳过空格
                            while start_idx < len(scene_text) and scene_text[start_idx] in ' \t\n\r':
                                start_idx += 1
                            # 找到值的开始
                            if start_idx < len(scene_text) and scene_text[start_idx] == '"':
                                start_idx += 1
                                # 找到值的结束
                                end_idx = start_idx
                                while end_idx < len(scene_text):
                                    if scene_text[end_idx] == '"' and scene_text[end_idx-1] != '\\':
                                        break
                                    end_idx += 1
                                # 提取文本内容
                                if end_idx < len(scene_text):
                                    parsed['scene_text'] = scene_text[start_idx:end_idx]
                    except Exception:
                        # 如果解析失败，尝试直接提取文本
                        # 移除JSON格式的首尾大括号
                        if scene_text.startswith('{') and scene_text.endswith('}'):
                            # 尝试提取scene_text字段的值
                            import re
                            match = re.search(r'"scene_text":\s*"([^"]*)"', scene_text)
                            if match:
                                parsed['scene_text'] = match.group(1)
                            else:
                                # 如果没有找到，使用整个文本
                                parsed['scene_text'] = scene_text
            
            # 去重next_allowed_actions
            if 'next_allowed_actions' in parsed:
                parsed['next_allowed_actions'] = list(set(parsed['next_allowed_actions']))
            
            return parsed
        except json.JSONDecodeError:
            return {
                "scene_text": response,
                "next_allowed_actions": ["look_around", "move_to"]
            }

    def _parse_ending_response(self, response: str) -> Dict:
        """解析结局响应"""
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
            return {
                "ending_scene": response,
                "truth_revealed": "真相已被揭示",
                "what_happened": "游戏结束"
            }

    def get_scene_template(self, location: str) -> Optional[str]:
        """获取场景模板"""
        templates = self.scene_templates.get(location, [])
        if templates:
            import random
            return random.choice(templates)
        return None

    def format_location_description(
        self,
        location: str,
        details: Dict = None
    ) -> str:
        """格式化位置描述"""
        template = self.get_scene_template(location)

        if not template:
            return f"你在{location}。"

        if details:
            # 简单的细节替换
            for key, value in details.items():
                template = template.replace(f"{{{key}}}", str(value))

        return template