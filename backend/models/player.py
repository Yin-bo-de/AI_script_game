"""
玩家模型
"""
from typing import Dict, List, Optional, Set
from pydantic import BaseModel, Field
from datetime import datetime


class PlayerMemory(BaseModel):
    """玩家记忆"""
    discovered_clues: Set[str] = Field(default_factory=set)
    discovered_locations: Set[str] = Field(default_factory=set)
    mentioned_topics: List[str] = Field(default_factory=list)
    npc_interactions: Dict[str, List[Dict]] = Field(default_factory=dict)
    suspicion_target: Optional[str] = None
    action_history: List[Dict] = Field(default_factory=list)
    current_location: str = ""
    knowledge_state: str = "initial"  # initial, exploring, suspecting, solving, giving_up

    def knows_clue(self, clue_id: str) -> bool:
        """检查是否知道某条线索"""
        return clue_id in self.discovered_clues

    def add_clue(self, clue_id: str) -> None:
        """添加线索"""
        self.discovered_clues.add(clue_id)

    def add_topic(self, topic: str) -> None:
        """添加提及的话题"""
        if topic not in self.mentioned_topics:
            self.mentioned_topics.append(topic)

    def record_action(self, action: str, location: str, data: Dict = None) -> None:
        """记录行动"""
        self.action_history.append({
            "action": action,
            "location": location,
            "timestamp": datetime.now().isoformat(),
            "data": data or {}
        })

    def get_last_action(self) -> Optional[Dict]:
        """获取最后一次行动"""
        if self.action_history:
            return self.action_history[-1]
        return None

    def get_actions_by_location(self, location: str) -> List[Dict]:
        """获取在某个位置的所有行动"""
        return [action for action in self.action_history if action["location"] == location]

    def get_interaction_count(self, npc_id: str) -> int:
        """获取与NPC的互动次数"""
        if npc_id in self.npc_interactions:
            return len(self.npc_interactions[npc_id])
        return 0


class Player(BaseModel):
    """玩家模型"""
    player_id: str
    name: str
    role: str
    background: str
    secret: str
    is_active: bool = True
    joined_at: Optional[datetime] = None
    memory: PlayerMemory = Field(default_factory=PlayerMemory)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

    @classmethod
    def from_config(cls, player_id: str, config: Dict) -> 'Player':
        """从配置创建玩家"""
        return cls(
            player_id=player_id,
            name=config.get("name", ""),
            role=config.get("role", ""),
            background=config.get("background", ""),
            secret=config.get("secret", ""),
            is_active=True,
            joined_at=datetime.now(),
            memory=PlayerMemory(
                current_location=config.get("initial_location", "")
            )
        )

    def move_to(self, location: str) -> None:
        """移动到新位置"""
        self.memory.current_location = location

    def discover_clue(self, clue_id: str) -> None:
        """发现线索"""
        self.memory.add_clue(clue_id)

    def mention_topic(self, topic: str) -> None:
        """提及话题"""
        self.memory.add_topic(topic)

    def record_interaction(self, npc_id: str, topics: List[str], result: Dict = None) -> None:
        """记录与NPC的互动"""
        if npc_id not in self.memory.npc_interactions:
            self.memory.npc_interactions[npc_id] = []

        self.memory.npc_interactions[npc_id].append({
            "timestamp": datetime.now().isoformat(),
            "topics": topics,
            "result": result or {}
        })

        for topic in topics:
            self.mention_topic(topic)

    def set_suspicion(self, target: str) -> None:
        """设置怀疑对象"""
        self.memory.suspicion_target = target

    def get_summary(self) -> Dict:
        """获取玩家摘要"""
        return {
            "player_id": self.player_id,
            "name": self.name,
            "role": self.role,
            "is_active": self.is_active,
            "current_location": self.memory.current_location,
            "discovered_clues_count": len(self.memory.discovered_clues),
            "discovered_clues": list(self.memory.discovered_clues),
            "suspicion_target": self.memory.suspicion_target,
            "knowledge_state": self.memory.knowledge_state,
            "last_action": self.memory.get_last_action(),
            "interaction_count": sum(len(interactions) for interactions in self.memory.npc_interactions.values())
        }
