"""docflip: 공식문서 캡처 여러 장을 책상 위 인쇄물처럼 겹쳐 놓고 모서리부터 한 장씩 넘기는 장면을 만든다.

uv run --no-project --python 3.12 --with pillow --with numpy python scripts/docflip.py capture <url> out/page.png [폭] [높이]
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/docflip.py grid    out/page.png out/page-grid.png   # 표시 위치를 고를 좌표 격자
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/docflip.py check   scene.json
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/docflip.py times   scene.json   # cue 낱말의 예상 시각
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/docflip.py sketch  scene.json out/sketch.png
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/docflip.py render  scene.json out/scene.mp4
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/docflip.py selftest

색·크기·움직임 값은 references/style.json 하나에서 읽는다.
"""
import json, math, os, random, re, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
STYLE = json.loads((HERE.parent / "references" / "style.json").read_text())
W, H = STYLE["canvas"]["width"], STYLE["canvas"]["height"]
FPS = STYLE["canvas"]["fps"]
PG, TURN, MK, CK = STYLE["page"], STYLE["turn"], STYLE["marks"], STYLE["checks"]
PW, PH = PG["w"], PG["h"]
FONT_DIR = Path(os.environ.get("DOCFLIP_FONT_DIR", Path.home() / ".cache" / "akbun-docflip" / "fonts"))


def hexrgb(h):
  h = h.lstrip("#")
  return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ease(p, kind="inout"):
  p = min(1.0, max(0.0, p))
  return p * p * (3 - 2 * p) if kind == "inout" else 1 - (1 - p) ** 3


# ---------- 시간표 ----------
def windows(spec):
  """페이지마다 (보이기 시작, 넘김 시작 또는 끝)."""
  out, start = [], 0.0
  for pg in spec["pages"]:
    end = pg.get("turn", spec["duration"])
    out.append((start, end))
    start = end + TURN["dur"]
  return out


def cue_time(spec, cue):
  i = spec.get("narration", "").find(cue)
  return None if i < 0 else i / CK["read_cps"]


# ---------- 소재 ----------
_cache = {}


def capture_img(src, base_dir):
  path = (base_dir / src).resolve()
  if path not in _cache:
    _cache[path] = Image.open(path).convert("RGB")
  return _cache[path]


def crop_box(img, pg):
  """캡처에서 페이지에 들어갈 영역(캡처 픽셀). 폭은 캡처 전체, 높이는 페이지 비율."""
  ch = round(img.width * PH / PW)
  y = max(0, min(pg.get("y", 0), max(0, img.height - ch)))
  return 0, y, img.width, y + ch


def page_base(pg, base_dir):
  key = ("page", pg["src"], pg.get("y", 0))
  if key not in _cache:
    img = capture_img(pg["src"], base_dir)
    im = img.crop(crop_box(img, pg)).resize((PW, PH), Image.LANCZOS)
    a = np.asarray(im, np.float32)
    a = (a - 128) * PG["print_contrast"] + 128
    paper = np.array(hexrgb(PG["paper"]), np.float32)
    a = a * (1 - PG["print_tint"]) + paper * PG["print_tint"]
    _cache[key] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
  return _cache[key]


