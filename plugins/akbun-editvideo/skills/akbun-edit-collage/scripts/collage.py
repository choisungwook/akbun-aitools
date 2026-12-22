"""collage: 오프화이트 종이 콜라주 장면 킷. 장면은 scene.py 한 파일에 Scene 호출로만 쓴다(import 없음).

uv run --no-project --python 3.12 --with pillow --with numpy python -I scripts/collage.py times  <scene.py>   # 어절마다 말의 예상 시각
uv run --no-project --python 3.12 --with pillow --with numpy python -I scripts/collage.py check  <scene.py>
uv run --no-project --python 3.12 --with pillow --with numpy python -I scripts/collage.py sketch <scene.py> [out.jpg]   # frames 네 장 2x2, 생략하면 장면 폴더의 sketch.jpg
uv run --no-project --python 3.12 --with pillow --with numpy python -I scripts/collage.py still  <scene.py> out/still.jpg 3.5 8.0
uv run --no-project --python 3.12 --with pillow --with numpy python -I scripts/collage.py render <scene.py> out/scene.mp4  # 무음. 효과음 선택 시 render-sfx
uv run --no-project --python 3.12 --with pillow --with numpy python -I scripts/collage.py vary   <scene.py ...>  # 장면 순서대로, 구도가 바뀌는지
uv run --no-project --python 3.12 --with pillow --with numpy python -I scripts/collage.py selftest

종이 질감·망점·글꼴 받기는 hanji.py를, 색·크기·검사 기준은 references/style.json의 collage를 쓴다. 이 파일에 디자인 값을 새로 쓰지 않는다.
"""
import importlib.util, json, math, random, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("hanji", HERE / "hanji.py")
hj = importlib.util.module_from_spec(_s)
_s.loader.exec_module(hj)
CS = hj.STYLE["collage"]
K = CS["supersample"]
OW, OH, FPS = hj.W, hj.H, hj.FPS
SW, SH = OW * K, OH * K
ACC = hj.rgb(CS["accent"]) + (240,)
SKILL = HERE.parent
LAYOUTS = CS["layouts"]


def ease(p): p = min(max(p, 0), 1); return 1 - (1 - p) ** 3
def back(p): p = min(max(p, 0), 1); return 1 + 2.6 * (p - 1) ** 3 + 1.6 * (p - 1) ** 2
def inout(p): p = min(max(p, 0), 1); return p * p * (3 - 2 * p)


# ---------- 종이 ----------
def grain(w, h, amt, seed): return np.random.default_rng(seed).normal(0, amt, (h, w))


def torn_mask(w, h, jag, seed):
  r = random.Random(seed); st = 14 * K; pts = []
  for x in range(0, w + 1, st): pts.append((x, r.uniform(0, jag)))
  for y in range(0, h + 1, st): pts.append((w - r.uniform(0, jag), y))
  for x in range(w, -1, -st): pts.append((x, h - r.uniform(0, jag)))
  for y in range(h, -1, -st): pts.append((r.uniform(0, jag), y))
  m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon(pts, fill=255); return m


def sheet_img(w, h, tint, seed, text=False, dashed=False):
  im = Image.fromarray(np.clip(np.full((h, w, 3), tint, float) + grain(w, h, 4, seed)[..., None], 0, 255).astype("uint8"))
  d = ImageDraw.Draw(im)
  if text:  # 신문 조각: 글줄만 흐리게
    r = random.Random(seed)
    for y in range(40 * K, h - 30 * K, 22 * K):
      x = 30 * K
      while x < w - 60 * K:
        L = r.randint(18, 70) * K; d.line([(x, y), (x + L, y)], fill=tuple(int(c * 0.93) for c in tint), width=7 * K); x += L + 12 * K
  if dashed:  # 아직 없는 것, 비어 있는 자리
    m, L, g = 14 * K, 26 * K, 16 * K
    for x0, y0, x1, y1 in [(m, m, w - m, m), (w - m, m, w - m, h - m), (w - m, h - m, m, h - m), (m, h - m, m, m)]:
      n = math.dist((x0, y0), (x1, y1))
      for q in range(0, int(n), L + g):
        a, b = q / n, min(q + L, n) / n
        d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=(120, 115, 108), width=4 * K)
  im = im.convert("RGBA"); im.putalpha(torn_mask(w, h, 12 * K, seed)); return im


