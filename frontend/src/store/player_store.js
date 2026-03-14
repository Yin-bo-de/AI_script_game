import { create } from 'zustand'

export const usePlayerStore = create((set) => ({
  currentPlayer: {
    player_id: null,
    name: '',
    role: '',
    background: '',
    initial_location: 'study'
  },

  setCurrentPlayer: (player) => set({ currentPlayer: player }),

  playerClues: [],
  setPlayerClues: (clues) => set({ playerClues: clues }),

  addPlayerClue: (clue) => set((state) => ({
    playerClues: [...state.playerClues, clue]
  })),

  isLoading: false,
  setIsLoading: (loading) => set({ isLoading: loading }),

  error: null,
  setError: (error) => set({ error })
}))
