export type QueuedMessage = {
  id: string
  text: string
}

declare module 'claude-code' {
  interface PluginState {
    'akbun-message-queue': {
      queue: QueuedMessage[]
      runningTurnId: string | null
    }
  }
}
