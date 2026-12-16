import { readFile, writeFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import { resolve, dirname, join } from 'node:path'
import { createRequire } from 'node:module'

const root = fileURLToPath(new URL('../', import.meta.url))
const read = (p) => readFile(join(root, p), 'utf8')
const require = createRequire(join(process.cwd(), 'package.json'))
const { build } = require('esbuild')
const topic = resolve(process.argv[2] || join(root, 'references/postgres/lesson.js'))
const dest = resolve(process.argv[3] || 'iris.html')
const files = await build({
  entryPoints: [join(root, 'player/main.js')],
  alias: { 'iris-lesson': topic },
  nodePaths: [resolve('node_modules')],
  bundle: true,
  write: false,
  minify: true,
  target: 'es2022',
})
const license = await readFile(join(dirname(require.resolve('three')), '..', 'LICENSE'), 'utf8')
const js = files.outputFiles[0].text.replaceAll(/<\/script/gi, '<\\/script')
const families = [
  ['IrisSans', 'noto-sans-kr', 500, ['korean', 'latin']],
  ['IrisSerif', 'nanum-myeongjo', 400, ['korean', 'latin']],
  ['IrisMono', 'ibm-plex-mono', 500, ['latin']],
]
async function embed([family, id, weight, languages]) {
  const dir = resolve('node_modules/@fontsource', id)
  let css = '/* ' + id + '\n' + (await readFile(join(dir, 'LICENSE'), 'utf8')) + ' */\n'
  for (const code of languages) {
    const name = [id, code, weight, 'normal.woff2'].join('-')
    const data = await readFile(join(dir, 'files', name), 'base64')
    css +=
      '@font-face{font-family:' +
      family +
      ';font-weight:' +
      weight +
      ';src:url(data:font/woff2;base64,' +
      data +
      ') format("woff2")}\n'
  }
  return css
}
const readCSS = (await Promise.all(families.map(embed))).join('') + (await read('player/style.css'))
const page = (await read('player/page.html'))
  .replace('/*style*/', () => readCSS)
  .replace('/*code*/', () => '/* ' + license + ' */\n' + js)
await writeFile(dest, page)
console.log(dest, Buffer.byteLength(page), 'bytes')
