export const get = (id) => document.getElementById(id)

function add(parent, tag, content) {
  const element = document.createElement(tag)
  if (content != null) element.textContent = content
  parent.append(element)
  return element
}

function table(parent, rows) {
  if (!rows.length) return add(parent, 'small', '0행 · 빈 테이블')
  const grid = add(parent, 'table')
  const cols = Object.keys(rows[0])
  const header = add(grid, 'tr')
  for (const col of cols) add(header, 'th', col)
  for (const row of rows) {
    const tr = add(grid, 'tr')
    for (const col of cols) add(tr, 'td', row[col])
  }
}

function planTree(plan, depth = 0) {
  const pad = '  '.repeat(depth)
  const fields = ['Relation Name', 'Index Name']
  const name = [plan['Subplan Name'], plan['Node Type'], ...fields.map((f) => plan[f])].filter(Boolean).join(' · ')
  const lines = [pad + name + '  (' + plan['Actual Rows'] + '행)']
  for (const field of ['Filter', 'Rows Removed by Filter', 'Index Cond', 'Hash Cond', 'WAL Records']) {
    if (plan[field] != null) lines.push(pad + '  ' + field + ' = ' + plan[field])
  }
  for (const sub of plan.Plans || []) lines.push(planTree(sub, depth + 1))
  return lines.join('\n')
}

function details(parent, label) {
  const box = add(parent, 'details')
  add(box, 'summary', label)
  return box
}

function refs(parent, lesson, keys) {
  for (const key of keys) {
    const [author, title, insight, url] = lesson.shelf[key]
    const section = add(parent, 'section')
    add(section, 'small', author)
    const link = add(section, 'a', title)
    link.href = url
    link.target = '_blank'
    link.rel = 'noopener noreferrer'
    add(section, 'p', insight)
  }
}

function quiz(paper, chapter, index) {
  const [question, answer, other, why] = chapter.quiz
  add(paper, 'h3', '확인 문제')
  add(paper, 'p', question)
  const buttons = add(paper, 'div')
  const message = add(paper, 'p')
  message.setAttribute('aria-live', 'polite')
  const options = index % 2 ? [other, answer] : [answer, other]
  for (const option of options) {
    const button = add(buttons, 'button', option)
    button.onclick = () => {
      for (const item of buttons.children) item.classList.remove('chosen')
      if (option === answer) button.classList.add('chosen')
      message.textContent = (option === answer ? '맞습니다. ' : '다시 생각해 보세요. ') + why
    }
  }
}

function evidence(paper, chapter, lesson) {
  if (!chapter.plans?.length) return
  const ids = chapter.plans
  for (const key of ids) {
    const plan = lesson.plans[key]
    const label = lesson.labels?.[key] || '실행 계획'
    add(paper, 'h3', label)
    if (lesson.queries?.[key]) add(paper, 'pre', lesson.queries[key])
    add(paper, 'pre', planTree(plan))
    add(
      paper,
      'small',
      '추정 비용 ' +
        plan['Total Cost'].toFixed(2) +
        '  ·  공유 버퍼 적중 ' +
        plan['Shared Hit Blocks'] +
        '회  ·  읽기 ' +
        plan['Shared Read Blocks'] +
        '회'
    )
    const rows = lesson.results?.[key]
    if (rows?.length) table(paper, rows)
    const full = details(paper, '실측 계획 JSON')
    add(full, 'pre', JSON.stringify(plan, null, 2))
  }
}

function examples(paper, lesson) {
  if (!lesson.tables) return
  const input = details(paper, '실험에 사용한 원본 데이터')
  for (const [key, rows] of Object.entries(lesson.tables)) {
    add(input, 'h3', key)
    table(input, rows)
  }
}

export function notebook(lesson, onOpen) {
  const panel = document.querySelector('dialog')
  const paper = get('paper')
  function open(title) {
    onOpen()
    get('drawerTitle').textContent = title
    paper.replaceChildren()
    panel.showModal()
    panel.scrollTop = 0
  }
  function notes(chapter, index, variant) {
    open(chapter.tag + '   ·   학습 노트')
    if (variant) {
      add(paper, 'h3', '가정 실험 · ' + variant.title)
      add(paper, 'p', variant.result)
      add(paper, 'h3', '기본 예제의 실측 기록')
    }
    add(paper, 'p', chapter.note)
    add(paper, 'small', lesson.context)
    if (chapter.quiz) quiz(paper, chapter, index)
    examples(paper, lesson)
    evidence(paper, chapter, lesson)
    if (chapter.refs?.length) {
      add(paper, 'h3', '이 단원의 근거')
      refs(paper, lesson, chapter.refs)
    }
  }
  function practice(exercise, apply) {
    open('가정 실험')
    add(paper, 'h3', exercise.title)
    add(paper, 'p', exercise.question)
    for (const [value, label] of exercise.options) {
      const button = add(paper, 'button', label)
      button.onclick = () => {
        panel.close()
        apply(exercise.select(value))
      }
    }
    add(
      paper,
      'small',
      '예제 행으로 계산한 모형입니다. 선택한 동작을 다시 실행하고 결과에서 멈춥니다. 단원이나 장면을 선택하면 기본값으로 돌아갑니다.'
    )
  }
  function sources() {
    const ids = Object.keys(lesson.shelf)
    open('참고 자료   ·   ' + ids.length + '편')
    add(paper, 'p', lesson.context)
    add(paper, 'small', '요점은 오프라인에서도 읽을 수 있습니다. 원문은 새 탭에서 열립니다.')
    refs(paper, lesson, ids)
  }
  panel.querySelector('.close').onclick = () => panel.close()
  panel.onclick = (e) => {
    if (e.target === panel && e.clientX < panel.getBoundingClientRect().left) panel.close()
  }
  return { panel, notes, sources, practice }
}
