"""
内存存储
Phase 1使用的简单存储实现
"""
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import json
import os


class MemoryStore:
    """内存存储"""

    def __init__(self):
        self.data: Dict[str, Any] = {}
        self._dirty: bool = False

    def get(self, key: str, default: Any = None) -> Any:
        """获取值"""
        return self.data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """设置值"""
        self.data[key] = value
        self._dirty = True

    def delete(self, key: str) -> None:
        """删除值"""
        if key in self.data:
            del self.data[key]
            self._dirty = True

    def exists(self, key: str) -> bool:
        """检查键是否存在"""
        return key in self.data

    def get_all(self) -> Dict[str, Any]:
        """获取所有数据"""
        return self.data.copy()

    def clear(self) -> None:
        """清空所有数据"""
        self.data.clear()
        self._dirty = True

    def save_to_file(self, filepath: str) -> None:
        """保存到文件"""
        if not self._dirty:
            return

        try:
            # 创建目录（如果不存在）
            os.makedirs(os.path.dirname(filepath), exist_ok=True)

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)

            self._dirty = False
        except Exception as e:
            print(f"Error saving to file: {e}")

    def load_from_file(self, filepath: str) -> bool:
        """从文件加载"""
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
                self._dirty = False
                return True
        except Exception as e:
            print(f"Error loading from file: {e}")

        return False

    def backup(self) -> Dict[str, Any]:
        """创建备份"""
        return {
            "timestamp": datetime.now().isoformat(),
            "data": self.data.copy()
        }

    def restore(self, backup: Dict[str, Any]) -> None:
        """恢复备份"""
        if "data" in backup:
            self.data = backup["data"]
            self._dirty = True


class GameSessionStore(MemoryStore):
    """游戏会话存储"""

    def __init__(self):
        super().__init__()
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def create_session(self, game_id: str, game_data: Dict[str, Any]) -> None:
        """创建游戏会话"""
        self.sessions[game_id] = {
            "game_data": game_data,
            "created_at": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat()
        }
        self._dirty = True

    def get_session(self, game_id: str) -> Optional[Dict[str, Any]]:
        """获取游戏会话"""
        return self.sessions.get(game_id)

    def update_session(self, game_id: str, updates: Dict[str, Any]) -> None:
        """更新游戏会话"""
        if game_id in self.sessions:
            self.sessions[game_id].update(updates)
            self.sessions[game_id]["last_updated"] = datetime.now().isoformat()
            self._dirty = True

    def delete_session(self, game_id: str) -> None:
        """删除游戏会话"""
        if game_id in self.sessions:
            del self.sessions[game_id]
            self._dirty = True

    def list_sessions(self) -> List[str]:
        """列出所有会话ID"""
        return list(self.sessions.keys())

    def get_active_sessions(self) -> List[Dict[str, Any]]:
        """获取活跃会话"""
        return [
            session for session in self.sessions.values()
            if session.get("game_data", {}).get("status") == "playing"
        ]

    def cleanup_old_sessions(self, hours: int = 24) -> int:
        """清理旧会话"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        deleted_count = 0

        for game_id in list(self.sessions.keys()):
            session = self.sessions[game_id]
            try:
                last_updated = datetime.fromisoformat(session["last_updated"])
                if last_updated < cutoff_time:
                    del self.sessions[game_id]
                    deleted_count += 1
            except (ValueError, KeyError):
                continue

        if deleted_count > 0:
            self._dirty = True

        return deleted_count


# 全局存储实例
_global_store = GameSessionStore()


def get_global_store() -> GameSessionStore:
    """获取全局存储实例"""
    return _global_store
