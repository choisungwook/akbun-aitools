import { createRequire } from 'node:module'
import { pathToFileURL } from 'node:url'
import { resolve } from 'node:path'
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
  const size = await page.locator('canvas').evaluate((c) => [c.width, c.height])
  if (size[0] !== width || size[1] !== height) throw Error('영상 크기 불일치 ' + size.join('×'))
  return page
}

export async function still(page, t) {
  const encoded = await page.evaluate((at) => {
    window.iris.show(at)
    return document.querySelector('canvas').toDataURL('image/jpeg', 0.97).split(',')[1]
  }, t)
  return Buffer.from(encoded, 'base64')
}
