import { create } from 'zustand'

export const useGameStore = create((set, get) => ({
  gameState: {
    status: 'not_initialized',
    game_id: null,
    title: '',
    time_remaining: 30,
    players_count: 0,
    active_players: 0
  },
  currentScene: {
    text: '',
    location: '',
    availableActions: []
  },
  isPlaying: false,
  error: null,

  // Actions
  setGameState: (newState) => set({ gameState: newState }),

  setCurrentScene: (scene) => set({ currentScene: scene }),

  setPlaying: (playing) => set({ isPlaying: playing }),

  setError: (error) => set({ error }),

  // API calls
  fetchGameStatus: async () => {
    try {
      const response = await fetch('/api/game/status')
      const data = await response.json()
      set({ gameState: data, error: null })
      return data
    } catch (err) {
      set({ error: err.message })
      throw err
    }
  },

  startGame: async () => {
    try {
      const response = await fetch('/api/game/start', { method: 'POST' })
      const data = await response.json()
      set({ gameState: { ...get().gameState, status: data.status }, isPlaying: true, error: null })
      return data
    } catch (err) {
      set({ error: err.message })
      throw err
    }
  },

  processAction: async (playerId, actionData) => {
    try {
      // 处理移动操作
      if (actionData.action === 'move_to' && actionData.location) {
        return await get().moveTo(playerId, actionData.location)
      }

      const response = await fetch('/api/game/action', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ player_id: playerId, ...actionData })
      })
      const data = await response.json()

      // Update scene if provided
      if (data.scene_text || data.npc_response) {
        set({
          currentScene: {
            text: data.scene_text || data.npc_response || '',
            scene_text: data.scene_text,
            npc_response: data.npc_response,
            location: actionData.location || get().currentScene.location,
            availableActions: data.next_allowed_actions || []
          }
        })
      }

      // Check for ending
      if (data.ending_triggered) {
        set({ isPlaying: false })
      }

      return data
    } catch (err) {
      set({ error: err.message })
      throw err
    }
  },

  moveTo: async (playerId, newLocation) => {
    try {
      const response = await fetch(`/api/player/${playerId}/move`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ location: newLocation })
      })
      const data = await response.json()

      // 更新当前场景位置
      set({
        currentScene: {
          ...get().currentScene,
          location: newLocation
        }
      })

      // 触发一次观察周围，获取新位置的场景描述
      await get().processAction(playerId, {
        action: 'look_around',
        location: newLocation
      })

      return data
    } catch (err) {
      set({ error: err.message })
      throw err
    }
  },

  fetchTime: async () => {
    try {
      const response = await fetch('/api/game/time')
      const data = await response.json()
      set({
        gameState: {
          ...get().gameState,
          time_remaining: data.remaining
        }
      })
      return data
    } catch (err) {
      set({ error: err.message })
      throw err
    }
  },

  fetchLocations: async () => {
    try {
      const response = await fetch('/api/game/locations')
      const data = await response.json()
      return data.locations || []
    } catch (err) {
      set({ error: err.message })
      throw err
    }
  },

  fetchNPCs: async () => {
    try {
      const response = await fetch('/api/game/npcs')
      const data = await response.json()
      return data.npcs || []
    } catch (err) {
      set({ error: err.message })
      throw err
    }
  }
}))

export default useGameStore