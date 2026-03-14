"""
线索模型
"""
from typing import List, Optional, Dict
from pydantic import BaseModel, Field


class Clue(BaseModel):
    """线索模型"""
    id: str
    type: str  # direct, indirect
    content: str
    description: str
    location: str
    discovery_method: str  # search, examine, npc_conversation, etc.
    split_into: Optional[List[str]] = None  # 如果是拆分线索的父线索

    def is_split_clue(self) -> bool:
        """检查是否是拆分线索"""
        return self.split_into is not None and len(self.split_into) > 0


class CluePiece(BaseModel):
    """线索碎片"""
    piece_id: str
    content: str
    holder: str  # 应该分配给的玩家
    requires: Optional[str] = None  # 触发条件


class SplitClue(BaseModel):
    """拆分线索"""
    id: str
    pieces: List[CluePiece]

    def get_pieces_for_player(self, player_id: str) -> List[CluePiece]:
        """获取分配给特定玩家的碎片"""
        return [
            piece for piece in self.pieces
            if piece.holder == f"player_{player_id}"
        ]

    def get_all_pieces(self) -> List[CluePiece]:
        """获取所有碎片"""
        return self.pieces

    def get_piece_by_id(self, piece_id: str) -> Optional[CluePiece]:
        """根据ID获取碎片"""
        for piece in self.pieces:
            if piece.piece_id == piece_id:
                return piece
        return None

    def get_holders(self) -> List[str]:
        """获取所有持有者"""
        return list(set(piece.holder for piece in self.pieces))

    def get_completion_status(self, discovered_pieces: List[str]) -> Dict[str, bool]:
        """获取完成状态"""
        return {
            piece.piece_id: piece.piece_id in discovered_pieces
            for piece in self.pieces
        }
