"""
游戏状态管理
"""
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
from .player import Player, PlayerMemory
from .clue import Clue, SplitClue


class GameState(BaseModel):
    """游戏全局状态"""
    game_id: str
    title: str
    status: str = "waiting"  # waiting, playing, ended
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    game_time_minutes: int = 0
    max_duration_minutes: int = 30

    # 核心真相
    core_truth: str
    background: str
    ending_timeout: str
    ending_success: str

    # 玩家和NPC
    players: Dict[str, Player] = Field(default_factory=dict)
    npcs: Dict[str, dict] = Field(default_factory=dict)

    # 线索和位置
    clues: Dict[str, Clue] = Field(default_factory=dict)
    split_clues: Dict[str, SplitClue] = Field(default_factory=dict)
    locations: Dict[str, dict] = Field(default_factory=dict)

    # 进度追踪
    core_truth_revealed: bool = False
    timeout_ending_triggered: bool = False
    hint_strength: str = "weak"  # weak, medium, strong

    def add_player(self, player: Player) -> None:
        """添加玩家"""
        self.players[player.player_id] = player

    def get_player(self, player_id: str) -> Optional[Player]:
        """获取玩家"""
        return self.players.get(player_id)

    def get_all_active_players(self) -> List[Player]:
        """获取所有活跃玩家"""
        return [p for p in self.players.values() if p.is_active]

    def is_player_active(self, player_id: str) -> bool:
        """检查玩家是否活跃"""
        player = self.get_player(player_id)
        return player is not None and player.is_active

    def update_game_time(self, elapsed_minutes: int) -> None:
        """更新游戏时间"""
        self.game_time_minutes = elapsed_minutes

    def is_game_active(self) -> bool:
        """检查游戏是否进行中"""
        if self.status != "playing":
            return False

        if self.start_time is None:
            return False

        elapsed = (datetime.now() - self.start_time).total_seconds() / 60
        return elapsed < self.max_duration_minutes

    def get_time_remaining(self) -> int:
        """获取剩余时间（分钟）"""
        if self.start_time is None:
            return self.max_duration_minutes

        elapsed = (datetime.now() - self.start_time).total_seconds() / 60
        remaining = self.max_duration_minutes - int(elapsed)
        return max(0, remaining)

    def should_give_hint(self) -> bool:
        """判断是否应该给提示"""
        if self.game_time_minutes >= 25:
            self.hint_strength = "strong"
            return True
        elif self.game_time_minutes >= 15:
            self.hint_strength = "medium"
            return True
        return False

    def get_clue(self, clue_id: str) -> Optional[Clue]:
        """获取线索"""
        return self.clues.get(clue_id)

    def check_split_clue_completion(self, clue_id: str) -> Dict[str, bool]:
        """检查拆分线索的完成情况"""
        if clue_id not in self.split_clues:
            return {}

        split_clue = self.split_clues[clue_id]
        status = {}

        for piece in split_clue.pieces:
            player_id = piece.holder.replace("player_", "")
            player = self.get_player(player_id)
            if player:
                status[piece.piece_id] = piece.piece_id in player.memory.discovered_clues
            else:
                status[piece.piece_id] = False

        return status

    def trigger_ending(self, ending_type: str) -> None:
        """触发结局"""
        self.status = "ended"
        self.end_time = datetime.now()
        self.game_time_minutes = int((self.end_time - self.start_time).total_seconds() / 60)

        if ending_type == "timeout":
            self.timeout_ending_triggered = True
