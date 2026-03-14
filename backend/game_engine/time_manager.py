"""
时间管理器
管理游戏时间、计时器、时间耗尽触发
"""
import asyncio
from typing import Optional
from datetime import datetime, timedelta
from models.game_state import GameState


class TimeManager:
    """时间管理器"""

    def __init__(self, game_state: GameState):
        self.game_state = game_state
        self.timer_task: Optional[asyncio.Task] = None
        self.is_running: bool = False
        self.on_time_up_callback = None

    def start(self) -> None:
        """启动计时器"""
        self.game_state.start_time = datetime.now()
        self.is_running = True

    def stop(self) -> None:
        """停止计时器"""
        self.is_running = False
        if self.timer_task and not self.timer_task.done():
            self.timer_task.cancel()
            self.timer_task = None

    def start_timer_task(self) -> None:
        """启动计时器任务"""
        if self.timer_task and not self.timer_task.done():
            return

        self.timer_task = asyncio.create_task(self._timer_loop())

    async def _timer_loop(self) -> None:
        """计时器循环"""
        interval = 5  # 每5秒检查一次

        while self.is_running and self.game_state.is_game_active():
            await asyncio.sleep(interval)

            # 更新游戏时间
            if self.game_state.start_time:
                elapsed = (datetime.now() - self.game_state.start_time).total_seconds() / 60
                self.game_state.update_game_time(int(elapsed))

                # 检查是否需要给提示
                if self.game_state.should_give_hint():
                    self._on_hint_time()

        # 游戏时间耗尽
        if self.is_running and not self.game_state.is_game_active():
            self._on_time_up()

    def _on_hint_time(self) -> None:
        """提示时间触发"""
        # 这里可以触发导演智能体给提示
        pass

    def _on_time_up(self) -> None:
        """时间耗尽触发"""
        if self.on_time_up_callback:
            asyncio.create_task(self.on_time_up_callback())

    def get_elapsed_time(self) -> int:
        """获取已用时间（分钟）"""
        if not self.game_state.start_time:
            return 0

        elapsed = (datetime.now() - self.game_state.start_time).total_seconds() / 60
        return int(elapsed)

    def get_remaining_time(self) -> int:
        """获取剩余时间（分钟）"""
        return self.game_state.get_time_remaining()

    def is_time_up(self) -> bool:
        """检查时间是否耗尽"""
        return self.get_remaining_time() <= 0

    def set_time_up_callback(self, callback) -> None:
        """设置时间耗尽回调"""
        self.on_time_up_callback = callback
