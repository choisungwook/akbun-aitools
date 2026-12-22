export type SessionRow = {
  id: string
  title: string
  mtimeMs: number
  isCurrent: boolean
}

export type MenuMode = 'actions' | 'rename' | 'delete'

export type View = {
  selectedId: string | null
  menu: MenuMode | null
}

export type MuxKind = 'herdr' | 'tmux' | 'none'

declare module 'claude-code' {
  interface PluginState {
    'akbun-session-list': {
      sessions: Shaped<SessionRow[]>
      view: Shaped<View>
      mux: Shaped<MuxKind>
    }
  }
}
