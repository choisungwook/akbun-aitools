import { spawn } from 'node:child_process'
import { once } from 'node:events'
import { writeFile, mkdtemp, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { pipeline } from 'node:stream/promises'
import { openBrowser, capture, still } from './browser.mjs'
import { fps, size } from './recording.mjs'
import { requireNewPath, publish } from './output.mjs'

const [source, output, ...values] = process.argv.slice(2)
if (!source || !output) throw Error('사용법: node render.mjs 결과.html 영상.mp4 폭 높이')
const [width, height] = size(values)
requireNewPath(output)

async function* images(page, frames) {
  for (let i = 0; i < frames; i++) {
    yield await still(page, i / fps)
    if (i % (fps * 10) === 0) console.log(output, i + '/' + frames)
  }
}

async function encode(page, meta, frames, video) {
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
      video,
    ],
    { stdio: ['pipe', 'ignore', 'inherit'] },
  )
  const [[code]] = await Promise.all([once(cmd, 'close'), pipeline(images(page, frames), cmd.stdin)])
  if (code !== 0) throw Error('ffmpeg 종료 ' + code)
}

await openBrowser(async (browser) => {
  const { page, frames, metadata, count } = await capture(browser, source, width, height)
  const temp = await mkdtemp(join(tmpdir(), 'iris-'))
  const meta = join(temp, 'chapters.txt')
  const video = join(temp, 'video.mp4')
  try {
    await writeFile(meta, metadata)
    await encode(page, meta, frames, video)
    await publish(video, output)
    console.log(output, frames, 'frames', count, 'chapters')
  } finally {
    await rm(temp, { recursive: true, force: true })
  }
})
