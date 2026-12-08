export type Entry = {
  id: string
  kind: 'run' | 'edit'
  no: number
  tool: string
  summary: string
  detail: string[]
  isRunning: boolean
  isErrored: boolean
  /** 코드 수정 항목에만 있음: @@ 머리말을 가진 unified-diff 헝크 */
  patch?: string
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