def shadow(im, off=(8, 10), blur=10, a=70):
  pad = 40 * K; s = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
  s.paste((40, 35, 30, 255), (pad + off[0] * K, pad + off[1] * K), im.getchannel("A").point(lambda v: v * a // 255))
  s = s.filter(ImageFilter.GaussianBlur(blur * K)); s.alpha_composite(im, (pad, pad)); return s


_bg = {}
def background(seed):
  """배경: 오프화이트 종이 + 신문 조각 넷 + 민트 테이프 셋. seed마다 배치가 바뀐다."""
  if seed not in _bg:
    r = random.Random(seed); b = CS["background"]
    bg = Image.fromarray(np.clip(np.full((SH, SW, 3), hj.rgb(b["paper"]), float) + grain(SW, SH, 3, 1)[..., None], 0, 255).astype("uint8")).convert("RGBA")
    spots = [(-60, 40), (1300, 760), (1380, -40), (40, 820), (700, -60)]; r.shuffle(spots)
    for i, (x, y) in enumerate(spots[:4]):
      w, h = r.randint(420, 700), r.randint(200, 380)
      bg.alpha_composite(sheet_img(w * K, h * K, hj.rgb(b["scrap"]), seed * 10 + i, text=True).rotate(r.uniform(-7, 7), expand=True, resample=Image.BICUBIC), (x * K, y * K))
    for _ in range(3):
      x, y = r.randint(0, 1700), r.choice([r.randint(20, 160), r.randint(880, 1000)])
      bg.alpha_composite(Image.new("RGBA", (r.randint(220, 380) * K, 54 * K), hj.rgb(b["tape"]) + (b["tape_alpha"],)).rotate(r.uniform(-12, 12), expand=True), (x * K, y * K))
    _bg[seed] = bg
  return _bg[seed]


yy, xx = np.mgrid[0:OH, 0:OW]
VIG = (1 - CS["background"]["vignette"] * np.clip(((xx - OW / 2) / (OW * 0.62)) ** 2 + ((yy - OH / 2) / (OH * 0.62)) ** 2, 0, 1))[..., None]
GR = [np.random.default_rng(s).normal(0, CS["background"]["grain"], (OH, OW, 1)) for s in range(4)]


# ---------- 대상 ----------
def icon_img(name, width):
  """아이콘 스티커: references/icons.jsonl의 그림, 초록 바탕을 빼고 흰 종이 테두리. 망점은 하지 않는다."""
  row = next((r for r in map(json.loads, open(SKILL / "references/icons.jsonl")) if r["id"] == name), None)
  if row is None or not (SKILL / "assets/icons" / row["file"]).exists():
    return hj.placeholder(int(width), 1.0, name, "cutout")
  img = hj.key_alpha(Image.open(SKILL / "assets/icons" / row["file"]))
  img = img.crop(img.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox())
  width = int(width); img = img.resize((width, max(1, round(width * img.height / img.width))), Image.LANCZOS)
  b = max(6, width // 28); out = Image.new("RGBA", (img.width + 2 * b, img.height + 2 * b), (0, 0, 0, 0))
  big = Image.new("L", out.size, 0); big.paste(img.getchannel("A").point(lambda v: 255 if v > 128 else 0), (b, b))
  for _ in range(max(1, b // 3)): big = big.filter(ImageFilter.MaxFilter(7))
  out.paste(hj.rgb("print") + (255,), (0, 0), big); out.alpha_composite(img, (b, b)); return out


# ---------- 글자 ----------
def tape_img(text, size, white=False, shown=None):
  """찢은 테이프 위 글자. 검은 테이프 = 이름표, 흰 테이프 = 필드·값. shown이 있으면 세는 중인 숫자를 끝 값 폭에 고정폭으로 그린다."""
  f = hj.font("tape", size); b = f.getbbox(text or " ")
  bgc, fg = (hj.rgb(CS["tape_white"]), hj.rgb(CS["tape_black"])) if white else (hj.rgb(CS["tape_black"]), hj.rgb(CS["tape_white"]))
  w = b[2] - b[0] if shown is None else int(hj.mono_len(text, f))
  im = Image.new("RGBA", (w + int(size * 0.95), b[3] - b[1] + int(size * 0.7)), bgc + (255,))
  if shown is None: ImageDraw.Draw(im).text((int(size * 0.475) - b[0], int(size * 0.35) - b[1]), text, font=f, fill=fg)
  else: hj.draw_mono(ImageDraw.Draw(im), int(size * 0.475) + w, int(size * 0.35) - b[1], shown, f, fg)
  im.putalpha(torn_mask(im.width, im.height, 4 * K, len(text))); return im


def big_img(text, size, shown=None):
  """큰 망점 글자: 회사·제품 이름(AWS 등)과 결론 낱말, 대본의 수치. 로고·상자 그림 대신 쓴다."""
  f = hj.font("tag", size); b = f.getbbox(text)
  w = b[2] - b[0] if shown is None else int(hj.mono_len(text, f))
  im = Image.new("L", (w + 40 * K, b[3] - b[1] + 40 * K), 0)
  if shown is None: ImageDraw.Draw(im).text((20 * K - b[0], 20 * K - b[1]), text, font=f, fill=255)
  else: hj.draw_mono(ImageDraw.Draw(im), 20 * K + w, 20 * K - b[1], shown, f, 255)
  a = np.asarray(im).astype(float) / 255
  ys, xs = np.mgrid[0:im.height, 0:im.width]; dots = np.sin(xs * 0.9 / K) * np.sin(ys * 0.9 / K) > -0.6
  worn = np.random.default_rng(3).random(a.shape) > 0.06
  out = Image.new("RGBA", im.size, hj.rgb(CS["big_ink"]) + (255,)); out.putalpha(Image.fromarray((a * dots * worn * 230).astype("uint8"))); return out


VERB_END = hj.VERB_END
SCENE_DIR = Path(".")  # load()가 장면 파일 폴더로 바꾼다. 소재 경로는 이 기준


# ---------- 장면 ----------
class Item:
  def __init__(s, kind, img, pad, x, y, t0, how, out, rot, z, text=""):
    s.kind, s.img, s.pad, s.x, s.y, s.t0, s.how, s.out, s.rot, s.z, s.text = kind, img, pad, x, y, t0, how, out, rot, z, text
    s.moves, s.ok, s.bar = [], (), None
    s.clicks, s.shapes, s.count, s.redraw = [], [], None, None  # 커서 누름·모양, 숫자 세기

  def look(s, t):
    """지금 그릴 그림: 커서는 바뀐 모양, 숫자 카운터는 센 값."""
    if s.shapes: return [img for st, img in s.shapes if st <= t][-1]
    if s.count: return s.redraw(hj.count_text(s.text, ease((t - s.t0) / s.count)))
    return s.img

  def state(s, t):
    if t < s.t0: return None
    x, y, sc, o, r = s.x, s.y, 1.0, 1.0, s.rot
    for mt, dur, kv in s.moves:
      p = inout((t - mt) / dur) if dur else float(t >= mt)
      x += (kv["x"] - x) * p if "x" in kv else 0
      y += (kv["y"] - y) * p if "y" in kv else 0
      sc += (kv["s"] - sc) * p if "s" in kv else 0
      o += (kv["o"] - o) * p if "o" in kv else 0
      r += (kv["r"] - r) * p if "r" in kv else 0
    p = (t - s.t0) / 0.6; dy = 0
    if s.how == "rise": dy = (1 - back(p)) * 80; o *= ease(p * 2)
    elif s.how == "slap": sc *= 1 + (1 - ease(p * 2.5)) * 0.25; o *= ease(p * 4)
    elif s.how == "pop": sc *= max(0.01, back(p * 1.3)); o *= ease(p * 4)
    elif s.how == "fade": o *= ease(p)
    elif s.how == "left": x -= (1 - ease(p)) * 500; o *= ease(p * 3)
    elif s.how == "right": x += (1 - ease(p)) * 500; o *= ease(p * 3)
    for c in s.clicks: sc *= 1 - (1 - hj.STYLE["cursor"]["click_scale"]) * math.sin(math.pi * min(max((t - c) / hj.STYLE["cursor"]["click"], 0), 1))
    if s.out is not None and t >= s.out: o *= max(0.0, 1 - (t - s.out) / 0.45)
    if o <= 0.01: return None
    return x, y + dy, sc, o, r

  def box(s, t):
    st = s.state(t)
    if not st: return None
    x, y, sc = st[:3]; w, h = (s.img.width - 2 * s.pad) * sc / K, (s.img.height - 2 * s.pad) * sc / K
    return (x - w / 2, y - h / 2, x + w / 2, y + h / 2)


class Scene:
  """좌표는 1920x1080 화면 기준. 시간은 초. 등장·표시에 맞춘 소리는 render-sfx에서만 합친다."""
  def __init__(s, sid, dur, intent="", frames=(), narration="", seed=5, words=(), layout=None):
    s.id, s.dur, s.intent, s.frames, s.narration, s.seed, s.words = sid, dur, intent, list(frames), narration, seed, list(words)
    s.layout = layout
    s.items, s.marks, s.cams, s.spots, s.sfx, s.dir = {}, [], [(0, 960, 540, 1.0)], [], [], SCENE_DIR

  def _add(s, kind, id, img, pad, x, y, t0, how, out, rot, z, sound, text=""):
    if id in s.items: raise ValueError(f"id 중복: {id}")
    s.items[id] = Item(kind, img, pad, x, y, t0, how, out, rot, z, text)
    if sound: s.sfx.append((t0, sound))
    return s.items[id]

  # 대상
  def photo(s, id, src, w, x, y, t0, how="rise", out=None, rot=0, z=0):
    p = s.dir / src
    img = hj.treat(Image.open(p), int(w * K), "cutout") if p.exists() else hj.placeholder(int(w * K), 1.0, Path(src).stem, "cutout")
    return s._add("photo", id, shadow(img), 40 * K, x, y, t0, how, out, rot, z, "whoosh-low" if how in ("rise", "pop") else "paper-move")

  def icon(s, id, name, w, x, y, t0, how="rise", out=None, rot=0, z=0):
    return s._add("icon", id, shadow(icon_img(name, w * K)), 40 * K, x, y, t0, how, out, rot, z, "whoosh-low" if how in ("rise", "pop") else "paper-move")

  def sheet(s, id, w, h, x, y, t0, how="fade", out=None, tint=None, rot=-1.0, z=-1, dashed=False):
    tint = hj.rgb(tint or CS["sheet"])
    img = shadow(sheet_img(int(w * K), int(h * K), tint, sum(map(ord, id)) % 97, dashed=dashed), (8, 10), 12, 55)
    return s._add("sheet", id, img, 40 * K, x, y, t0, how, out, rot, z, None if how == "fade" else "paper-move")

  def disc(s, id, d, x, y, t0, how="pop", out=None, z=0):
    img = Image.new("RGBA", (int(d * K), int(d * K))); ImageDraw.Draw(img).ellipse([0, 0, img.width - 1, img.height - 1], fill=ACC)
    return s._add("disc", id, img, 0, x, y, t0, how, out, 0, z, None)

  def bar(s, id, x, y, w, h, frac, t0, out=None):
    """막대: 회색 칸을 frac(0~1)만큼 주황으로 채운다. 정도·비율을 보일 때."""
    it = s.sheet(id, w, h, x, y, t0, out=out, tint=CS["bar"], rot=0, z=0); it.bar = (frac, t0); return it

  # 글자
  @staticmethod
  def _counter(it, draw, count):
    if count:
      cache = {}; it.count = count; it.redraw = lambda v: cache[v] if v in cache else cache.setdefault(v, draw(v))
    return it

  def tape(s, id, text, x, y, t0, how="slap", out=None, rot=None, size=None, white=False, z=0, count=None):
    draw = lambda shown=None: shadow(tape_img(text, (size or CS["tape_size"]) * K, white, shown), (4, 5), 5, 60)
    rot = random.Random(id).uniform(-2.5, 2.5) if rot is None else rot
    it = s._add("text", id, draw(text if count else None), 40 * K, x, y, t0, how, out, rot, z, "paper-move", text)
    return s._counter(it, draw, count)

  def big(s, id, text, x, y, t0, size=None, how="rise", out=None, z=0, count=None):
    draw = lambda shown=None: big_img(text, (size or CS["big_size"]) * K, shown)
    it = s._add("text", id, draw(text if count else None), 20 * K, x, y, t0, how, out, 0, z, "whoosh-low", text)
    return s._counter(it, draw, count)

  def cursor(s, id, x, y, t0, shape="arrow", size=None, how="pop", out=None, z=6):
    """커서: (x, y)가 누르는 점. 화면·앱 안에서 무엇을 누르는지 보일 때. 모양은 move(shape=)로, 누름은 click으로."""
    it = s._add("cursor", id, None, 0, x, y, t0, how, out, 0, z, None)
    it.size = (size or hj.STYLE["cursor"]["size"]) * K; it.shapes = [(t0, hj.cursor_img(shape, it.size))]; it.img = it.shapes[0][1]
    return it

  def click(s, id, t):
    s.items[id].clicks.append(t); s.sfx.append((t, "click")); return s

  def neq(s, id, x, y, t0, size=150, out=None):
    """≠ 표시: 같지 않음."""
    w = int(size * K); img = Image.new("RGBA", (w, w)); d = ImageDraw.Draw(img); lw = int(w * 0.11); ink = hj.rgb(CS["big_ink"]) + (255,)
    d.line([(w * .12, w * .38), (w * .88, w * .38)], fill=ink, width=lw); d.line([(w * .12, w * .62), (w * .88, w * .62)], fill=ink, width=lw)
    d.line([(w * .66, w * .1), (w * .34, w * .9)], fill=ACC, width=lw)
    return s._add("text", id, img, 0, x, y, t0, "pop", out, 0, 3, "marker", "≠")

  def move(self, id, t, dur=0.8, **kv):
    """x, y, s(배율), o(불투명도), r(회전)를 t부터 dur초 동안 바꾼다. 표시는 움직이지 않고 out으로 지운다."""
    if id not in self.items: raise KeyError(f"move는 대상·글자 id에만 쓴다(표시는 out으로 지움): {id}")
    it = self.items[id]
    if "shape" in kv and it.kind != "cursor": raise ValueError(f"shape는 cursor에만 쓴다: {id}")
    if "shape" in kv: it.shapes.append((t, hj.cursor_img(kv.pop("shape"), it.size)))
    if kv: it.moves.append((t, dur, kv))
    return self

  # 표시: 대상 id로 걸면 그 순간 대상의 가장자리에 붙는다
  def arrow(s, id, a, b, t0, out=None, y=None, dash=False, w=None):
    s.marks.append(dict(id=id, kind="arrow", a=a, b=b, t0=t0, out=out, y=y, dash=dash, w=w or CS["arrow"]["width"])); s.sfx.append((t0, "tick"))

  def ring(s, id, target, t0, out=None, pad=1.15):
    s.marks.append(dict(id=id, kind="ring", target=target, t0=t0, out=out, pad=pad)); s.sfx.append((t0, "marker"))

  def underline(s, id, target, t0, out=None):
    s.marks.append(dict(id=id, kind="ul", target=target, t0=t0, out=out)); s.sfx.append((t0, "marker"))

  def pulse(s, id, target, t0, out=None):
    """전파 링: 대상 가장자리(또는 좌표 (x, y))에서 동심원이 차례로 퍼진다. 위치·신호·알림."""
    s.marks.append(dict(id=id, kind="pulse", target=target, t0=t0, out=out)); s.sfx.append((t0, "tick"))

  def cross(s, id, target, t0, out=None):
    s.marks.append(dict(id=id, kind="x", target=target, t0=t0, out=out)); s.sfx.append((t0, "marker"))

  def cam(s, *keys):
    """(t, cx, cy, z) 키. 사이는 부드럽게 잇는다. z ≥ 1."""
    s.cams = list(keys); return s

  def spot(s, t0, ellipse, until=None):
    """(cx, cy, rx, ry) 밖을 어둡게: 결론 하나에 시선을 모을 때."""
    s.spots.append((t0, ellipse, until)); s.sfx.append((t0, "whoosh-low"))

  # 계산
  def _pt(s, ref, t):
    if isinstance(ref, (tuple, list)): return tuple(ref), None
    b = s.items[ref].box(t)
    return (((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), b) if b else (None, None)

  @staticmethod
  def _edge(c, d, b, gap):
    hw, hh = (b[2] - b[0]) / 2, (b[3] - b[1]) / 2
    k = min(hw / abs(d[0]) if abs(d[0]) > 1e-6 else 1e9, hh / abs(d[1]) if abs(d[1]) > 1e-6 else 1e9)
    return (c[0] + d[0] * (k + gap), c[1] + d[1] * (k + gap))

  def arrow_ends(s, m, t):
    """화살표의 시작·끝(화면 좌표). 대상 id면 상자 가장자리에서 gap만큼 떨어진 점."""
    (ca, ba), (cb, bb) = s._pt(m["a"], t), s._pt(m["b"], t)
    if ca is None or cb is None: return None
    if m["y"] is not None: ca, cb = (ca[0], m["y"]), (cb[0], m["y"])
    dx, dy = cb[0] - ca[0], cb[1] - ca[1]; L = math.hypot(dx, dy) or 1; u = (dx / L, dy / L); g = CS["arrow"]["gap"]
    return (s._edge(ca, u, ba, g) if ba else ca), (s._edge(cb, (-u[0], -u[1]), bb, g) if bb else cb)

  def head_len(s, m):
    a = CS["arrow"]; return max(a["head_min"], a["head_ratio"] * m["w"])

  def _cam(s, t):
    ks = s.cams
    for a, b in zip(ks, ks[1:]):
      if t <= b[0]:
        p = inout((t - a[0]) / max(b[0] - a[0], 1e-3)); return [x + (y - x) * p for x, y in zip(a[1:], b[1:])]
    return list(ks[-1][1:])

  def view(s, t):
    cx, cy, z = s._cam(t); vw, vh = OW / z, OH / z
    x0 = min(max(cx - vw / 2, 0), OW - vw); y0 = min(max(cy - vh / 2, 0), OH - vh)
    return x0, y0, vw, vh

  # 그리기
  def _marks(s, f, t):
    d = ImageDraw.Draw(f)
    for m in s.marks:
      if t < m["t0"]: continue
      fade = 1.0 if m["out"] is None or t < m["out"] else max(0, 1 - (t - m["out"]) / 0.45)
      if fade <= 0: continue
      col = ACC[:3] + (int(ACC[3] * fade),); pr = ease((t - m["t0"]) / 0.7)
      if m["kind"] == "arrow":
        ends = s.arrow_ends(m, t)
        if not ends: continue
        p0, p1 = ends; e = (p0[0] + (p1[0] - p0[0]) * pr, p0[1] + (p1[1] - p0[1]) * pr)
        P0, E = (p0[0] * K, p0[1] * K), (e[0] * K, e[1] * K)
        if m["dash"]:
          n = int(math.dist(P0, E) // (34 * K)) + 1
          for i in range(n):
            q0, q1 = i / n, (i + 0.55) / n
            d.line([(P0[0] + (E[0] - P0[0]) * q0, P0[1] + (E[1] - P0[1]) * q0), (P0[0] + (E[0] - P0[0]) * q1, P0[1] + (E[1] - P0[1]) * q1)], fill=col, width=7 * K)
        else:
          d.line([P0, E], fill=col, width=int(m["w"] * K))
        if pr >= 0.85:  # 큰 화살촉: 직선이 아니라 화살표로 읽힌다
          ang = math.atan2(E[1] - P0[1], E[0] - P0[0]); Lh = s.head_len(m) * K * min(1, (pr - 0.85) / 0.15); hw = CS["arrow"]["head_angle"]
          d.polygon([E, (E[0] - Lh * math.cos(ang - hw), E[1] - Lh * math.sin(ang - hw)), (E[0] - Lh * math.cos(ang + hw), E[1] - Lh * math.sin(ang + hw))], fill=col)
        continue
      if m["kind"] == "pulse":
        pk = hj.STYLE["marks"]["pulse"]; tg = m["target"]
        b = None if isinstance(tg, (tuple, list)) else s.items[tg].box(t)
        if not b and not isinstance(tg, (tuple, list)): continue
        cx, cy = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) if b else tg
        r0 = max(b[2] - b[0], b[3] - b[1]) / 2 if b else 0; ad = ImageDraw.Draw(f, "RGBA")
        for i in range(pk["rings"]):
          q = (t - m["t0"]) / pk["period"] - i / pk["rings"]
          if q < 0: continue
          q %= 1; r = (r0 + pk["reach"] * q) * K
          ad.ellipse([cx * K - r, cy * K - r, cx * K + r, cy * K + r], outline=ACC[:3] + (int(240 * (1 - q) * fade),), width=9 * K)
        continue
      b = s.items[m["target"]].box(t)
      if not b: continue
      if m["kind"] == "ring":
        cx, cy = (b[0] + b[2]) / 2 * K, (b[1] + b[3]) / 2 * K
        rx, ry = (b[2] - b[0]) / 2 * m["pad"] * K + 18 * K, (b[3] - b[1]) / 2 * m["pad"] * K + 18 * K
        r = random.Random(m["target"]); n = 70; kk = int(n * 1.1 * pr)
        pts = [(cx + rx * (1 + r.uniform(-.025, .025)) * math.cos(-2 + math.tau * i / n), cy + ry * (1 + r.uniform(-.025, .025)) * math.sin(-2 + math.tau * i / n)) for i in range(kk + 1)]
        if len(pts) > 1: d.line(pts, fill=col, width=9 * K, joint="curve")
      elif m["kind"] == "ul":
        y = (b[3] + 10) * K; d.line([(b[0] * K, y), ((b[0] + (b[2] - b[0]) * pr) * K, y + 3 * K)], fill=col, width=9 * K)
      elif m["kind"] == "x":
        q1, q2 = min(1, pr * 2), max(0, pr * 2 - 1)
        d.line([(b[0] * K, b[1] * K), ((b[0] + (b[2] - b[0]) * q1) * K, (b[1] + (b[3] - b[1]) * q1) * K)], fill=col, width=14 * K)
        if q2 > 0: d.line([(b[2] * K, b[1] * K), ((b[2] - (b[2] - b[0]) * q2) * K, (b[1] + (b[3] - b[1]) * q2) * K)], fill=col, width=14 * K)

  def frame(s, t, i=0):
    f = background(s.seed).copy()
    for it in sorted(s.items.values(), key=lambda it: it.z):
      st = it.state(t)
      if not st: continue
      x, y, sc, o, r = st; img = it.look(t)
      if r: img = img.rotate(r, expand=True, resample=Image.BICUBIC)
      if abs(sc - 1) > 1e-3: img = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.BICUBIC)
      if o < 1: img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: int(v * o)))
      L = Image.new("RGBA", f.size); L.paste(img, (int(x * K - img.width / 2), int(y * K - img.height / 2)), img); f.alpha_composite(L)
      if it.bar and (b := it.box(t)):
        q = ease((t - it.bar[1] - 0.3) / 1.0) * it.bar[0]
        if q > 0 and (b[2] - b[0]) * q > 14:
          ImageDraw.Draw(f).rectangle([b[0] * K + 6 * K, b[1] * K + 6 * K, (b[0] + (b[2] - b[0]) * q) * K - 6 * K, b[3] * K - 6 * K], fill=ACC[:3] + (int(240 * o),))
    s._marks(f, t)
    for t0, (cx, cy, rx, ry), until in s.spots:
      if t < t0: continue
      k = 0.72 * ease((t - t0) / 0.9) * (1 - ease((t - until) / 0.6) if until else 1)
      m = Image.new("L", (SW // 8, SH // 8), int(255 * k)); ImageDraw.Draw(m).ellipse([(cx - rx) * K // 8, (cy - ry) * K // 8, (cx + rx) * K // 8, (cy + ry) * K // 8], fill=0)
      m = m.filter(ImageFilter.GaussianBlur(14)).resize((SW, SH), Image.BILINEAR)
      dk = Image.new("RGBA", (SW, SH), (18, 17, 15, 255)); dk.putalpha(m); f.alpha_composite(dk)
    x0, y0, vw, vh = s.view(t)
    img = f.resize((OW, OH), Image.LANCZOS, box=(x0 * K, y0 * K, (x0 + vw) * K, (y0 + vh) * K)).convert("RGB")
    return np.clip(np.asarray(img).astype(float) * VIG + GR[i % 4], 0, 255).astype("uint8")

  # 검사
  def check(s):
    c = CS["checks"]; res = []
    def ok(name, cond, why=""): res.append((name, bool(cond), why))
    ok("의도 한 문장", s.intent and len(s.intent) <= hj.STYLE["checks"]["intent_max_chars"], f"{len(s.intent)}자")
    fr = s.frames
    ok("프레임 4개, 시간 순서", len(fr) == 4 and all(0 <= a[0] < b[0] <= s.dur for a, b in zip(fr, fr[1:])), f"{len(fr)}개")
    marks = {m["id"]: m for m in s.marks}
    def seen(f, t):
      if f in s.items: return s.items[f].box(t)
      m = marks.get(f); return m and m["t0"] <= t and (m["out"] is None or t < m["out"])
    for t, focus, see in fr:
      ok(f"프레임 {t}s focus(대상·글자·표시 id)가 보임", see and seen(focus, t), focus)
    sees = [f[2].strip() for f in fr]
    ok("프레임 설명(see)이 서로 다르고 4자 이상", len(set(sees)) == len(sees) and all(len(x) >= 4 for x in sees), f"{sees}")
    hc = hj.STYLE["checks"]; need = len(s.narration) / hc["read_cps"] + hc["tail_min"]
    ok("길이가 대본을 담음", s.dur >= need, f"{s.dur}s < {need:.1f}s")
    texts = [it for it in s.items.values() if it.kind == "text"]
    ok("화면 글자는 명사로 끝남(동사·존댓말 어미 금지)", not [it.text for it in texts if VERB_END.search(it.text)], f"{[it.text for it in texts if VERB_END.search(it.text)]}")
    ok("narration 있음", s.narration)
    nonum = [k for k, it in s.items.items() if it.count and not hj.NUMBER.search(it.text)]
    ok("count 글자에 숫자", not nonum, f"{nonum}")
    bad = [w for it in texts if it.text != "≠" for w in hj.off_script(it.text, s.narration + " " + " ".join(s.words))]
    ok("화면 글자는 대본 낱말", not bad, f"{bad}")
    refs = [r for m in s.marks for r in ((m["a"], m["b"]) if m["kind"] == "arrow" else (m["target"],)) if isinstance(r, str) and r not in s.items]
    ok("표시는 있는 대상을 가리킴", not refs, f"{refs}")
    short = []
    for m in s.marks:
      if m["kind"] == "arrow" and not m["dash"]:
        t = m["t0"] + 0.8; e = s.arrow_ends(m, t)
        if e and math.dist(*e) < c["arrow_min_ratio"] * s.head_len(m): short.append(f"{m['id']} {math.dist(*e):.0f}px")
    ok(f"화살표 길이 ≥ 화살촉 {c['arrow_min_ratio']}배", not short, f"{short}")
    cross = []  # 화살표가 지나가며 다른 글자를 가로지르면 글자가 끊겨 보인다
    for m in s.marks:
      if m["kind"] != "arrow": continue
      t = m["t0"] + 0.8; e = s.arrow_ends(m, t)
      if not e: continue
      for k, it in s.items.items():
        b = it.box(t)
        if it.kind != "text" or not b or k in (m["a"], m["b"]) or it.state(t)[3] < 0.6: continue
        if any(b[0] < e[0][0] + (e[1][0] - e[0][0]) * q < b[2] and b[1] < e[0][1] + (e[1][1] - e[0][1]) * q < b[3] for q in [i / 40 for i in range(41)]):
          cross.append(f"{m['id']}→{k}")
    ok("화살표가 글자를 가로지르지 않음", not cross, f"{cross}")
    ok("카메라 z ≥ 1", all(k[3] >= 1 for k in s.cams))
    bad, run = set(), {}
    def inter(a, b): return min(a[2], b[2]) - max(a[0], b[0]) > 6 and min(a[3], b[3]) - max(a[1], b[1]) > 6
    t = 0.0
    while t < s.dur:
      x0, y0, vw, vh = s.view(t)
      vis = {k: it.box(t) for k, it in s.items.items() if it.box(t) and it.state(t)[3] > 0.6 and t - it.t0 > 0.6}
      for k, b in vis.items():
        it = s.items[k]
        if it.kind != "text": continue
        partly = b[2] > x0 and b[0] < x0 + vw and b[3] > y0 and b[1] < y0 + vh
        cut = b[0] < x0 - 1 or b[2] > x0 + vw + 1 or b[1] < y0 - 1 or b[3] > y0 + vh + 1
        run[k] = run.get(k, 0) + 1 if partly and cut else 0
        if run[k] == c["clip_run"]: bad.add(f"화면 밖 잘림 {k} ({t - c['sample_step'] * (c['clip_run'] - 1):.1f}s~)")
        for k2, b2 in vis.items():
          o2 = s.items[k2]
          if k2 == k or (o2.kind == "text" and k2 < k) or o2.kind not in ("text", "icon"): continue
          if inter(b, b2) and k2 not in it.ok and k not in o2.ok: bad.add(f"겹침 {k} / {k2}")
      t += c["sample_step"]
    ok("글자가 글자·아이콘과 겹치지 않고 화면에 다 보임", not bad, f"{sorted(bad)}")
    ok(f"구도 선언({'·'.join(LAYOUTS)})", s.layout in LAYOUTS, f"{s.layout}")
    if s.layout in LAYOUTS and len(fr) == 4:
      ok(f"프레임 3이 구도 {s.layout}를 따름", *s.layout_ok(fr[2][0]))
    return res

  def layout_ok(s, t):
    """프레임 3에서 주인공(가장 큰 사진·아이콘)이 선언한 구도 자리에 있는가. (통과, 이유)"""
    lay = LAYOUTS[s.layout]; x0, y0, vw, vh = s.view(t); z = OW / vw
    if s.layout == "close": return z >= lay["min_z"], f"카메라 z {z:.2f}"
    pics = [(k, b) for k, it in s.items.items() if it.kind in ("photo", "icon") and (b := it.box(t))]
    if not pics: return False, "주인공(사진·아이콘) 없음"
    k, b = max(pics, key=lambda kb: (kb[1][2] - kb[1][0]) * (kb[1][3] - kb[1][1]))
    cx = ((b[0] + b[2]) / 2 - x0) / vw
    if s.layout == "edge": return b[0] < x0 or b[2] > x0 + vw, f"{k}가 화면 끝에 걸리지 않음"
    if s.layout == "center": return lay["band"][0] <= cx <= lay["band"][1], f"{k} 가운데 {cx:.2f}"
    side = cx if s.layout == "left" else 1 - cx
    texts = [((tb[0] + tb[2]) / 2 - x0) / vw for it in s.items.values() if it.kind == "text" and (tb := it.box(t))]
    other = [v for v in texts if (v > cx if s.layout == "left" else v < cx)]
    return side <= lay["max"] and len(other) * 2 >= len(texts), f"{k} 자리 {cx:.2f}, 반대편 글자 {len(other)}/{len(texts)}"

  # 출력
  def sketch(s, out):
    tiles = [Image.fromarray(s.frame(t)).resize((960, 540)) for t, _, _ in s.frames]
    g = Image.new("RGB", (1920, 540 * ((len(tiles) + 1) // 2)))
    for i, im in enumerate(tiles): g.paste(im, ((i % 2) * 960, (i // 2) * 540))
    g.save(out, quality=85); return out

  def effects(s, duration):
    snd = hj.STYLE["sound"]; sdir = s.dir / snd["dir"]; kept, last = [], -9
    for t, n in sorted(s.sfx):
      if t >= duration: break
      files = sorted(sdir.glob(f"{n}.*")) + sorted(sdir.glob(f"{n}-*.*"))
      if files and t - last >= snd["min_gap"]: kept.append((t, files[len(kept) % len(files)], snd["db"].get(n, -16))); last = t
    if not kept:
      raise FileNotFoundError(f"렌더 구간에 맞는 효과음이 없습니다. 파일 위치 {sdir.resolve()}")
    return kept

  def mix(s, video, out, kept, duration):
    snd = hj.STYLE["sound"]
    args, fc = [], ""
    for i, (t, f, db) in enumerate(kept, 1):
      args += ["-i", str(f)]; fc += f"[{i}]adelay={int(max(0, t - snd['lead']) * 1000)}:all=1,volume={db}dB[a{i}];"
    fc += "".join(f"[a{i}]" for i in range(1, len(kept) + 1)) + f"amix=inputs={len(kept)}:normalize=0:duration=longest,apad=whole_dur={duration}[a]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), *args, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-t", str(duration), str(out)], check=True, stdin=subprocess.DEVNULL, timeout=300)

  def frame_count(s, until):
    frames = round((s.dur if until is None else until) * FPS)
    if frames < 1:
      raise ValueError("영상은 한 프레임 이상이어야 합니다.")
    return frames

  def render(s, out, until=None):
    frames = s.frame_count(until)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    for i in range(frames): p.stdin.write(s.frame(i / FPS, i).tobytes())
    p.stdin.close()
    if p.wait():
      raise RuntimeError("콜라주 영상 인코딩 실패")
    return out

  def render_sfx(s, out, until=None):
    duration = s.frame_count(until) / FPS
    kept = s.effects(duration)
    with tempfile.TemporaryDirectory(dir=Path(out).parent) as temp:
      video = s.render(Path(temp) / "picture.mp4", until)
      mixed = Path(temp) / ("mixed" + Path(out).suffix)
      s.mix(video, mixed, kept, duration)
      mixed.replace(out)
    return out


def vary(scenes):
  """바탕은 늘 같은 종이이므로, 이어지는 두 장면은 구도가 달라야 한다."""
  return [(f"{a.id}→{b.id} 구도가 바뀜", a.layout != b.layout, f"{a.layout}") for a, b in zip(scenes, scenes[1:])]


def load(path):
  global SCENE_DIR
  path = Path(path).resolve(); SCENE_DIR = path.parent; ns = {"Scene": Scene}
  exec(compile(path.read_text(), str(path), "exec"), ns)
  s = next(v for v in ns.values() if isinstance(v, Scene)); s.dir = path.parent; return s


def selftest():
  s = Scene("t", 9.0, layout="left", intent="요청이 처리 칸을 지난다", narration="서버가 요청을 처리합니다. 없는 칸은 비어 있습니다. 화면 끝 글자도 겹친 글자도 봅니다.",
            frames=[(0.5, "a", "서버 등장"), (1.6, "b", "빈 칸 등장"), (3.0, "rb", "빈 칸에 동그라미"), (5.0, "w", "처리 이름표")])
  s.icon("a", "server", 180, 400, 540, 0.2)
  s.tape("w", "처리", 700, 760, 0.4)
  s.sheet("b", 300, 160, 1300, 540, 1.0, dashed=True)
  s.arrow("ab", "a", "b", 1.5)
  s.ring("rb", "b", 2.4)
  s.cam((0, 960, 540, 1.0), (9.0, 960, 540, 1.05))
  s.cursor("cur", 1300, 600, 2.0); s.move("cur", 2.6, 0.5, x=1250, shape="hand"); s.click("cur", 3.2)
  s.pulse("ping", "a", 1.0); s.pulse("here", (1500, 300), 1.2)
  r = s.check(); assert all(p for _, p, _ in r), [x for x in r if not x[1]]
  assert s.items["cur"].look(2.8) is not s.items["cur"].look(2.1), "커서 모양이 바뀌지 않음"
  s.tape("cnt", "처리", 400, 900, 0.3, count=1.0)
  assert any("count" in n and not p for n, p, _ in s.check()), "숫자 없는 count 미검출"
  s.items.pop("cnt"); s.big("cnt", "3,224", 1500, 860, 0.3, size=80, count=1.0)
  assert s.items["cnt"].look(0.5).size == s.items["cnt"].look(2.0).size, "세는 동안 글자 폭이 바뀜"
  s.frame(3.3); s.items.pop("cnt")
  s.tape("v", "없습니다", 1300, 760, 3.2)
  assert any("명사" in n and not p for n, p, _ in s.check()), "동사 끝 미검출"
  s.items.pop("v"); s.tape("v", "감소", 1300, 760, 3.2)
  assert any("대본 낱말" in n and not p for n, p, _ in s.check()), "대본 밖 낱말 미검출"
  s.items.pop("v"); s.tape("o", "겹친 글자", 700, 760, 3.2)
  assert any("겹치지" in n and not p for n, p, _ in s.check()), "겹침 미검출"
  s.items.pop("o"); s.tape("edge", "화면 끝 글자", 1900, 300, 3.2)
  assert any("겹치지" in n and not p for n, p, _ in s.check()), "잘림 미검출"
  s.move("a", 3.3, 0.5, s=0.9)
  s.items.pop("edge"); s.arrow("near", "a", (560, 540), 3.4)
  assert any("화살촉" in n and not p for n, p, _ in s.check()), "짧은 화살표 미검출"
  s.marks.pop(); s.tape("mid", "요청", 860, 540, 0.3)
  assert any("가로지르지" in n and not p for n, p, _ in s.check()), "화살표가 글자를 가로지름 미검출"
  s.items.pop("mid")
  m = s.marks[0]; p0, p1 = s.arrow_ends(m, 3.0); bb = s.items["b"].box(3.0)
  assert abs(p1[0] - (bb[0] - CS["arrow"]["gap"])) < 1, "화살표 끝이 대상 가장자리에 붙지 않음"
  for wrong in ("edge", "right", "center", "close"):
    s.layout = wrong; assert not s.layout_ok(3.0)[0], f"왼쪽 주인공을 {wrong}로 통과시킴"
  s.layout = "left"
  a, b = Scene("a", 1, layout="left"), Scene("b", 1, layout="left")
  assert not all(p for _, p, _ in vary([a, b])), "같은 구도 연속 미검출"
  b.layout = "close"; assert all(p for _, p, _ in vary([a, b]))
  with tempfile.TemporaryDirectory() as d:
    s.sketch(Path(d) / "s.jpg"); assert Image.open(Path(d) / "s.jpg").size == (1920, 1080)
    s.dir = Path(d) / "scene"
    s.dir.mkdir()
    fx = s.dir / hj.STYLE["sound"]["dir"]
    fx.mkdir(parents=True)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=duration=0.2", str(fx / "click.wav")], check=True)
    s.sfx = [(0.1, "click")]
    picture = s.render(Path(d) / "picture.mp4", until=0.5)
    audible = s.render_sfx(Path(d) / "mixed.mp4", until=0.5)
    probe = ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration", "-of", "json"]
    for path, types in [(picture, ["video"]), (audible, ["video", "audio"])]:
      streams = json.loads(subprocess.check_output([*probe, str(path)]))["streams"]
      assert [stream["codec_type"] for stream in streams] == types
      assert all(abs(float(stream["duration"]) - 0.5) < 1 / FPS for stream in streams), streams
    before = audible.read_bytes()
    s.sfx = [(0.1, "missing"), (0.5, "click")]
    try:
      s.render_sfx(audible, until=0.5)
    except FileNotFoundError as error:
      assert str(fx.resolve()) in str(error)
    else:
      raise AssertionError("구간 밖 효과음만 있는데 합본을 저장함")
    assert audible.read_bytes() == before
  print("selftest ok")


def main():
  cmd = sys.argv[1]
  if cmd == "selftest": return selftest()
  if cmd == "vary": sys.exit(0 if hj.report(vary([load(x) for x in sys.argv[2:]])) else 1)
  s = load(sys.argv[2])
  if cmd == "times":  # 어절마다 말이 나오는 예상 시각(초당 read_cps 글자)
    cps = hj.STYLE["checks"]["read_cps"]; i = 0
    for w in s.narration.split():
      i = s.narration.index(w, i); print(f"{i / cps:5.1f}s  {w}"); i += len(w)
    print(f"대본 길이 {len(s.narration) / cps:.1f}s"); return
  if cmd == "check":
    sys.exit(0 if hj.report(s.check()) else 1)
  if cmd == "sketch": print(s.sketch(sys.argv[3] if len(sys.argv) > 3 else s.dir / "sketch.jpg"))
  elif cmd == "still":
    ts = [float(x) for x in sys.argv[4:]]; tiles = [Image.fromarray(s.frame(t)).resize((640, 360)) for t in ts]
    g = Image.new("RGB", (1920, 360 * ((len(tiles) + 2) // 3)))
    for i, im in enumerate(tiles): g.paste(im, ((i % 3) * 640, (i // 3) * 360))
    g.save(sys.argv[3], quality=82)
  elif cmd == "render": print(s.render(sys.argv[3]))
  elif cmd == "render-sfx": print(s.render_sfx(sys.argv[3]))


if __name__ == "__main__":
  main()
