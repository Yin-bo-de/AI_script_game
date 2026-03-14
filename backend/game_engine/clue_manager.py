"""
线索管理器
负责线索的分配、拆分、完成检查
"""
from typing import Dict, List, Optional, Tuple
from models.clue import Clue, SplitClue, CluePiece
from models.game_state import GameState
from models.player import PlayerMemory


class ClueManager:
    """线索管理器"""

    def __init__(self, game_state: GameState):
        self.game_state = game_state

    def allocate_clue_to_player(
        self,
        clue_id: str,
        player_id: str,
        force: bool = False
    ) -> Optional[Dict]:
        """根据玩家行为分配线索"""
        # 检查玩家是否存在
        player = self.game_state.get_player(player_id)
        if not player:
            return None

        # 检查玩家是否已有该线索
        if not force and player.memory.knows_clue(clue_id):
            return None

        # 获取线索
        clue = self.game_state.get_clue(clue_id)
        if not clue:
            return None

        # 如果是拆分线索，分配对应的碎片
        if clue.is_split_clue():
            return self._allocate_split_clue(clue, player_id)

        # 直接分配线索
        return {
            "clue_id": clue_id,
            "content": clue.content,
            "description": clue.description,
            "type": clue.type
        }

    def _allocate_split_clue(
        self,
        clue: Clue,
        player_id: str
    ) -> Optional[Dict]:
        """分配拆分线索"""
        split_clue = self.game_state.split_clues.get(clue.id)
        if not split_clue:
            return None

        # 获取该玩家应得的碎片
        pieces = split_clue.get_pieces_for_player(player_id)
        if not pieces:
            # 如果没有特定分配，随机选择一个未分配的碎片
            pieces = self._get_available_pieces(split_clue, player_id)

        if not pieces:
            return None

        # 返回第一个可用碎片
        piece = pieces[0]

        # 检查触发条件
        if piece.requires:
            player = self.game_state.get_player(player_id)
            if not self._check_requirement(piece.requires, player):
                return None

        return {
            "clue_id": piece.piece_id,
            "parent_clue_id": clue.id,
            "content": piece.content,
            "description": piece.content,
            "type": "split_piece"
        }

    def _get_available_pieces(
        self,
        split_clue: SplitClue,
        player_id: str
    ) -> List[CluePiece]:
        """获取可用的碎片"""
        available = []

        for piece in split_clue.pieces:
            # 检查该碎片是否已被分配给某玩家
            is_taken = False
            for p in self.game_state.players.values():
                if piece.piece_id in p.memory.discovered_clues:
                    is_taken = True
                    break

            if not is_taken:
                available.append(piece)

        return available

    def _check_requirement(self, requirement: str, player) -> bool:
        """检查碎片触发条件"""
        if not player:
            return False

        # 简单实现：检查玩家是否提到过某个话题
        # 实际实现需要更复杂的条件解析
        if "player_C曾和管家聊过私事" in requirement:
            return "管家私事" in player.memory.mentioned_topics

        return True

    def check_split_clue_completion(self, clue_id: str) -> Tuple[bool, List[str]]:
        """检查拆分线索是否拼全"""
        completion_status = self.game_state.check_split_clue_completion(clue_id)

        if not completion_status:
            return (False, [])

        # 获取所有碎片ID
        all_piece_ids = list(completion_status.keys())

        # 检查是否所有碎片都已被发现
        completed_pieces = [pid for pid, completed in completion_status.items() if completed]

        is_complete = len(completed_pieces) == len(all_piece_ids)

        return (is_complete, completed_pieces)

    def get_player_clues(self, player_id: str) -> List[Dict]:
        """获取玩家的所有线索"""
        player = self.game_state.get_player(player_id)
        if not player:
            return []

        clues = []

        for clue_id in player.memory.discovered_clues:
            clue = self.game_state.get_clue(clue_id)
            if clue:
                clues.append({
                    "id": clue.id,
                    "content": clue.content,
                    "description": clue.description,
                    "type": clue.type,
                    "location": clue.location
                })

        return clues

    def get_missing_clues_for_split(self, clue_id: str) -> Dict[str, List[str]]:
        """获取拆分线索中缺失的碎片信息"""
        completion_status = self.game_state.check_split_clue_completion(clue_id)

        missing = {}

        for piece_id, completed in completion_status.items():
            if not completed:
                split_clue = self.game_state.split_clues.get(clue_id)
                if split_clue:
                    piece = next((p for p in split_clue.pieces if p.piece_id == piece_id), None)
                    if piece:
                        missing[piece_id] = {
                            "content": piece.content,
                            "holder": piece.holder,
                            "requires": piece.requires
                        }

        return missing

    def suggest_clue_for_action(
        self,
        player_id: str,
        action: str,
        location: str
    ) -> Optional[str]:
        """根据玩家行为建议应发现的线索"""
        player = self.game_state.get_player(player_id)
        if not player:
            return None

        # 根据动作和位置匹配线索
        available_clues = []

        for clue in self.game_state.clues.values():
            # 检查位置是否匹配
            if clue.location != location:
                continue

            # 检查发现方法是否匹配
            if clue.discovery_method not in action.lower():
                continue

            # 检查玩家是否已有该线索
            if player.memory.knows_clue(clue.id):
                continue

            available_clues.append(clue)

        # 如果有匹配的线索，返回第一个
        if available_clues:
            return available_clues[0].id

        return None

    def get_all_clues_by_type(self, clue_type: str) -> List[Clue]:
        """按类型获取所有线索"""
        return [
            clue for clue in self.game_state.clues.values()
            if clue.type == clue_type
        ]

    def get_direct_evidence(self) -> List[Clue]:
        """获取所有直接证据"""
        return self.get_all_clues_by_type("direct")

    def get_indirect_evidence(self) -> List[Clue]:
        """获取所有间接证据"""
        return self.get_all_clues_by_type("indirect")
