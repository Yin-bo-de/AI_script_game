import React from 'react'
import GameContainer from './components/GameContainer'

// 从URL获取玩家ID
const getPlayerIdFromUrl = () => {
  const params = new URLSearchParams(window.location.search)
  return params.get('player_id') || 'A'
}

function App() {
  const playerId = getPlayerIdFromUrl()

  return (
    <div>
      <GameContainer playerId={playerId} />
    </div>
  )
}

export default App
