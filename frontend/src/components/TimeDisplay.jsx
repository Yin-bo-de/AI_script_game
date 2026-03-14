import React from 'react'
import { useGameStore } from '../store/game_store'

function TimeDisplay() {
  const { gameState } = useGameStore()

  const remaining = gameState.time_remaining || 30
  const percentage = (remaining / 30) * 100

  return (
    <div className="flex items-center gap-3">
      <div className="text-sm text-gray-400">剩余时间</div>
      <div className="text-2xl font-bold text-gray-100">
        {remaining} 分钟
      </div>
      <div className="w-32 h-2 bg-gray-700 rounded-full overflow-hidden">
        <div
          className={`h-full transition-all duration-1000 ${
            percentage < 10
              ? 'bg-red-500'
              : percentage < 30
              ? 'bg-yellow-500'
              : 'bg-green-500'
          }`}
          style={{ width: `${percentage}%` }}
        ></div>
      </div>
    </div>
  )
}

export default TimeDisplay
