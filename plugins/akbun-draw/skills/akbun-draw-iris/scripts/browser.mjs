import { createRequire } from 'node:module'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
import { recording } from './recording.mjs'

const require = createRequire(resolve('package.json'))
const { chromium } = require('playwright-core')

export async function openBrowser(run) {
  const browser = await chromium.launch({ channel: 'chrome', headless: true })
  try {
    await run(browser)
  } finally {
    await browser.close()
  }
}

export async function capture(browser, source, width, height) {
  const page = await browser.newPage({ viewport: { width, height }, offline: true })
  page.on('pageerror', (error) => console.error(error.message))
  await page.goto(pathToFileURL(resolve(source)).href + '#capture')
  await page.waitForFunction(() => !!window.iris)
  const config = await page.evaluate(() => {
    const { seconds, chapters, show, canvas } = window.iris
    if (typeof show !== 'function') throw Error('window.iris.show(t)가 필요합니다.')
    if (canvas != null && !(canvas instanceof HTMLCanvasElement)) throw Error('canvas 요소를 확인하세요.')
    if (canvas && (canvas.width !== innerWidth || canvas.height !== innerHeight)) throw Error('영상 크기 불일치')
    return { seconds, chapters: chapters?.map(({ name, start, end }) => ({ name, start, end })) }
  })
  return { page, ...recording(config) }
}

export async function still(page, t) {
  const encoded = await page.evaluate(async (at) => {
    const player = window.iris
    await player.show(at)
    if (player.canvas) return player.canvas.toDataURL('image/jpeg', 0.97).split(',')[1]
  }, t)
  if (encoded) return Buffer.from(encoded, 'base64')
  return page.screenshot({ type: 'jpeg', quality: 97 })
}
