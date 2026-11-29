// akbun-edit-deck-motion 보간 엔진. 움직임 규칙은 이 파일 하나에만 있다.
// 디자인 원천(render.html)이 연 stateAt·drawState와 edit.js(window.EDIT, 시작·끝 시각이 확정된 시간표)를 쓴다.
// video.html?t=초 → 그 시각 한 프레임, ?play=1 → 실시간 재생. 영상 도구는 window.motion.frameAt(t)로 프레임을 그린다.
(() => {
  const E = window.EDIT, c = document.getElementById('c'), g = c.getContext('2d');
  const EASE = {
    linear: p => p,
    inOut: p => p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2,
    out: p => 1 - Math.pow(1 - p, 3),
  };
  const lerp = (a, b, p) => a + (b - a) * p;
  const GEOM = ['x', 'y', 'w', 'h', 'cx', 'cy'];

  // 같은 id 요소의 위치·크기만 보간한다. 모양(role)·글자는 보간하지 않고 교차 페이드로 넘긴다.
  function moveTo(e, other, p) {
    if (!other) return e;
    const out = Object.assign({}, e);
    GEOM.forEach(k => { if (typeof e[k] === 'number' && typeof other[k] === 'number') out[k] = lerp(e[k], other[k], p); });
    if (e.points && other.points && e.points.length === other.points.length)
      out.points = e.points.map((pt, i) => [lerp(pt[0], other.points[i][0], p), lerp(pt[1], other.points[i][1], p)]);
    return out;
  }
  function midStates(A, B, p) {
    const byA = new Map(A.elements.map(e => [e.id, e])), byB = new Map(B.elements.map(e => [e.id, e]));
    const MA = Object.assign({}, A, { elements: A.elements.map(e => moveTo(e, byB.get(e.id), p)) });
    // B 쪽은 B의 모양을 쓰되 위치는 A→B의 p 지점(= B에서 A 쪽으로 1-p)
    const MB = Object.assign({}, B, { elements: B.elements.map(e => moveTo(e, byA.get(e.id), 1 - p)) });
    return [MA, MB];
  }

  const offA = document.createElement('canvas'), offB = document.createElement('canvas');
  offA.width = offB.width = c.width; offA.height = offB.height = c.height;
  function blend(SA, SB, p) {
    drawState(SA); offA.getContext('2d').drawImage(c, 0, 0);
    drawState(SB); offB.getContext('2d').drawImage(c, 0, 0);
    g.save(); g.globalAlpha = 1; g.drawImage(offA, 0, 0); g.globalAlpha = p; g.drawImage(offB, 0, 0); g.restore();
  }
  // 다른 슬라이드로 갈 때: 앞 장면이 배경으로 사라진 뒤 다음 장면이 나타난다(두 장면 글자가 겹치지 않게)
  function through(SA, SB, p) {
    const S = p < 0.5 ? SA : SB, a = p < 0.5 ? 1 - 2 * p : 2 * p - 1;
    drawState(S); offA.getContext('2d').drawImage(c, 0, 0);
    g.save(); g.fillStyle = window.TOKENS.colors.BG; g.fillRect(0, 0, c.width, c.height);
    g.globalAlpha = a; g.drawImage(offA, 0, 0); g.restore();
  }

  const pages = E.pages, state = pg => stateAt(pg.slide, pg.step);
  function pageAt(t) {
    let i = pages.findIndex(pg => t < pg.end);
    return i < 0 ? pages.length - 1 : i;
  }
  function frameAt(t) {
    const i = pageAt(t), pg = pages[i], B = state(pg);
    const inEnd = pg.start + (pg.in || 0);
    if (i === 0 || t >= inEnd) { drawState(B); return; }
    const prev = pages[i - 1], A = state(prev);
    const p = (EASE[pg.ease || 'inOut'] || EASE.inOut)(Math.max(0, Math.min(1, (t - pg.start) / pg.in)));
    if (prev.slide !== pg.slide) { through(A, B, p); return; }
    const [MA, MB] = midStates(A, B, p);                         // 같은 슬라이드: 위치 보간 + 교차 페이드
    blend(MA, MB, p);
  }
  function captionAt(t) {
    const i = pageAt(t), pg = pages[i];
    if (t >= pg.start + (pg.in || 0)) return pg.caption || '';
    return i > 0 && pages[i - 1].caption === pg.caption ? (pg.caption || '') : '';   // 같은 자막은 전환 중에도 이어서
  }

  // 시각 t의 위치 보간 결과(같은 슬라이드 전환일 때 B쪽 요소). 시험과 영상 도구 확인용
  function probe(t) {
    const i = pageAt(t), pg = pages[i];
    if (i === 0 || t >= pg.start + (pg.in || 0) || pages[i - 1].slide !== pg.slide) return state(pg).elements;
    const p = (EASE[pg.ease || 'inOut'] || EASE.inOut)((t - pg.start) / pg.in);
    return midStates(state(pages[i - 1]), state(pg), p)[1].elements;
  }
  window.motion = { frameAt, captionAt, probe, duration: E.duration, fps: E.fps, pages };

  // 영상 내보내기 앱(akbun-edithtmlvideo)의 장면 입력 계약. 앱은 보간을 따로 구현하지 않고 이것만 부른다.
  const readyP = new Promise(r => { const k = () => document.title === 'ready' || document.title === 'frame-ready' ? r() : setTimeout(k, 30); k(); });
  window.akbunScene = {
    duration: E.duration,
    captions: pages.filter(pg => pg.caption).map(pg => ({ start: pg.start + (pg.in || 0), end: pg.end, text: pg.caption })),
    ready: readyP,
    seek(t) { frameAt(Math.max(0, Math.min(E.duration, t))); },
  };

  // 렌더러가 글꼴을 다 받고 첫 장을 그린 뒤(title=ready)에 시작한다
  const ready = () => new Promise(r => { const k = () => document.title === 'ready' ? r() : setTimeout(k, 30); k(); });
  ready().then(() => {
    const q = new URLSearchParams(location.search);
    let cap = null;
    if (q.get('caption') === '1') {   // 확인용 미리보기에서만 자막을 화면에 얹는다. 영상 프레임은 자막 없이 그리고 자막은 SRT로 따로 넘긴다
      const T = window.TOKENS; cap = document.createElement('div');
      Object.assign(cap.style, { position: 'fixed', left: 0, right: 0, bottom: (1080 - T.layout.diagram.bottom) / 2 + 'px', textAlign: 'center',
        font: `${T.typography.weights.base} ${T.typography.sizes.message}px '${T.typography.family.render}'`, color: T.colors.BODY });
      document.body.appendChild(cap);
    }
    const show = t => { frameAt(t); if (cap) cap.textContent = captionAt(t); };
    if (q.has('probe')) { document.getElementById('report').textContent = JSON.stringify(probe(+q.get('probe'))); document.title = 'frame-ready'; return; }
    if (q.has('t')) { show(+q.get('t')); document.title = 'frame-ready'; return; }
    if (q.get('play') === '1') { const t0 = performance.now();
      const tick = now => { const t = ((now - t0) / 1000) % E.duration; show(t); requestAnimationFrame(tick); };
      requestAnimationFrame(tick); }
  });
})();
