import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
import { openBrowser, capture } from './browser.mjs'

const source = process.argv[2] || 'iris.html'

async function frames(browser) {
  const page = await capture(browser, source, 1280, 720)
  const result = await page.evaluate(() => {
    const player = window.iris
    const { graph } = player
    if (!player.machine) throw Error('WebGL 2를 사용할 수 없습니다.')
    let count = 0,
      legs = 0,
      actions = 0
    for (const shot of graph.shots) {
      const frames = [shot.start, shot.end - 0.18]
      shot.flow.forEach((_, i) => {
        frames.push(shot.start + ((i + 0.5) * shot.flight) / shot.flow.length)
        legs++
      })
      if (shot.action) {
        actions++
        const settled = graph.sample(shot.stop)
        if (settled.focus < 0.95 || settled.progress !== 1) throw Error(shot.title + ' 동작을 끝까지 볼 수 없습니다.')
        frames.push(shot.actionStart, (shot.actionStart + shot.actionEnd) * 0.5, shot.stop)
      }
      for (const t of frames) {
        if (player.show(t).shot !== shot) throw Error('장면 경계 오류 ' + t)
        count++
      }
    }
    return {
      chapters: graph.chapters.length,
      shots: graph.shots.length,
      seconds: graph.seconds,
      actions,
      legs,
      frames: count,
      refs: Object.keys(player.lesson.shelf || {}).length,
      stop: graph.shots[0].stop,
    }
  })
  await page.close()
  return result
}

async function exercise(browser, viewport, result) {
  const page = await browser.newPage({ offline: true, viewport, reducedMotion: 'reduce' })
  const errors = [],
    external = []
  page.setDefaultTimeout(8000)
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('request', (req) => {
    if (/^https?:/.test(req.url())) external.push(req.url())
  })
  await page.goto(pathToFileURL(resolve(source)).href)
  await page.waitForSelector('#chapters button')
  const current = async () => page.locator('#chapters [aria-current]').innerText()
  assert.equal(await page.locator('#chapters button').count(), result.chapters)
  for (let i = 0; i < result.chapters; i++) {
    const button = page.locator('#chapters button').nth(i)
    const name = await button.innerText()
    await button.click()
    await page.locator('#play').click()
    assert.equal(await current(), name)
    assert.equal(await page.locator('body').evaluate((e) => e.scrollWidth), viewport.width)
    await page.locator('#notes').click()
    assert.ok((await page.locator('#paper').innerText()).trim().length)
    await page.keyboard.press('Escape')
  }
  if (result.refs) {
    await page.locator('#sources').click()
    assert.equal(await page.locator('#paper a').count(), result.refs)
    await page.locator('dialog .close').click()
  }
  await page.locator('#parts').click()
  const rect = await page.locator('canvas').boundingBox()
  assert.equal(rect.width, viewport.width)
  const image = () => page.locator('canvas').evaluate((c) => c.toDataURL('image/jpeg', 0.5))
  const original = await image()
  const x = rect.x + rect.width * 0.58,
    y = rect.y + rect.height * 0.46
  await page.mouse.move(x, y)
  await page.mouse.down()
  await page.mouse.move(x + 80, y + 23, { steps: 4 })
  await page.mouse.up()
  assert.ok(original !== (await image()), '회전하지 않음')
  await page.locator('#home').click()
  assert.ok(original === (await image()), '시점 복원 실패')
  await page.locator('#rate').click()
  assert.notEqual(await page.locator('#rate').textContent(), '1×')
  await page.locator('#seek').evaluate((s, v) => {
    s.value = v
    s.dispatchEvent(new Event('input'))
  }, result.stop - 0.17)
  if (await page.locator('#mode').isVisible()) {
    await page.locator('#mode').click()
    await page.locator('#play').click()
    await page.waitForSelector('#play[aria-label="재생"]')
    const t = await page.locator('#seek').evaluate((s) => Number(s.value))
    assert.ok(Math.abs(t - result.stop) < 0.02, '첫 장면 정지 실패')
  }
  assert.deepEqual(errors, [])
  assert.deepEqual(external, [])
  await page.close()
  console.log(viewport.width + '×' + viewport.height, 'offline, navigation, notes, rotation, reset, speed, seek OK')
}

await openBrowser(async (browser) => {
  const result = await frames(browser)
  console.log(JSON.stringify(result))
  const large = await capture(browser, source, 3840, 2160)
  await large.close()
  console.log('3840×2160 capture OK')
  for (const viewport of [
    { width: 1440, height: 900 },
    { width: 390, height: 844 },
    { width: 844, height: 390 },
  ]) {
    await exercise(browser, viewport, result)
  }
})
