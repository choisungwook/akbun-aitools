import { spawn } from 'node:child_process'
import { once } from 'node:events'
import { writeFile, mkdtemp, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { openBrowser, capture, still } from './browser.mjs'

const [source = 'iris.html', output = 'iris.mp4', w = '1080', h = '1920'] = process.argv.slice(2)
const [width, height] = [Number(w), Number(h)]
if (![width, height].every((n) => Number.isInteger(n) && n >= 240 && n % 2 === 0))
  throw Error('가로와 세로는 240 이상의 짝수 픽셀로 지정하세요.')
const fps = 30

function metadata(chapters) {
  const escape = (s) => s.replace(/[\\;#=\n]/g, '\\$&')
  return (
    ';FFMETADATA1\n' +
    chapters
      .map(({ name, start, end }) =>
        [
          '[CHAPTER]',
          'TIMEBASE=1/1000',
          'START=' + Math.round(start * 1000),
          'END=' + Math.round(end * 1000),
          'title=' + escape(name),
        ].join('\n')
      )
      .join('\n') +
    '\n'
  )
}

async function encode(page, meta, frames) {
  const cmd = spawn(
    'ffmpeg',
    [
      '-nostdin',
      '-hide_banner',
      '-loglevel',
      'error',
      '-n',
      '-f',
      'image2pipe',
      '-framerate',
      String(fps),
      '-vcodec',
      'mjpeg',
      '-i',
      'pipe:0',
      '-f',
      'ffmetadata',
      '-i',
      meta,
      '-map',
      '0:v',
      '-map_chapters',
      '1',
      '-vf',
      'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
      '-c:v',
      'libx264',
      '-preset',
      'fast',
      '-crf',
      '16',
      '-colorspace',
      'bt709',
      '-color_trc',
      'bt709',
      '-color_primaries',
      'bt709',
      '-movflags',
      '+faststart',
      output,
    ],
    { stdio: ['pipe', 'ignore', 'inherit'] }
  )
  const done = once(cmd, 'close')
  let broken
  cmd.stdin.on('error', (err) => {
    broken = err
  })
  try {
    for (let i = 0; i < frames; i++) {
      const image = await still(page, i / fps)
      if (broken || cmd.exitCode != null) throw broken || Error('ffmpeg 종료 ' + cmd.exitCode)
      if (!cmd.stdin.write(image)) await once(cmd.stdin, 'drain')
      if (i % (fps * 10) === 0) console.log(output, i + '/' + frames)
    }
  } finally {
    cmd.stdin.end()
    const [code] = await done
    if (code !== 0) throw Error('ffmpeg 종료 ' + code)
  }
}

await openBrowser(async (browser) => {
  const page = await capture(browser, source, width, height)
  const { seconds, chapters, webgl } = await page.evaluate(() => {
    const { machine, graph } = window.iris
    return {
      seconds: graph.seconds,
      webgl: !!machine,
      chapters: graph.chapters.map(({ name, start, end }) => ({ name, start, end })),
    }
  })
  if (!webgl) throw Error('3D 비디오 출력에는 WebGL 2가 필요합니다.')
  const temp = await mkdtemp(join(tmpdir(), 'iris-'))
  const meta = join(temp, 'chapters.txt')
  const frames = Math.ceil(seconds * fps)
  try {
    await writeFile(meta, metadata(chapters))
    await encode(page, meta, frames)
    console.log(output, frames, 'frames', chapters.length, 'chapters')
  } finally {
    await rm(temp, { recursive: true, force: true })
  }
})