def backdrop(spec, base_dir):
  key = ("bg", spec.get("backdrop"))
  if key in _cache:
    return _cache[key]
  b = STYLE["backdrop"]
  a = np.ones((H, W, 3), np.float32) * np.array(hexrgb(b["color"]), np.float32)
  src = spec.get("backdrop")
  if src:
    ph = Image.open(base_dir / src).convert("RGB")
    s = max(W / ph.width, H / ph.height)
    ph = ph.resize((math.ceil(ph.width * s), math.ceil(ph.height * s)), Image.LANCZOS)
    ph = ph.crop(((ph.width - W) // 2, (ph.height - H) // 2, (ph.width - W) // 2 + W, (ph.height - H) // 2 + H))
    ph = ph.filter(ImageFilter.GaussianBlur(b["photo_blur"]))
    a = a * (1 - b["photo_opacity"]) + np.asarray(ph, np.float32) * b["photo_opacity"]
  rng = np.random.default_rng(3)
  a += rng.normal(0, b["noise"], (H, W, 1))
  yy, xx = np.mgrid[0:H, 0:W]
  r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
  a *= (1 - b["vignette"] * np.clip(r - 0.35, 0, 1))[..., None]
  _cache[key] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
  return _cache[key]


# ---------- 손으로 그은 표시 ----------
def mark_points(m, sx, oy, seed):
  """표시의 선 좌표(페이지 픽셀). box는 캡처 픽셀이라 배율 sx와 세로 위치 oy로 옮긴다."""
  x0, y0, x1, y1 = m["box"]
  x0, x1, y0, y1 = x0 * sx, x1 * sx, (y0 - oy) * sx, (y1 - oy) * sx
  cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
  rnd = random.Random(seed)
  wob = lambda: rnd.uniform(-MK["wobble"], MK["wobble"])
  shape, pts = m["shape"], []
  if shape == "underline":
    pts = [(x0 + (x1 - x0) * i / 24, y1 + 8 + 3 * math.sin(i / 3) + wob()) for i in range(25)]
  elif shape == "box":
    corners = [(x0 - 8, y0 - 8), (x1 + 8, y0 - 8), (x1 + 8, y1 + 8), (x0 - 8, y1 + 8), (x0 - 6, y0 - 12)]
    for (ax, ay), (bx, by) in zip(corners, corners[1:]):
      pts += [(ax + (bx - ax) * i / 10 + wob(), ay + (by - ay) * i / 10 + wob()) for i in range(10)]
  elif shape == "circle":
    rx, ry = w / 2 * MK["circle_pad"] + 10, h / 2 * MK["circle_pad"] + 10
    pts = [(cx + rx * (1 + 0.03 * i / 60) * math.cos(-2.2 + 6.8 * i / 60) + wob(),
            cy + ry * math.sin(-2.2 + 6.8 * i / 60) + wob()) for i in range(61)]
  elif shape == "scribble":
    for i in range(14):
      pts.append((x0 + (x1 - x0) * (i % 2), y0 + (y1 - y0) * i / 13 + wob()))
  elif shape == "arrow":
    fx, fy = m.get("from", [max(0, m["box"][0] - 240), m["box"][3] + 200])
    fx, fy = fx * sx, (fy - oy) * sx
    tx, ty = x0 - 14, cy
    pts = [(fx + (tx - fx) * i / 20 + 10 * math.sin(i / 20 * math.pi) + wob(), fy + (ty - fy) * i / 20 + wob()) for i in range(21)]
  return pts


def arrow_head(pts):
  """화살표 끝의 채운 삼각형. 굵은 선 끝에서도 방향이 보이게 크게 그린다."""
  (bx, by), (tx, ty) = pts[-4], pts[-1]
  L = math.hypot(tx - bx, ty - by) or 1
  ux, uy = (tx - bx) / L, (ty - by) / L
  hl, hw = MK["head"]["length"], MK["head"]["width"] / 2
  ex, ey = tx + ux * hl * 0.35, ty + uy * hl * 0.35
  return [(ex, ey), (ex - ux * hl - uy * hw, ey - uy * hl + ux * hw), (ex - ux * hl + uy * hw, ey - uy * hl - ux * hw)]


def note_font():
  f = STYLE["note"]
  path = FONT_DIR / f["file"]
  if not path.exists():
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(f["url"], path)
  return ImageFont.truetype(str(path), f["size"])


def draw_note(im, d, m, pts, t):
  """표시를 다 그은 뒤 그 이유를 손글씨로 한 글자씩 쓴다. 화살표는 꼬리 아래, 다른 표시는 상자 오른쪽."""
  q = (t - m["at"] - MK["dur"][m["shape"]]) / STYLE["note"]["dur"]
  if q <= 0:
    return
  txt = m["note"][:max(1, math.ceil(len(m["note"]) * min(1.0, q)))]
  font = note_font()
  w = d.textlength(m["note"], font=font)
  if m["shape"] == "arrow":
    x, y = pts[0][0] - w / 2, pts[0][1] + 14
  else:
    x, y = max(p[0] for p in pts) + 24, sum(p[1] for p in pts) / len(pts) - STYLE["note"]["size"] / 2
  x = min(max(16, x), im.width - w - 16)
  y = min(max(16, y), im.height - STYLE["note"]["size"] - 16)
  bb = d.textbbox((x, y), txt, font=font)
  d.rectangle((bb[0] - 10, bb[1] - 6, bb[2] + 10, bb[3] + 8), fill=hexrgb(PG["paper"]))
  d.text((x, y), txt, fill=hexrgb(MK["color"]), font=font)


def page_at(pg, base_dir, t, idx):
  """시각 t의 페이지 그림(표시가 그어진 만큼)."""
  img = capture_img(pg["src"], base_dir)
  sx, oy = PW / img.width, crop_box(img, pg)[1]
  im = page_base(pg, base_dir).copy()
  d = ImageDraw.Draw(im)
  col, wd = hexrgb(MK["color"]), MK["width"]
  for k, m in enumerate(pg.get("marks", [])):
    q = (t - m["at"]) / MK["dur"][m["shape"]]
    if q <= 0:
      continue
    m = dict(m)
    pts = mark_points(m, sx, oy, f"{MK['seed']}:{idx}:{k}")
    n = max(2, round(len(pts) * ease(q, "out")))
    d.line(pts[:n], fill=col, width=wd, joint="curve")
    for x, y in (pts[0], pts[n - 1]):
      d.ellipse((x - wd / 2, y - wd / 2, x + wd / 2, y + wd / 2), fill=col)
    if m["shape"] == "arrow" and q >= 0.85:
      d.polygon(arrow_head(pts), fill=col)
    if m.get("note"):
      draw_note(im, d, m, pts, t)
  return im


# ---------- 모서리 넘김 ----------
def curl(front, under, e):
  """front를 오른쪽 아래 모서리부터 왼쪽 위로 젖힌다. e는 0~1. 반환: RGBA 그림과 페이지 가운데 기준 오프셋."""
  L = math.hypot(PW, PH)
  n = np.array([PW, PH], np.float32) / L
  if TURN["corner"] == "bottom-left":
    n = np.array([-PW, PH], np.float32) / L
  ends = [cx * n[0] + cy * n[1] for cx in (0, PW) for cy in (0, PH)]
  f = max(ends) * (1 - e) + min(ends) * e
  padx, pady = PW, PH
  cw, chh = PW + 2 * padx, PH + 2 * pady
  yy, xx = np.mgrid[0:chh, 0:cw].astype(np.float32)
  u, v = xx - padx, yy - pady
  d = u * n[0] + v * n[1] - f
  inside = (u >= 0) & (u < PW) & (v >= 0) & (v < PH)
  F = np.asarray(front, np.float32)
  out = np.zeros((chh, cw, 4), np.float32)
  R = TURN["radius"]
  fv = inside & (d < 0)
  ui, vi = np.clip(u, 0, PW - 1).astype(int), np.clip(v, 0, PH - 1).astype(int)
  out[fv, :3] = F[vi[fv], ui[fv]]
  out[fv, 3] = 255
  uv = inside & (d >= 0)
  if under is not None:
    U = np.asarray(under, np.float32)
    shade = 1 - TURN["drop_shade"] * np.exp(-d[uv] / R)
    out[uv, :3] = U[vi[uv], ui[uv]] * shade[:, None]
    out[uv, 3] = 255
  # 젖혀진 날개: 접는 선에 대해 대칭인 원래 자리에서 가져온 뒷면
  su, sv = u - 2 * d * n[0], v - 2 * d * n[1]
  fl = (d < 0) & (su >= 0) & (su < PW) & (sv >= 0) & (sv < PH)
  fade = 1 - min(1.0, max(0.0, (e - (1 - TURN["flap_fade"])) / TURN["flap_fade"]))
  if fl.any() and fade > 0:
    src = F[sv[fl].astype(int), su[fl].astype(int)]
    back = np.array(hexrgb(TURN["back"]), np.float32)
    col = back * (1 - TURN["back_opacity"]) + src * TURN["back_opacity"]
    col *= (1 - TURN["fold_shade"] * np.exp(-np.abs(d[fl]) / R))[:, None]
    a = fade
    out[fl, :3] = out[fl, :3] * (1 - a) * (out[fl, 3:4] / 255) + col * a
    out[fl, 3] = np.maximum(out[fl, 3] * (1 - a), 255 * a)
  im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
  bb = im.getbbox()
  im = im.crop(bb)
  ox = (bb[0] + bb[2]) / 2 - cw / 2
  oy = (bb[1] + bb[3]) / 2 - chh / 2
  return im, (ox, oy)


# ---------- 한 장 ----------
def state(spec, t):
  wins = windows(spec)
  for i, (s, e) in enumerate(wins):
    if t < e or i == len(wins) - 1:
      return i, None
    if t < e + TURN["dur"]:
      return i, (t - e) / TURN["dur"]
  return len(wins) - 1, None


def tilt_at(spec, i, p):
  tl = PG["tilt"]
  a = tl[i % len(tl)]
  if p is None:
    return a
  return a + (tl[(i + 1) % len(tl)] - a) * ease(p)


def frame(spec, base_dir, t):
  sm = STYLE["stop_motion"]
  step = math.floor(t * sm["fps"] + 1e-6)
  t = step / sm["fps"]
  rnd = random.Random(f"jit:{step}")
  i, p = state(spec, t)
  pages = spec["pages"]
  front = page_at(pages[i], base_dir, t, i)
  if p is None:
    layer, off = front.convert("RGBA"), (0.0, 0.0)
  else:
    nxt = page_at(pages[i + 1], base_dir, t, i + 1) if i + 1 < len(pages) else None
    layer, off = curl(front, nxt, ease(p, TURN["ease"]))
  out = backdrop(spec, base_dir).copy()
  z = 1 + STYLE["camera"]["push"] * t / spec["duration"]
  ang = tilt_at(spec, i, p) + rnd.uniform(-sm["jitter_deg"], sm["jitter_deg"])
  jx, jy = rnd.uniform(-sm["jitter_px"], sm["jitter_px"]), rnd.uniform(-sm["jitter_px"], sm["jitter_px"])
  # 아직 남은 장이 있으면 아래에 종이 가장자리를 비친다
  if i + (1 if p is None else 2) < len(pages):
    sheet = Image.new("RGBA", (PW, PH), hexrgb(TURN["back"]) + (255,))
    paste_layer(out, sheet, (8, 10), ang + 1.4, z, jx, jy)
  paste_layer(out, layer, off, ang, z, jx, jy)
  return out


def paste_layer(out, layer, off, ang, z, jx, jy):
  lw, lh = layer.size
  layer = layer.resize((max(1, round(lw * z)), max(1, round(lh * z))), Image.BILINEAR)
  rot = layer.rotate(ang, resample=Image.BICUBIC, expand=True)
  r = math.radians(-ang)
  ox, oy = off[0] * z, off[1] * z
  cx = W / 2 + ox * math.cos(r) - oy * math.sin(r) + jx
  cy = H / 2 + ox * math.sin(r) + oy * math.cos(r) + jy
  x, y = round(cx - rot.width / 2), round(cy - rot.height / 2)
  a = rot.split()[3]
  small = a.resize((max(1, a.width // 4), max(1, a.height // 4))).filter(ImageFilter.GaussianBlur(PG["shadow_blur"] / 4))
  sh = small.resize(a.size).point(lambda v: v * PG["shadow_alpha"])
  dx, dy = PG["shadow_offset"]
  out.paste((0, 0, 0), (x + dx, y + dy), sh)
  out.paste(rot, (x, y), rot)


# ---------- 검사 ----------
def check(spec, base_dir, quiet=False):
  res = []
  ok = lambda name, cond, why="": res.append((name, bool(cond), why))
  intent = spec.get("intent", "")
  ok("의도 한 문장", intent and len(intent) <= CK["intent_max_chars"] and sum(intent.count(c) for c in ".!?") <= 1, intent)
  pages = spec.get("pages", [])
  ok(f"문서 {CK['min_pages']}장 이상", len(pages) >= CK["min_pages"], len(pages))
  ok("마지막 장만 넘기지 않는다", all("turn" in p for p in pages[:-1]) and pages and "turn" not in pages[-1])
  narr = spec.get("narration", "")
  lo, hi = CK["cue_window"]

  def near(name, at, cue):
    ct = cue_time(spec, cue) if cue else None
    if ct is not None and not spec.get("voice"):
      ok(f"{name} 시각이 말에 맞음", ct - lo <= at <= ct + hi, f"{at} vs {ct:.2f}")
  wins = windows(spec) if pages and all("turn" in p for p in pages[:-1]) else []
  for i, pg in enumerate(pages):
    tag = f"{i + 1}장"
    path = base_dir / pg.get("src", "")
    ok(f"{tag} 캡처 파일", pg.get("src") and path.is_file(), pg.get("src"))
    if wins:
      s, e = wins[i]
      ok(f"{tag} 머무는 시간 {CK['min_hold']}~{CK['max_hold']}초", CK["min_hold"] <= e - s <= CK["max_hold"], f"{e - s:.2f}")
    if "turn" in pg:
      ok(f"{tag} 넘김에 cue", pg.get("cue") and pg["cue"] in narr, pg.get("cue"))
      near(f"{tag} 넘김", pg["turn"], pg.get("cue"))
    marks = pg.get("marks", [])
    ok(f"{tag} 표시 {CK['marks_per_page']}개 이하", len(marks) <= CK["marks_per_page"], len(marks))
    img = capture_img(pg["src"], base_dir) if pg.get("src") and path.is_file() else None
    if img:
      ok(f"{tag} 캡처 높이가 페이지 비율 이상", img.height >= round(img.width * PH / PW), f"{img.size}")
    for m in marks:
      if m.get("shape") not in MK["dur"] or len(m.get("box", [])) != 4 or not isinstance(m.get("at"), (int, float)):
        ok(f"{tag} 표시 키(shape·box·at)", False, m)
        continue
      x0, y0, x1, y1 = m["box"]
      ok(f"{tag} {m['shape']} cue", m.get("cue") and m["cue"] in narr, m.get("cue"))
      near(f"{tag} {m['shape']}", m["at"], m.get("cue"))
      if m.get("note"):
        nt = m["note"]
        miss = [w for w in re.findall(r"[가-힣]+", nt) if (w[:-1] if len(w) > 1 else w) not in narr]
        miss += [w for w in re.findall(r"[A-Za-z0-9_]+", nt) if w not in narr]
        ok(f"{tag} 이유 글 {CK['note_max']}자 이하, 대본 낱말", len(nt) <= CK["note_max"] and not miss, f"{nt} {miss}")
        if wins:
          ok(f"{tag} 이유 글이 넘기기 전에 다 쓰임", m["at"] + MK["dur"][m["shape"]] + STYLE["note"]["dur"] <= wins[i][1], m["at"])
      ok(f"{tag} {m['shape']} 크기", x1 - x0 >= CK["min_box"] and y1 - y0 >= CK["min_box"] / 2, m["box"])
      if img:
        cx0, cy0, cx1, cy1 = crop_box(img, pg)
        ok(f"{tag} {m['shape']} 페이지 안", cx0 <= x0 and x1 <= cx1 and cy0 <= y0 and y1 <= cy1, f"{m['box']} / {cy0}~{cy1}")
      if wins:
        s, e = wins[i]
        ok(f"{tag} {m['shape']} 보이는 동안 다 그어짐", s <= m["at"] and m["at"] + MK["dur"][m["shape"]] <= e, m["at"])
  if wins:
    ok("넘김이 겹치지 않는다", all(wins[i][1] + TURN["dur"] <= wins[i + 1][1] for i in range(len(wins) - 1)))
  need = len(narr) / CK["read_cps"] + CK["tail_min"]
  ok("길이가 대본보다 길다", spec.get("duration", 0) >= need, f"{spec.get('duration')} >= {need:.2f}")
  n = sum(1 for _, c, _ in res if c)
  if not quiet:
    for name, c, why in res:
      if not c:
        print(f"FAIL {name}  ({why})")
    print(f"score {n}/{len(res)} = {round(100 * n / len(res))}%")
  return n == len(res)


# ---------- 출력 ----------
def sketch_times(spec):
  wins = windows(spec)
  first_end = max([m["at"] + MK["dur"][m["shape"]] for m in spec["pages"][0].get("marks", [])] or [wins[0][0] + 1])
  last_end = max([m["at"] + MK["dur"][m["shape"]] for m in spec["pages"][-1].get("marks", [])] or [wins[-1][0] + 1])
  return [first_end + 0.2, wins[0][1] + TURN["dur"] * 0.55, last_end + 0.2, spec["duration"] - 0.05]


def sketch(spec, base_dir, out):
  ts = spec.get("sketch") or sketch_times(spec)
  sw, sh = 960, 540
  sheet = Image.new("RGB", (sw * 2, sh * 2 + 60), (240, 238, 232))
  d = ImageDraw.Draw(sheet)
  font = ImageFont.load_default(28)
  for k, t in enumerate(ts):
    im = frame(spec, base_dir, t).resize((sw, sh), Image.LANCZOS)
    x, y = (k % 2) * sw, (k // 2) * (sh + 30)
    sheet.paste(im, (x, y))
    d.text((x + 12, y + sh + 2), f"{k + 1} · {t:.1f}s", fill=(20, 20, 20), font=font)
  out.parent.mkdir(parents=True, exist_ok=True)
  sheet.save(out)
  print(out)


def render(spec, base_dir, out):
  out.parent.mkdir(parents=True, exist_ok=True)
  p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
  last_step, buf = None, None
  for k in range(round(spec["duration"] * FPS)):
    t = k / FPS
    step = math.floor(t * STYLE["stop_motion"]["fps"] + 1e-6)
    if step != last_step:
      buf, last_step = frame(spec, base_dir, t).tobytes(), step
    p.stdin.write(buf)
  p.stdin.close()
  if p.wait():
    sys.exit("ffmpeg 실패")
  print(out)


def capture(url, out, width=1280, height=2400):
  names = ["google-chrome", "chromium", "chromium-browser", "chrome", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
  exe = next((shutil.which(n) or (n if os.path.isfile(n) else None) for n in names if shutil.which(n) or os.path.isfile(n)), None)
  if not exe:
    sys.exit("Chrome/Chromium이 없다. 브라우저로 문서를 열고 폭 1280px 전체 페이지 캡처를 직접 저장한다")
  out.parent.mkdir(parents=True, exist_ok=True)
  subprocess.run([exe, "--headless=new", "--hide-scrollbars", "--disable-gpu", f"--window-size={width},{height}",
                  f"--screenshot={out.resolve()}", url], check=True, capture_output=True)
  print(out)


def grid(src, out):
  im = Image.open(src).convert("RGB")
  d = ImageDraw.Draw(im)
  font = ImageFont.load_default(22)
  for x in range(0, im.width, 100):
    d.line((x, 0, x, im.height), fill=(220, 40, 60) if x % 500 == 0 else (240, 150, 160), width=2 if x % 500 == 0 else 1)
    d.text((x + 3, 3), str(x), fill=(200, 20, 40), font=font)
  for y in range(0, im.height, 100):
    d.line((0, y, im.width, y), fill=(220, 40, 60) if y % 500 == 0 else (240, 150, 160), width=2 if y % 500 == 0 else 1)
    d.text((3, y + 3), str(y), fill=(200, 20, 40), font=font)
  im.save(out)
  print(out)


def times(spec):
  for i, pg in enumerate(spec["pages"]):
    for what, cue in [("넘김", pg.get("cue"))] + [(m["shape"], m.get("cue")) for m in pg.get("marks", [])]:
      if cue:
        t = cue_time(spec, cue)
        print(f"{i + 1}장 {what:9} {cue!r:24} {'없음' if t is None else f'{t:.2f}s'}")


def selftest():
  tmp = Path(tempfile.mkdtemp())
  for k in range(3):
    im = Image.new("RGB", (1280, 2000), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1280, 90), fill=(35, 47, 62))
    d.rectangle((60, 150, 60 + 300 + 100 * k, 200), fill=(20, 20, 20))
    for r in range(30):
      d.rectangle((60, 260 + r * 48, 1220 - (r * 37 % 300), 276 + r * 48), fill=(120, 120, 120))
    im.save(tmp / f"p{k}.png")
  spec = {"id": "selftest", "duration": 15.0, "intent": "세 문서가 같은 제한을 말한다",
          "narration": "첫 번째 공식문서는 요청 한도를 초당 백 건이라고 적어 둡니다. 두 번째 문서도 같은 값을 그대로 적고 있습니다. 세 번째 문서는 예외 조건을 따로 적어 두고 있습니다.",
          "pages": [
            {"src": "p0.png", "y": 0, "cue": "두 번째 문서도", "marks": [{"shape": "underline", "box": [60, 150, 360, 200], "cue": "요청 한도를"}]},
            {"src": "p1.png", "y": 100, "cue": "세 번째 문서는", "marks": [{"shape": "circle", "box": [60, 160, 460, 200], "cue": "같은 값을"}]},
            {"src": "p2.png", "y": 0, "marks": [{"shape": "box", "box": [60, 150, 560, 200], "cue": "예외 조건을"}, {"shape": "arrow", "box": [60, 404, 900, 420], "cue": "따로", "note": "예외 조건"}]}]}
  for pg in spec["pages"]:
    if pg is not spec["pages"][-1]:
      pg["turn"] = round(cue_time(spec, pg["cue"]) - 0.6, 2)
    for m in pg["marks"]:
      m["at"] = round(cue_time(spec, m["cue"]) - 0.2, 2)
  assert check(spec, tmp, quiet=True), "selftest spec이 검사를 통과해야 한다"
  a, b = np.asarray(frame(spec, tmp, 1.30)), np.asarray(frame(spec, tmp, 1.30 + 1 / FPS))
  assert (a == b).all(), "초당 8장: 같은 칸의 두 프레임은 같아야 한다"
  t0 = spec["pages"][0]["turn"]
  still, mid = np.asarray(frame(spec, tmp, t0 - 0.3), np.float32), np.asarray(frame(spec, tmp, t0 + 0.6), np.float32)
  assert np.abs(still - mid).mean() > 3, "넘기는 중 화면이 달라야 한다"
  bad = json.loads(json.dumps(spec))
  bad["pages"][0]["marks"][0]["at"] = t0 - 0.2
  assert not check(bad, tmp, quiet=True), "넘기기 직전에 그어지는 표시는 실패해야 한다"
  print("selftest ok")


def main():
  if len(sys.argv) < 2:
    sys.exit(__doc__)
  cmd, args = sys.argv[1], sys.argv[2:]
  if cmd == "selftest":
    return selftest()
  if cmd == "capture":
    return capture(args[0], Path(args[1]), *(int(a) for a in args[2:4]))
  if cmd == "grid":
    return grid(Path(args[0]), Path(args[1]))
  path = Path(args[0])
  spec, base = json.loads(path.read_text()), path.parent
  if cmd == "check":
    sys.exit(0 if check(spec, base) else 1)
  if cmd == "times":
    return times(spec)
  if cmd == "sketch":
    return sketch(spec, base, Path(args[1]))
  if cmd == "render":
    return render(spec, base, Path(args[1]))
  sys.exit(__doc__)


if __name__ == "__main__":
  main()
