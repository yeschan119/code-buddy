export type HistoryItem = {
  id: number
  question: string
  answer: string | null
  at: number
  tools: number
  rerunOf?: number
}

declare module 'claude-code' {
  interface PluginState {
    'prompt-history': {
      items: Shaped<HistoryItem[]>
      selected: number | null
      query: string
    }
  }
}
