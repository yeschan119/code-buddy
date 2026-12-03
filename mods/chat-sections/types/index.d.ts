export type Entry = {
  id: string
  kind: 'run' | 'edit'
  no: number
  tool: string
  summary: string
  detail: string[]
  isRunning: boolean
  isErrored: boolean
}

declare module 'claude-code' {
  interface PluginState {
    'chat-sections': {
      entries: Shaped<Entry[]>
      isCompact: boolean
      isHidden: boolean
    }
  }
}
