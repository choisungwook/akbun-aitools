import { constants, existsSync } from 'node:fs'
import { copyFile, stat } from 'node:fs/promises'

export function requireNewPath(path) {
  if (existsSync(path)) throw Error('이미 있는 파일입니다. 새 출력 경로를 지정하세요. ' + path)
}

export async function publish(video, output) {
  if ((await stat(video)).size === 0) throw Error('영상이 비어 있습니다.')
  await copyFile(video, output, constants.COPYFILE_EXCL)
}
