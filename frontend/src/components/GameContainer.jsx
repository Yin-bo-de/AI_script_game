import React, { useState, useEffect } from 'react'
import { useGameStore } from '../store/game_store'
import SceneDisplay from './SceneDisplay'
import ActionButtons from './ActionButtons'
import ClueInventory from './ClueInventory'
import TimeDisplay from './TimeDisplay'

function GameContainer({ playerId }) {
  const { gameState, isPlaying, startGame, fetchTime, error, fetchGameStatus } = useGameStore()
  const [gameStarted, setGameStarted] = useState(false)

  // 初始化时检查游戏状态
  useEffect(() => {
    fetchGameStatus()
  }, [fetchGameStatus])

  // 轮询更新时间
  useEffect(() => {
    if (!isPlaying) return

    const interval = setInterval(() => {
      fetchTime()
    }, 5000) // 每5秒更新一次

    return () => clearInterval(interval)
  }, [isPlaying, fetchTime])

  const handleStartGame = async () => {
    try {
      await startGame()
      setGameStarted(true)
    } catch (error) {
      console.error('Failed to start game:', error)
    }
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="bg-red-900/20 border border-red-700 text-red-300 px-6 py-4 rounded-lg">
          <h2 className="font-bold mb-2">错误</h2>
          <p>{error}</p>
        </div>
      </div>
    )
  }

  if (!gameStarted) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="bg-gray-900 border border-gray-700 p-8 rounded-lg shadow-2xl max-w-md">
          <h1 className="text-2xl font-bold text-gray-100 mb-4">
            🕵️ 红鲱鱼与金丝雀
          </h1>
          <div className="text-gray-400 mb-6 space-y-2">
            <p>一个AI驱动的悬疑推理游戏</p>
            <p className="text-sm">时间：1925年，英格兰黑橡树庄园</p>
            <p className="text-sm">时长：30分钟</p>
          </div>
          {gameState.status === 'waiting' && (
            <button
              onClick={handleStartGame}
              className="w-full px-6 py-3 bg-purple-600 hover:bg-purple-700 text-white rounded-lg transition-colors font-medium"
            >
              开始游戏
            </button>
          )}
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-950 text-gray-100">
      {/* 顶部导航 */}
      <header className="bg-gray-900 border-b border-gray-800 px-6 py-4">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <h1 className="text-xl font-bold">🕵️ 红鲱鱼与金丝雀</h1>
          <TimeDisplay />
        </div>
      </header>

      {/* 主要内容 */}
      <main className="max-w-6xl mx-auto p-6 space-y-6">
        {/* 场景显示 */}
        <SceneDisplay />

        {/* 底部操作栏 */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* 操作按钮 */}
          <div className="lg:col-span-2">
            <ActionButtons playerId={playerId} />
          </div>

          {/* 线索清单 */}
          <div>
            <ClueInventory playerId={playerId} />
          </div>
        </div>
      </main>

      {/* 状态栏 */}
      <footer className="fixed bottom-0 left-0 right-0 bg-gray-900 border-t border-gray-800 px-6 py-2">
        <div className="max-w-6xl mx-auto flex items-center justify-between text-sm">
          <div className="flex items-center gap-4">
            <span className="text-gray-500">玩家ID: {playerId}</span>
            <span className={`px-2 py-1 rounded ${
              isPlaying ? 'bg-green-900/50 text-green-300' : 'bg-gray-800 text-gray-500'
            }`}>
              {isPlaying ? '进行中' : '已结束'}
            </span>
          </div>
          <div className="text-gray-600">
            AI Mystery Game v1.0.0
          </div>
        </div>
      </footer>
    </div>
  )
}

export default GameContainer
