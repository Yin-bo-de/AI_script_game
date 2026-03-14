import axios from 'axios'

const api = axios.create({
  baseURL: '',
  timeout: 30000
})

// 游戏相关API
export const gameApi = {
  getStatus: () => api.get('/game/status'),
  startGame: () => api.post('/game/start'),
  processAction: (playerId, actionData) =>
    api.post('/game/action', { player_id: playerId, ...actionData }),
  getClues: (playerId) => api.get(`/game/clues/${playerId}`),
  getTime: () => api.get('/game/time'),
  getLocations: () => api.get('/game/locations'),
  getNPCs: () => api.get('/game/npcs')
}

// 玩家相关API
export const playerApi = {
  joinGame: (playerId, name) =>
    api.post('/player/join', { player_id: playerId, name }),
  getPlayer: (playerId) => api.get(`/player/${playerId}`),
  getPlayerClues: (playerId) => api.get(`/player/${playerId}/clues`),
  getPlayerSummary: (playerId) => api.get(`/player/${playerId}/summary`),
  listPlayers: () => api.get('/player/list')
}

// 统一导出
export default {
  getGameStatus: gameApi.getStatus,
  startGame: gameApi.startGame,
  processAction: gameApi.processAction,
  getClues: gameApi.getClues,
  getTime: gameApi.getTime,
  getLocations: gameApi.getLocations,
  getNPCs: gameApi.getNPCs,

  joinGame: playerApi.joinGame,
  getPlayer: playerApi.getPlayer,
  getPlayerClues: playerApi.getPlayerClues,
  getPlayerSummary: playerApi.getPlayerSummary,
  listPlayers: playerApi.listPlayers
}
