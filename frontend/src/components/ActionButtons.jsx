import React, { useState } from 'react'
import { useGameStore } from '../store/game_store'

function ActionButtons({ playerId }) {
  const { currentScene, processAction, isPlaying } = useGameStore()
  const [isProcessing, setIsProcessing] = useState(false)
  const [showMoveMenu, setShowMoveMenu] = useState(false)

  const handleAction = async (actionType, data = {}) => {
    if (!isPlaying || isProcessing) return

    setIsProcessing(true)
    try {
      await processAction(playerId, {
        action: actionType,
        location: currentScene.location,
        ...data
      })
    } catch (error) {
      console.error('Action failed:', error)
    } finally {
      setIsProcessing(false)
      setShowMoveMenu(false)
    }
  }

  const locations = [
    { id: '书房', name: '书房', icon: '📚' },
    { id: '客厅', name: '客厅', icon: '🏠' },
    { id: '厨房', name: '厨房', icon: '🍳' },
    { id: '走廊', name: '走廊', icon: '🚶' },
    { id: '管家房间', name: '管家房间', icon: '🛏️' }
  ]

  const actions = [
    { id: 'look_around', label: '观察周围', icon: '👁️' },
    { id: 'search', label: '搜查', icon: '🔍' },
    { id: 'move_to', label: '移动位置', icon: '🚶', onClick: () => setShowMoveMenu(!showMoveMenu) },
    { id: 'examine_body', label: '检查尸体', icon: '👤', condition: currentScene.location === '书房' },
    { id: 'search_desk', label: '搜查书桌', icon: '📚', condition: currentScene.location === '书房' },
    { id: 'talk_to_butler', label: '和管家交谈', icon: '🤵', condition: currentScene.location === '客厅' },
    { id: 'talk_to_servant', label: '和老仆人交谈', icon: '👨‍🦳', condition: currentScene.location === '厨房' },
    { id: 'read_diary', label: '读日记', icon: '📖', condition: currentScene.location === '书房' },
  ]

  const availableActions = actions.filter(
    action => action.condition === undefined || action.condition === true
  )

  if (!isPlaying) {
    return null
  }

  return (
    <div className="bg-gray-900 rounded-lg p-4 shadow-lg border border-gray-700">
      <h3 className="text-gray-300 text-sm mb-3">行动选项</h3>
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
        {availableActions.map((action) => (
          <button
            key={action.id}
            onClick={action.onClick || (() => handleAction(action.id))}
            disabled={isProcessing}
            className="flex items-center justify-center gap-2 px-4 py-3 bg-gray-800 hover:bg-gray-700 disabled:bg-gray-800/50 disabled:cursor-not-allowed text-gray-200 rounded-lg transition-colors"
          >
            <span className="text-lg">{action.icon}</span>
            <span className="text-sm">{action.label}</span>
          </button>
        ))}
      </div>

      {/* 移动位置菜单 */}
      {showMoveMenu && (
        <div className="mt-4 p-4 bg-gray-800 rounded-lg border border-gray-700">
          <h4 className="text-gray-300 text-sm mb-2">选择位置</h4>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {locations.map((location) => (
              <button
                key={location.id}
                onClick={() => handleAction('move_to', { target_location: location.id })}
                disabled={isProcessing || location.id === currentScene.location}
                className="flex items-center justify-center gap-2 px-3 py-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-700/50 disabled:cursor-not-allowed text-gray-200 rounded-lg transition-colors text-sm"
              >
                <span>{location.icon}</span>
                <span>{location.name}</span>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default ActionButtons