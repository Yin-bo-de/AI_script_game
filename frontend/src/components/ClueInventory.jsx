import React, { useState, useEffect } from 'react'
import { useGameStore } from '../store/game_store'

function ClueInventory({ playerId }) {
  const [clues, setClues] = useState([])
  const [isOpen, setIsOpen] = useState(false)

  const fetchClues = async () => {
    try {
      const response = await fetch(`/api/game/clues/${playerId}`)
      const data = await response.json()
      setClues(data.clues || [])
    } catch (error) {
      console.error('Failed to fetch clues:', error)
    }
  }

  useEffect(() => {
    if (isOpen) {
      fetchClues()
    }
  }, [isOpen, playerId])

  const clueTypes = {
    direct: { label: '直接证据', color: 'red' },
    indirect: { label: '间接证据', color: 'blue' },
    split_piece: { label: '线索碎片', color: 'purple' }
  }

  return (
    <div className="bg-gray-900 rounded-lg shadow-lg border border-gray-700 overflow-hidden">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full px-4 py-3 flex items-center justify-between text-left hover:bg-gray-800 transition-colors"
      >
        <span className="text-gray-200">📋 线索清单</span>
        <span className="text-gray-500">
          {isOpen ? '▲' : '▼'} {clues.length} 条
        </span>
      </button>

      {isOpen && (
        <div className="px-4 py-3 border-t border-gray-800">
          {clues.length === 0 ? (
            <div className="text-gray-500 text-center py-4">
              还没有发现线索
            </div>
          ) : (
            <div className="space-y-3">
              {clues.map((clue, index) => {
                const typeInfo = clueTypes[clue.type] || { label: '其他', color: 'gray' }
                return (
                  <div
                    key={index}
                    className="p-3 bg-gray-800 rounded border border-gray-700"
                  >
                    <div className="flex items-start justify-between mb-2">
                      <span className={`text-xs px-2 py-1 rounded ${
                        typeInfo.color === 'red' ? 'bg-red-900/50 text-red-300' :
                        typeInfo.color === 'blue' ? 'bg-blue-900/50 text-blue-300' :
                        typeInfo.color === 'purple' ? 'bg-purple-900/50 text-purple-300' :
                        'bg-gray-700 text-gray-400'
                      }`}>
                        {typeInfo.label}
                      </span>
                      <span className="text-xs text-gray-600">{clue.id}</span>
                    </div>
                    <p className="text-gray-300 text-sm">{clue.content}</p>
                  </div>
                )
              })}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default ClueInventory
