// 호롱 그리기 부품. TOKENS는 horong.py build가 넣는다. 장면 파일은 film(t)만 정의한다(t는 초).
const C = Object.fromEntries(Object.entries(TOKENS.color).map(([k, v]) => [k, v.hex]));
const LIGHT = new Set([C.PAPER, C.GOLD, C.TEAL, C.CORAL, C.STONE, C.CREAM]); // 이 면 위의 선과 글자는 DARK
const LN = TOKENS.line, FONT = TOKENS.type.picture;
const TALL = document.getElementById('s').viewBox.baseVal.height > 1080, PX = TALL ? TOKENS.type.px_tall_1080x1920 : TOKENS.type.px_wide_1920x1080;
const OK = new Set([...Object.values(C), 'none']);
const named = c => { if (!OK.has(c)) throw Error(`토큰에 없는 색: ${c}`); return c; };
let svg = '', BOIL = 0;
const cl = x => Math.max(0, Math.min(1, x)), lp = (a, b, k) => a + (b - a) * k;
const fade = (t, a, d = TOKENS.motion.fade.sec) => { const x = cl((t - a) / d); return x * x * (3 - 2 * x); };
const pop = (t, a) => { const m = TOKENS.motion.pop, x = cl((t - a) / m.sec); return x <= 0 ? 0 : 1 + m.cubic * (x - 1) ** 3 + m.square * (x - 1) ** 2; };
const rnd = (...a) => { let h = 7; for (const v of a) h = Math.imul(h ^ (Math.round(v * 97) * 7919 + 13), 0x5bd1e995) ^ (h >>> 13); return ((h >>> 0) % 10007) / 10007; };
// 손으로 그은 선. 초당 redraw_per_sec번 모양이 바뀌어 멈춘 화면도 살아 있다
const wob = (pts, amp, seed, close) => {
  if (close) pts = [...pts, pts[0]];
  const q = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [a, b] = [pts[i], pts[i + 1]], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / LN.segment_px));
    for (let j = 0; j < n; j++) q.push([0, 1].map(k => lp(a[k], b[k], j / n) + (rnd(seed + 5 * k, i, j, BOIL) - .5) * amp * (j ? 2 : 1)));
  }
  q.push(close ? q[0] : pts.at(-1));
  return 'M' + q.map(p => p.map(v => v.toFixed(1)).join(' ')).join('L') + (close ? 'Z' : '');
};
// f=면 색, c=선 색, w=굵기, p=그려진 정도(0~1), o=투명도
const path = (d, { w = LN.width, c, f = 'none', p = 1, o = 1 } = {}) => {
  named(f); named(c ??= LIGHT.has(f) ? C.DARK : C.INK);
  if (o <= .01 || p <= .005) return;
  svg += `<path d="${d}" fill="${f}" fill-opacity="${p}" stroke="${c}" stroke-width="${w}" stroke-linecap="${LN.cap}" stroke-linejoin="round" opacity="${o}"${p < 1 ? ` pathLength="1" stroke-dasharray="${p} 2"` : ''}/>`;
};
const line = (pts, o = {}) => path(wob(pts, o.amp ?? LN.wobble_px, o.seed ?? 1), o);
const rect = (x, y, w, h, o = {}) => path(wob([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], o.amp ?? LN.wobble_px, o.seed ?? x + y, true), o);
const txt = (x, y, s, size, { c = C.INK, a = 'middle', o = 1 } = {}) => {
  named(c);
  if (size < PX.min) throw Error(`글자가 작다: ${s} ${size}px, ${PX.min}px 이상`);
  if (o > .01) svg += `<text x="${x}" y="${y}" font-size="${size}" font-family="${FONT.font}" font-weight="${FONT.weight}" fill="${c}" opacity="${o}" text-anchor="${a}">${String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;')}</text>`;
};
const arrow = (x0, y0, x1, y1, o = {}) => {
  line([[x0, y0], [x1, y1]], o);
  if ((o.p ?? 1) < .9) return;
  const t = Math.atan2(y1 - y0, x1 - x0), { px: h, radian: r } = LN.arrow_head, e = s => [x1 - h * Math.cos(t + s), y1 - h * Math.sin(t + s)];
  line([e(-r), [x1, y1], e(r)], { ...o, p: 1, seed: 9 });
};
const grp = (transform, draw, o = 1) => { if (o <= .01) return; svg += `<g transform="${transform}" opacity="${o}">`; draw(); svg += '</g>'; };
// 세거나 옮기는 대상: 가운데가 (x, y)인 카드. k는 pop 값. 이름만 보이면 되는 것은 txt로 쓴다
const card = (x, y, w, h, s, { f = C.PAPER, size = PX.label[0], k = 1, o = 1 } = {}) => { if (k > .01) grp(`translate(${x} ${y}) scale(${k})`, () => { rect(-w / 2, -h / 2, w, h, { f, w: LN.detail, seed: w + x }); if (s) txt(0, size * .34, s, size, { c: LIGHT.has(f) ? C.DARK : C.INK }); }, o); };
// 입체 상자: 장치나 프로그램. 이름은 txt로 앞면에 쓴다
const block = (x, y, w, h) => {
  const [a, b] = TOKENS.block.depth_px, P = p => 'M' + p.map(v => v.join(' ')).join('L') + 'Z', o = { w: LN.detail, c: C.INK };
  path(P([[x, y], [x + a, y - b], [x + w + a, y - b], [x + w, y]]), { ...o, f: C.EDGE });
  path(P([[x + w, y], [x + w + a, y - b], [x + w + a, y + h - b], [x + w, y + h]]), { ...o, f: C.DARK });
  rect(x, y, w, h, { f: C.PANEL });
};
// 프레임 하나. 렌더러는 show(프레임 / fps)를 부른 뒤 화면을 찍는다
window.show = async t => {
  await document.fonts.load(`${FONT.weight} 40px ${FONT.font}`);
  svg = ''; BOIL = Math.floor(t * LN.redraw_per_sec) % LN.poses;
  film(t);
  document.getElementById('s').innerHTML = svg;
};
