import type { ClientModule } from 'claude-code'

type Row = { id: string; title: string; age: string; isCurrent: boolean }
type Props = { rows: Row[]; selectedId: string | null }

// 터미널의 세션 목록. 한 줄이 세션 하나라 pointer의 y가 곧 행 번호다.
// 왼쪽 클릭은 선택, 오른쪽 클릭은 메뉴. 클릭해 키를 받은 뒤에는 ↑↓로 옮기고 Enter·m으로 메뉴를 연다
const Rows: ClientModule<Props> = (props, surface) => {
  const { Box, Text } = surface.elements
  const { rows, selectedId } = props
  const selectedIndex = rows.findIndex(row => row.id === selectedId)

  surface.onPointer(event => {
    const row = rows[event.y]
    if (event.type !== 'down' || !row) return
    surface.post({ kind: event.button === 'right' ? 'menu' : 'select', id: row.id })
  })

  surface.onKey(event => {
    const step = event.key === 'up' || event.key === 'k' ? -1 : event.key === 'down' || event.key === 'j' ? 1 : 0
    const next = rows[Math.min(rows.length - 1, Math.max(0, selectedIndex + step))]
    if (step !== 0 && next) surface.post({ kind: 'select', id: next.id })
    const current = rows[selectedIndex]
    if ((event.key === 'return' || event.key === 'm') && current) surface.post({ kind: 'menu', id: current.id })
    // 그 밖의 글자는 메뉴 단축키일 수 있어 hooks module로 넘긴다
    else if (step === 0 && event.key.length === 1 && !event.ctrl && !event.meta) surface.post({ kind: 'key', key: event.key })
  })

  return (
    <Box flexDirection="column">
      {rows.map(row => (
        <Text wrap="truncate-end" inverse={row.id === selectedId} dimColor={!row.isCurrent && row.id !== selectedId}>
          {row.isCurrent ? '●' : ' '} {row.age.padStart(4)} {row.title}
        </Text>
      ))}
    </Box>
  )
}

export default Rows
