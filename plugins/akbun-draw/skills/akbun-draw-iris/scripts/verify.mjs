import { copyFile, mkdtemp, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { openBrowser } from './browser.mjs'

const [source, trial] = process.argv.slice(2)
if (!source) throw Error('사용법: node verify.mjs 결과.html [직접작성한검사.mjs]')
const test = trial && (await import(pathToFileURL(resolve(trial)))).default
if (trial && typeof test !== 'function') throw Error('검사 파일에서 함수를 기본 내보내기 하세요.')

async function visit(browser, url, viewport) {
  const page = await browser.newPage({ viewport, offline: true, reducedMotion: 'reduce', serviceWorkers: 'block' })
  const issues = new Set()
  const report = (message) => issues.add(message)
  page.setDefaultTimeout(10000)
  page.on('pageerror', (error) => report(error.message))
  page.on('console', (message) => {
    if (message.type() === 'error') report(message.text())
  })
  page.on('request', (request) => {
    const file = request.url().split('#')[0]
    if (file !== url && !/^(blob|data):/.test(file)) report('외부 의존 ' + file)
  })
  page.on('websocket', (socket) => report('외부 연결 ' + socket.url()))
  await page.goto(url)
  await page.evaluate(async () => {
    await document.fonts.ready
    await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(() => resolve())))
  })
  if (test) await test(page)
  const size = viewport.width + '×' + viewport.height
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)
  if (overflow > 0) console.warn(size, '가로 스크롤', overflow + 'px')
  await page.close()
  if (issues.size) throw Error([size, ...issues].join('\n'))
  console.log(size, test ? 'offline + trial OK' : 'offline OK')
}

const dir = await mkdtemp(join(tmpdir(), 'iris-check-'))
try {
  const file = join(dir, 'lesson.html')
  await copyFile(source, file)
  await openBrowser(async (browser) => {
    for (const viewport of [
      { width: 1440, height: 900 },
      { width: 390, height: 844 },
      { width: 844, height: 390 },
    ])
      await visit(browser, pathToFileURL(file).href, viewport)
  })
} finally {
  await rm(dir, { recursive: true, force: true })
}
