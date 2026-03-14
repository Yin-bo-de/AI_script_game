"""
记忆智能体
追踪每个玩家的知识状态、行为历史、怀疑对象
"""
from typing import Dict, List, Optional
from models.game_state import GameState
from models.player import Player


class MemoryAgent:
    """记忆智能体"""

    def __init__(self, game_state: GameState):
        self.game_state = game_state

    def record_player_action(
        self,
        player_id: str,
        action: str,
        location: str,
        data: Dict = None
    ) -> None:
        """记录玩家行动"""
        player = self.game_state.get_player(player_id)
        if player:
            player.memory.record_action(action, location, data)

    def record_npc_interaction(
        self,
        player_id: str,
        npc_id: str,
        topics: List[str],
        result: Dict = None
    ) -> None:
        """记录与NPC的交互"""
        player = self.game_state.get_player(player_id)
        if player:
            player.record_interaction(npc_id, topics, result)

    def update_player_knowledge(self, player_id: str, clue_id: str) -> None:
        """更新玩家知识"""
        player = self.game_state.get_player(player_id)
        if player and not player.memory.knows_clue(clue_id):
            player.discover_clue(clue_id)

    def get_player_summary(self, player_id: str) -> Dict:
        """获取玩家摘要"""
        player = self.game_state.get_player(player_id)
        if not player:
            return {}

        return player.get_summary()

    def get_all_players_summary(self) -> List[Dict]:
        """获取所有玩家摘要"""
        return [
            player.get_summary()
            for player in self.game_state.players.values()
        ]

    def check_player_knowledge_overlap(self, clue_id: str) -> List[str]:
        """检查哪些玩家知道某条线索"""
        players_with_clue = []

        for player_id, player in self.game_state.players.items():
            if player.memory.knows_clue(clue_id):
                players_with_clue.append(player_id)

        return players_with_clue

    def get_missing_knowledge(self, player_id: str) -> List[Dict]:
        """获取玩家缺失的知识（其他玩家知道但自己不知道的）"""
        player = self.game_state.get_player(player_id)
        if not player:
            return []

        # 获取所有线索
        all_clues = set(self.game_state.clues.keys())
        for split_clue in self.game_state.split_clues.values():
            for piece in split_clue.pieces:
                all_clues.add(piece.piece_id)

        # 获取玩家已知的线索
        known_clues = player.memory.discovered_clues

        # 获取缺失的线索
        missing_clues = all_clues - known_clues

        # 找出哪些玩家有这些线索
        missing_knowledge = []

        for clue_id in missing_clues:
            players_with_clue = self.check_player_knowledge_overlap(clue_id)
            if players_with_clue:
                missing_knowledge.append({
                    "clue_id": clue_id,
                    "held_by": players_with_clue
                })

        return missing_knowledge

    def get_player_action_history(self, player_id: str) -> List[Dict]:
        """获取玩家行动历史"""
        player = self.game_state.get_player(player_id)
        if not player:
            return []

        return player.memory.action_history

    def get_player_npc_interactions(self, player_id: str) -> Dict[str, List[Dict]]:
        """获取玩家与所有NPC的交互历史"""
        player = self.game_state.get_player(player_id)
        if not player:
            return {}

        return player.memory.npc_interactions

    def update_knowledge_state(self, player_id: str, state: str) -> None:
        """更新玩家知识状态"""
        player = self.game_state.get_player(player_id)
        if player:
            player.memory.knowledge_state = state

    def get_player_progress(self, player_id: str) -> Dict:
        """获取玩家进度"""
        player = self.game_state.get_player(player_id)
        if not player:
            return {}

        total_clues = len(self.game_state.clues)
        discovered_clues = len(player.memory.discovered_clues)

        return {
            "player_id": player_id,
            "total_clues": total_clues,
            "discovered_clues": discovered_clues,
            "progress_percentage": (discovered_clues / total_clues * 100) if total_clues > 0 else 0,
            "knowledge_state": player.memory.knowledge_state,
            "suspicion_target": player.memory.suspicion_target
        }

    def should_give_hint(self, player_id: str) -> bool:
        """判断是否应该给提示"""
        player = self.game_state.get_player(player_id)
        if not player:
            return False

        # 如果玩家长时间没有新发现，给提示
        if len(player.memory.action_history) > 5:
            last_action = player.memory.get_last_action()
            if last_action:
                # 简单实现：如果最后5次操作都是同一类型
                recent_actions = player.memory.action_history[-5:]
                action_types = [action["action"] for action in recent_actions]
                if len(set(action_types)) == 1:
                    return True

        return False

    def get_player_topics(self, player_id: str) -> List[str]:
        """获取玩家提及的话题"""
        player = self.game_state.get_player(player_id)
        if not player:
            return []

        return player.memory.mentioned_topics

    def record_topic(self, player_id: str, topic: str) -> None:
        """记录玩家提及的话题"""
        player = self.game_state.get_player(player_id)
        if player:
            player.mention_topic(topic)
