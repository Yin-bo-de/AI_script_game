import React from 'react'
import { useGameStore } from '../store/game_store'

function SceneDisplay() {
  const { currentScene, gameState } = useGameStore()

  return (
    <div className="bg-gray-900 rounded-lg p-6 shadow-lg border border-gray-700">
      {currentScene.location && (
        <div className="mb-3">
          <span className="inline-block px-3 py-1 bg-gray-800 text-gray-300 rounded-full text-sm">
            {currentScene.location}
          </span>
        </div>
      )}

      <div className="space-y-4">
        {/* 剧本介绍：编剧输出 */}
        {currentScene.scene_text && (
          <div className="text-gray-100 text-lg leading-relaxed">
            <div className="text-gray-400 text-sm mb-2">剧本介绍：</div>
            <div>{currentScene.scene_text}</div>
          </div>
        )}

        {/* NPC说话：演员输出 */}
        {currentScene.npc_response && (
          <div className="text-gray-100 text-lg leading-relaxed">
            <div className="text-gray-400 text-sm mb-2">NPC说话：</div>
            <div className="pl-4 border-l-2 border-purple-500">{currentScene.npc_response}</div>
          </div>
        )}

        {/* 兼容旧格式 */}
        {!currentScene.scene_text && !currentScene.npc_response && currentScene.text && (
          <div className="text-gray-100 text-lg leading-relaxed">
            {currentScene.text}
          </div>
        )}

        {/* 初始状态 */}
        {!currentScene.scene_text && !currentScene.npc_response && !currentScene.text && (
          <div className="text-gray-500 text-lg leading-relaxed">
            游戏尚未开始...
          </div>
        )}
      </div>

      {currentScene.availableActions && currentScene.availableActions.length > 0 && (
        <div className="mt-4 pt-4 border-t border-gray-700">
          <div className="text-sm text-gray-500 mb-2">可用操作：</div>
          <div className="flex flex-wrap gap-2">
            {currentScene.availableActions.map((action, index) => (
              <span
                key={index}
                className="px-2 py-1 bg-gray-800 text-gray-400 rounded text-sm"
              >
                {action}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default SceneDisplay