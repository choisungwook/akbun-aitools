"""newsprint: 공식문서 캡처의 인용 문단을 신문 기사 조각처럼 바꿔 깊이가 있는 지면에 놓고 형광펜으로 가리키는 장면을 만든다.

uv run --no-project --python 3.12 --with pillow --with numpy python scripts/newsprint.py capture <url> out/doc.png [폭] [높이]
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/newsprint.py grid    out/doc.png out/doc-grid.png   # 기사 상자·표시 위치를 고를 좌표 격자
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/newsprint.py check   scene.json
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/newsprint.py times   scene.json   # cue 낱말의 예상 시각
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/newsprint.py sketch  scene.json out/sketch.png
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/newsprint.py render  scene.json out/scene.mp4
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/newsprint.py selftest

색·크기·움직임 값은 references/style.json 하나에서 읽는다. 캡처·좌표 격자·말 시각·손그림 선 좌표는 같은 plugin의 docflip 스크립트가 원천이다.
"""
import json, math, random, subprocess, sys, tempfile, zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "akbun-edit-docflip" / "scripts"))
import docflip as df  # noqa: E402

STYLE = json.loads((HERE.parent / "references" / "style.json").read_text())
W, H = STYLE["canvas"]["width"], STYLE["canvas"]["height"]
FPS, MFPS = STYLE["canvas"]["fps"], STYLE["motion"]["fps"]
PA, INK, CAM, RV, MK, DOF, FX, MT, CK = (STYLE[k] for k in ("paper", "ink", "camera", "reveal", "marks", "dof", "fx", "match", "checks"))
F = CAM["focal"]
MOVES = {"pull", "push", "jump"}
ease = df.ease
rgb = df.hexrgb


def mark_dur(m):
  return MK["highlight"]["dur"] if m["shape"] == "highlight" else MK["pen"]["dur"].get(m["shape"], 0.6)


cue_time = df.cue_time


def seed(*parts):
  return zlib.crc32(":".join(map(str, parts)).encode())


# ---------- 카메라 ----------
def clip_geom(c):
  """기사 조각의 화면 기준 배치: 가운데 (x, y), 폭 w(첫 카메라에서 보이는 크기), 캡처 1px당 화면 px k."""
  x0, y0, x1, y1 = c["box"]
  return c.get("x", 0), c.get("y", 0), c["w"], c["w"] / (x1 - x0)


def mark_center(c, m):
  x, y, w, k = clip_geom(c)
  bx0, by0, bx1, by1 = c["box"]
  mx0, my0, mx1, my1 = m["box"]
  return x + ((mx0 + mx1) / 2 - (bx0 + bx1) / 2) * k, y + ((my0 + my1) / 2 - (by0 + by1) / 2) * k


def target(spec, mv):
  """이동의 목표 (cx, cy, zoom). focus는 기사 id(첫 표시가 있으면 그 문장)를 가운데에 둔다."""
  if "focus" in mv:
    c = next(c for c in spec["clips"] if c["id"] == mv["focus"])
    m = (c.get("marks") or [None])[0]
    px, py = mark_center(c, m) if m else (c.get("x", 0), c.get("y", 0))
    zc = c.get("z", 0)
    return px * (F + zc) / F, py * (F + zc) / F, mv.get("zoom", 1.0)
  return mv.get("x", 0), mv.get("y", 0), mv.get("zoom", 1.0)


def camera(spec, t):
  """시각 t의 (cx, cy, zoom). zoom은 z=0 지면이 첫 화면보다 몇 배로 보이는지."""
  st = [0.0, 0.0, 1.0]
  for mv in sorted(spec.get("moves", []), key=lambda m: m["at"]):
    if mv["kind"] == "pull":
      z0 = mv.get("from", CAM["pull_from"])
      p = ease((t - mv["at"]) / mv.get("dur", 1.0), "out") if t >= mv["at"] else 0.0
      st = [st[0], st[1], z0 + (1.0 - z0) * p]
      continue
    if t < mv["at"]:
      break
    goal = target(spec, mv)
    if mv["kind"] == "jump":
      st = list(goal)
    else:
      p = ease((t - mv["at"]) / mv.get("dur", CAM["push_dur"]))
      st = [a + (b - a) * p for a, b in zip(st, goal)]
  st[2] *= 1 - CAM["drift"] * t / spec["duration"]
  return st


def project(cam, xa, ya, z):
  """화면 기준 좌표(첫 카메라에서 본 자리)와 깊이 z를 지금 화면 좌표와 배율로."""
  cx, cy, zoom = cam
  back = F / zoom - F
  s = F / (F + z + back)
  return W / 2 + (xa * (F + z) / F - cx) * s, H / 2 + (ya * (F + z) / F - cy) * s, (F + z) / F * s


# ---------- 소재 ----------
_cache = {}


def noise(shape, scale, seed):
  rng = np.random.default_rng(seed)
  small = rng.random((max(2, shape[0] // scale), max(2, shape[1] // scale))).astype(np.float32)
  im = Image.fromarray((small * 255).astype(np.uint8)).resize((shape[1], shape[0]), Image.BILINEAR)
  return np.asarray(im.filter(ImageFilter.GaussianBlur(scale * 0.5)), np.float32) / 255


def paper():
  if "paper" not in _cache:
    pw, ph = PA["size"]
    rng = np.random.default_rng(1)
    a = np.ones((ph, pw, 3), np.float32) * np.array(rgb(PA["color"]), np.float32)
    a += (noise((ph, pw), 90, 2) - 0.5)[..., None] * PA["blotch"] * 2
    a += rng.normal(0, PA["fiber"], (ph, pw, 1))
    rule = np.array(rgb(PA["rule"]), np.float32)
    for k in range(1, PA["columns"]):
      x = round(pw * k / PA["columns"])
      a[:, x - 1:x + 1] = a[:, x - 1:x + 1] * 0.5 + rule * 0.5
    _cache["paper"] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
  return _cache["paper"]


def ink_layer(c, base_dir, img=None):
  """캡처의 기사 상자를 흑백·대비·흰색 빼기로 잉크만 남긴 RGBA(첫 화면 폭 × res)."""
  key = ("ink", c["src"], tuple(c["box"]), c["w"])
  if key not in _cache:
    img = (img or df.capture_img(c["src"], base_dir)).convert("L")
    x0, y0, x1, y1 = c["box"]
    pad = INK["pad"]
    crop = img.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
    k = c["w"] * INK["res"] / (x1 - x0)
    crop = crop.resize((round(crop.width * k), round(crop.height * k)), Image.LANCZOS)
    v = np.asarray(crop, np.float32)
    lo, hi = INK["levels"]
    alpha = 1 - np.clip((v - lo) / (hi - lo), 0, 1)
    alpha = np.asarray(Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(INK["spread"])), np.float32) / 255
    alpha *= 1 - INK["grain"] * noise(alpha.shape, 3, seed(str(c["src"])))
    out = np.zeros(alpha.shape + (4,), np.float32)
    out[..., :3] = rgb(INK["color"])
    out[..., 3] = np.clip(alpha * 1.15, 0, 1) * 255
    _cache[key] = (Image.fromarray(out.astype(np.uint8), "RGBA"), k, pad)
  return _cache[key]


def reveal_matte(size, kind, p, seed):
  """찢어지듯(tear) 또는 잉크가 번지듯(ink) 드러나는 정도 p(0~1)의 알파."""
  w, h = size
  gx = np.linspace(0, 1, w, dtype=np.float32)[None, :].repeat(h, 0)
  j = RV["jag"]
  if kind == "tear":
    rnd = np.random.default_rng(seed)
    walk = np.cumsum(rnd.normal(0, 1, h)).astype(np.float32)
    walk = (walk - walk.min()) / (np.ptp(walk) or 1) - 0.5
    field = gx + walk[:, None] * j * 2
    edge = p * (1 + 2 * j) - j
  else:
    field = 0.55 * noise((h, w), 40, seed) + 0.45 * gx
    edge = p
  return np.clip((edge - field) * 60 + 0.5, 0, 1)


def highlight(size, box, q, seed):
  """형광펜 띠. 위아래 가장자리를 흔들고, 왼쪽부터 q만큼 칠한다."""
  w, h = size
  x0, y0, x1, y1 = box
  rnd = np.random.default_rng(seed)
  xs = np.arange(w)
  r = MK["highlight"]["rough"]
  top = y0 + np.interp(xs, np.linspace(0, w, 12), rnd.normal(0, r, 12))
  bot = y1 + np.interp(xs, np.linspace(0, w, 12), rnd.normal(0, r, 12))
  yy = np.arange(h)[:, None]
  end = x0 + (x1 - x0) * ease(q, "out")
  m = (yy >= top[None, :]) & (yy <= bot[None, :]) & (xs[None, :] >= x0) & (xs[None, :] <= end + (yy - y0) * 0.15)
  return m.astype(np.float32)


def clip_at(c, base_dir, t, idx):
  """시각 t의 기사 조각 RGBA: 형광펜(잉크 아래) → 잉크 → 빨간 펜 → 드러남 알파."""
  ink, k, pad = ink_layer(c, base_dir)
  w, h = ink.size
  bx0, by0 = c["box"][0] - pad, c["box"][1] - pad
  out = np.zeros((h, w, 4), np.float32)
  for n, m in enumerate(c.get("marks", [])):
    if m["shape"] != "highlight" or t < m["at"]:
      continue
    hp = MK["highlight"]["pad"] * k
    box = [(m["box"][0] - bx0) * k - hp, (m["box"][1] - by0) * k - hp, (m["box"][2] - bx0) * k + hp, (m["box"][3] - by0) * k + hp]
    a = highlight((w, h), box, (t - m["at"]) / mark_dur(m), seed(MK["seed"], idx, n)) * MK["highlight"]["opacity"]
    out[..., :3] = out[..., :3] * (1 - a[..., None]) + np.array(rgb(MK["highlight"]["color"]), np.float32) * a[..., None]
    out[..., 3] = np.maximum(out[..., 3], a * 255)
  I = np.asarray(ink, np.float32)
  ia = I[..., 3:4] / 255
  out[..., :3] = out[..., :3] * (1 - ia) + I[..., :3] * ia
  out[..., 3] = np.maximum(out[..., 3], I[..., 3])
  im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
  d = ImageDraw.Draw(im)
  col, wd = rgb(MK["pen"]["color"]), max(2, round(MK["pen"]["width"] * INK["res"]))
  for n, m in enumerate(c.get("marks", [])):
    q = (t - m["at"]) / mark_dur(m)
    if m["shape"] == "highlight" or q <= 0:
      continue
    loc = dict(m, box=[m["box"][0] - bx0, m["box"][1] - by0, m["box"][2] - bx0, m["box"][3] - by0])
    pts = df.mark_points(loc, k, 0, f"{MK['seed']}:{idx}:{n}")
    cnt = max(2, round(len(pts) * ease(q, "out")))
    d.line(pts[:cnt], fill=col + (255,), width=wd, joint="curve")
  p = (t - c.get("at", 0)) / RV["dur"][c.get("reveal", "tear")]
  if p < 1:
    a = np.asarray(im, np.float32)
    a[..., 3] *= reveal_matte((w, h), c.get("reveal", "tear"), max(0.0, p), RV["seed"] + idx)
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
  return im


def smudge():
  if "smudge" not in _cache:
    n = noise((H + 80, W + 80), 160, 7) * 0.6 + noise((H + 80, W + 80), 25, 8) * 0.4
    _cache["smudge"] = 1 - FX["smudge"]["opacity"] * np.clip((n - 0.45) * 3, 0, 1)
  return _cache["smudge"]


def barrel_map():
  if "barrel" not in _cache:
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (W / 2)
    r2 = nx * nx + ny * ny
    f = 1 - FX["barrel"] * r2 / (1 + FX["barrel"])
    sx = np.clip(W / 2 + nx * f * (W / 2), 0, W - 1).astype(np.int32)
    sy = np.clip(H / 2 + ny * f * (W / 2), 0, H - 1).astype(np.int32)
    r = np.hypot(xx - W / 2, yy - H / 2) / math.hypot(W / 2, H / 2)
    _cache["barrel"] = (sy, sx, (1 - FX["vignette"] * np.clip(r - 0.3, 0, 1) ** 1.5)[..., None])
  return _cache["barrel"]


def grain(step):
  g = FX["grain"]
  k = step % g["frames"]
  if ("grain", k) not in _cache:
    _cache[("grain", k)] = np.random.default_rng(100 + k).normal(0, g["amount"], (H, W, 1)).astype(np.float32)
  return _cache[("grain", k)]


# ---------- 한 장 ----------
def flashes(spec):
  out = [mv["at"] for mv in spec.get("moves", []) if mv["kind"] == "jump"]
  out += [c["at"] for c in spec["clips"] if c.get("flash")]
  return sorted(out)


def focus_z(spec, t):
  for mv in sorted(spec.get("moves", []), key=lambda m: m["at"], reverse=True):
    if "focus" in mv and t >= mv["at"]:
      return next(c for c in spec["clips"] if c["id"] == mv["focus"]).get("z", 0)
  return 0


def match_beat(spec):
  """매치컷 구간 (시작, 끝, 컷 목록). 없으면 None."""
  m = spec.get("match")
  if not m:
    return None
  cuts = m["cuts"] * m.get("loop", 1)
  return m["at"], m["at"] + len(cuts) * m.get("hold", MT["hold"]), cuts


def match_scale(cut):
  return MT["word_h"] / (cut["word"][3] - cut["word"][1])


def match_frame(spec, base_dir, t):
  """여러 문서의 같은 낱말을 화면의 같은 자리(왼쪽 1/3 선, 같은 글자 높이)에 맞춰 끊어 보여 준다. 형광펜은 컷이 바뀌어도 남는다."""
  at, end, cuts = match_beat(spec)
  hold = spec["match"].get("hold", MT["hold"])
  cut = cuts[min(len(cuts) - 1, int((t - at) / hold))]
  key = ("match", cut["src"], tuple(cut["word"]))
  if key not in _cache:
    s = match_scale(cut)
    x0, y0, x1, y1 = cut["word"]
    lx = W * MT["left"]
    box = [round(x0 - lx / s), round((y0 + y1) / 2 - H / 2 / s), round(x0 + (W - lx) / s), round((y0 + y1) / 2 + H / 2 / s)]
    img = df.capture_img(cut["src"], base_dir)
    canvas = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), (255, 255, 255))
    canvas.paste(img, (-box[0], -box[1]))
    tmp = {"src": cut["src"], "box": [0, 0, canvas.width, canvas.height], "w": W}
    _cache[key] = ink_layer(dict(tmp, src=("img", cut["src"], tuple(cut["word"]))), base_dir, canvas)[0].resize((W, H), Image.LANCZOS)
  out = paper().crop((0, 0, W, H)).copy()
  a = np.asarray(out, np.float32)
  hp = MT["hl_pad"]
  wmax = max((c["word"][2] - c["word"][0]) * match_scale(c) for c in spec["match"]["cuts"])
  q = (t - at) / MT["hl_dur"]
  band = highlight((W, H), [W * MT["left"] - hp, H / 2 - MT["word_h"] / 2 - hp, W * MT["left"] + wmax + hp, H / 2 + MT["word_h"] / 2 + hp], min(1.0, q), 3)
  band *= MK["highlight"]["opacity"]
  hl = np.array(rgb(MK["highlight"]["color"]), np.float32) / 255
  a = a * (1 - band[..., None]) + a * hl * band[..., None]
  I = np.asarray(_cache[key], np.float32)
  ia = I[..., 3:4] / 255
  a = a * (1 - ia) + I[..., :3] * ia
  out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
  blur = out.filter(ImageFilter.GaussianBlur(MT["blur"]))
  yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
  cx, cy = W * MT["left"] + wmax / 2, H / 2
  r = np.hypot((xx - cx) / (wmax / 2 + MT["feather"]), (yy - cy) / (MT["word_h"] / 2 + MT["feather"]))
  m = np.clip(r - 1, 0, 1)[..., None]
  a = np.asarray(out, np.float32) * (1 - m) + np.asarray(blur, np.float32) * m
  rnd = random.Random(f"wig:{math.floor(t * 2)}")
  return Image.fromarray(np.clip(np.roll(a, (round(rnd.uniform(-1, 1) * MT["wiggle"]), round(rnd.uniform(-1, 1) * MT["wiggle"])), (0, 1)), 0, 255).astype(np.uint8))


def frame(spec, base_dir, t):
  step = math.floor(t * MFPS + 1e-6)
  t = step / MFPS
  cam = camera(spec, t)
  mb = match_beat(spec)
  if mb and mb[0] <= t < mb[1]:
    return finish(spec, match_frame(spec, base_dir, t), t, step, cam)
  pw, ph = paper().size
  px, py, ps = project(cam, 0, 0, PA["far_z"])
  bg = paper().resize((max(1, round(pw * ps * 1.0)), max(1, round(ph * ps))), Image.BILINEAR)
  out = Image.new("RGB", (W, H))
  out.paste(bg, (round(px - bg.width / 2), round(py - bg.height / 2)))
  fz = focus_z(spec, t)
  order = sorted(range(len(spec["clips"])), key=lambda i: -spec["clips"][i].get("z", 0))
  for i in order:
    c = spec["clips"][i]
    if t < c.get("at", 0):
      continue
    layer = clip_at(c, base_dir, t, i)
    x, y, w, k = clip_geom(c)
    sx, sy, s = project(cam, x, y, c.get("z", 0))
    scale = s / INK["res"]
    lw, lh = max(1, round(layer.width * scale)), max(1, round(layer.height * scale))
    if lw > 4 * W:
      continue
    layer = layer.resize((lw, lh), Image.BILINEAR)
    blur = min(DOF["max"], DOF["per_z"] * abs(c.get("z", 0) - fz))
    if blur > 0.3:
      layer = layer.filter(ImageFilter.GaussianBlur(blur))
    if c.get("rot"):
      layer = layer.rotate(c["rot"], resample=Image.BICUBIC, expand=True)
    out.paste(layer, (round(sx - layer.width / 2), round(sy - layer.height / 2)), layer)
  return finish(spec, out, t, step, cam)


def finish(spec, out, t, step, cam):
  """공통 마감: 플래시 직전 초점 숨쉬기, 플래시, 깜빡임, 얼룩, 결, 렌즈 휨과 가장자리 어둠."""
  for tf in flashes(spec):
    lead = FX["breath"]["lead"]
    if tf - lead <= t < tf:
      r = FX["breath"]["radius"] * math.sin(math.pi * (t - tf + lead) / lead)
      out = out.filter(ImageFilter.GaussianBlur(r))
  a = np.asarray(out, np.float32)
  for tf in flashes(spec):
    fl = FX["flash"]
    e = (t - tf + fl["rise"]) / fl["rise"] if t < tf else 1 - (t - tf) / fl["fall"]
    if 0 < e <= 1:
      a = a * (1 + (fl["gain"] - 1) * e) + 40 * e
  rnd = random.Random(f"fl:{math.floor(t * FX['flicker']['fps'])}")
  a *= 1 + FX["flicker"]["amp"] * rnd.uniform(-1, 1)
  wg = FX["smudge"]["wiggle"]
  ox, oy = 40 + round(rnd.uniform(-wg, wg) - cam[0] * 0.02) % 40, 40 + round(rnd.uniform(-wg, wg) - cam[1] * 0.02) % 40
  a *= smudge()[oy:oy + H, ox:ox + W, None]
  a += grain(step)
  sy_, sx_, vig = barrel_map()
  a = a[sy_, sx_] * vig
  return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---------- 검사 ----------
def screen_box(spec, c, box, t):
  """캡처 픽셀 상자가 시각 t에 화면에서 차지하는 (x0, y0, x1, y1)."""
  cam = camera(spec, t)
  x, y, w, k = clip_geom(c)
  bx0, by0, bx1, by1 = c["box"]
  pts = []
  for qx, qy in ((box[0], box[1]), (box[2], box[3])):
    xa, ya = x + (qx - (bx0 + bx1) / 2) * k, y + (qy - (by0 + by1) / 2) * k
    sx, sy, _ = project(cam, xa, ya, c.get("z", 0))
    pts.append((sx, sy))
  return pts[0][0], pts[0][1], pts[1][0], pts[1][1]


def check(spec, base_dir, quiet=False):
  res = []
  ok = lambda name, cond, why="": res.append((name, bool(cond), why))
  intent = spec.get("intent", "")
  ok("의도 한 문장", intent and len(intent) <= CK["intent_max_chars"] and sum(intent.count(c) for c in ".!?") <= 1, intent)
  clips = spec.get("clips", [])
  narr = spec.get("narration", "")
  lo, hi = CK["cue_window"]
  dur = spec.get("duration", 0)

  def near(name, at, cue):
    ct = cue_time(spec, cue) if cue else None
    if ct is not None and not spec.get("voice"):
      ok(f"{name} 시각이 말에 맞음", ct - lo <= at <= ct + hi, f"{at} vs {ct:.2f}")
  ok("기사 조각 1개 이상, 주인공 1개 이상", clips and any(c.get("main") for c in clips))
  ids = [c.get("id") for c in clips]
  ok("기사 id가 겹치지 않음", len(ids) == len(set(ids)) and all(ids), ids)
  events = []
  for i, c in enumerate(clips):
    tag = c.get("id", f"{i + 1}번")
    path = base_dir / c.get("src", "")
    if not (c.get("src") and path.is_file() and len(c.get("box", [])) == 4 and c.get("w")):
      ok(f"{tag} 캡처·box·w", False, c)
      continue
    img = df.capture_img(c["src"], base_dir)
    x0, y0, x1, y1 = c["box"]
    ok(f"{tag} 기사 상자가 캡처 안", 0 <= x0 < x1 <= img.width and 0 <= y0 < y1 <= img.height, f"{c['box']} / {img.size}")
    at = c.get("at", 0)
    if at > 0.5:
      ok(f"{tag} 드러남에 cue", c.get("cue") and c["cue"] in narr, c.get("cue"))
      near(f"{tag} 드러남", at, c.get("cue"))
    events.append(at)
    marks = c.get("marks", [])
    ok(f"{tag} 표시 {CK['marks_per_clip']}개 이하", len(marks) <= CK["marks_per_clip"], len(marks))
    if marks:
      ok(f"{tag} 표시는 초점이 맞는 주인공 기사에만", c.get("main") and c.get("z", 0) == 0, c.get("z"))
    for m in marks:
      if m.get("shape") not in ("highlight", "underline", "circle") or len(m.get("box", [])) != 4 or not isinstance(m.get("at"), (int, float)):
        ok(f"{tag} 표시 키(shape·box·at)", False, m)
        continue
      mx0, my0, mx1, my1 = m["box"]
      sh = m["shape"]
      ok(f"{tag} {sh} 상자가 기사 안", x0 <= mx0 and mx1 <= x1 and y0 <= my0 and my1 <= y1, m["box"])
      ok(f"{tag} {sh} 크기", mx1 - mx0 >= CK["min_box"] and my1 - my0 >= CK["min_box"] / 2, m["box"])
      ok(f"{tag} {sh} cue", m.get("cue") and m["cue"] in narr, m.get("cue"))
      near(f"{tag} {sh}", m["at"], m.get("cue"))
      ok(f"{tag} {sh}는 기사가 다 드러난 뒤", m["at"] >= at + RV["dur"][c.get("reveal", "tear")], m["at"])
      te = m["at"] + mark_dur(m)
      ok(f"{tag} {sh}가 장면 안에서 끝남", te <= dur, te)
      sb = screen_box(spec, c, m["box"], min(te, dur))
      ok(f"{tag} {sh} 글자 높이 {CK['min_text_px']}px 이상", sb[3] - sb[1] >= CK["min_text_px"], f"{sb[3] - sb[1]:.0f}px")
      cb = screen_box(spec, c, c["box"], min(te, dur))
      area = (cb[2] - cb[0]) * (cb[3] - cb[1])
      vis = max(0, min(cb[2], W) - max(cb[0], 0)) * max(0, min(cb[3], H) - max(cb[1], 0))
      inside = 0 <= sb[0] and sb[2] <= W and 0 <= sb[1] and sb[3] <= H
      ok(f"{tag} {sh} 그을 때 기사 {round(CK['onscreen'] * 100)}%·문장 전부 화면 안", inside and vis >= CK["onscreen"] * area, f"{vis / (area or 1):.2f}")
      events.append(m["at"])
  moves = spec.get("moves", [])
  for mv in moves:
    ok(f"{mv.get('kind')} 이동 종류", mv.get("kind") in MOVES, mv)
    if "focus" in mv:
      ok(f"{mv.get('kind')} focus 기사", mv["focus"] in ids, mv["focus"])
    if mv.get("cue"):
      near(f"{mv['kind']} 이동", mv["at"], mv["cue"])
    events.append(mv.get("at", 0))
  if moves:
    ok("화면 이동·확대는 인터뷰에서 승인받음(camera_ok)", spec.get("camera_ok") is True)
  mt = spec.get("match")
  if mt:
    cuts = mt.get("cuts", [])
    ok(f"매치컷 문서 {MT['min_cuts']}~{MT['max_cuts']}개", MT["min_cuts"] <= len(cuts) <= MT["max_cuts"], len(cuts))
    ok("매치컷 cue", mt.get("cue") and mt["cue"] in narr, mt.get("cue"))
    near("매치컷", mt.get("at", 0), mt.get("cue"))
    for k, cut in enumerate(cuts):
      p = base_dir / cut.get("src", "")
      if not (cut.get("src") and p.is_file() and len(cut.get("word", [])) == 4):
        ok(f"매치컷 {k + 1} 캡처·word", False, cut)
        continue
      img = df.capture_img(cut["src"], base_dir)
      x0, y0, x1, y1 = cut["word"]
      ok(f"매치컷 {k + 1} 낱말 상자가 캡처 안", 0 <= x0 < x1 <= img.width and 0 <= y0 < y1 <= img.height, cut["word"])
      ok(f"매치컷 {k + 1} 확대 {MT['max_upscale']}배 이하(넘으면 고배율로 다시 캡처)", y1 > y0 and match_scale(cut) <= MT["max_upscale"], f"{match_scale(cut):.2f}" if y1 > y0 else "")
    mb = match_beat(spec)
    if mb:
      ok("매치컷이 장면 안에서 끝남", mb[1] <= dur, f"{mb[1]:.2f}")
      events += [mb[0] + i * mt.get("hold", MT["hold"]) for i in range(len(mb[2]))]
      for c in clips:
        for m in c.get("marks", []):
          ok(f"{c.get('id')} {m.get('shape')}가 매치컷과 겹치지 않음", not (mb[0] - mark_dur(m) < m.get("at", 0) < mb[1]), m.get("at"))
  fl = flashes(spec) if all(c.get("id") for c in clips) else []
  ok(f"플래시는 {CK['flash_every']:.0f}초에 한 번까지", len(fl) <= max(1, dur / CK["flash_every"]), len(fl))
  ev = sorted([0.0] + [e for e in events if e >= 0] + [dur])
  gap = max(b - a for a, b in zip(ev, ev[1:])) if len(ev) > 1 else dur
  ok(f"움직임 공백 {CK['max_gap']}초 이하(처음부터 끝까지 무언가 드러남)", gap <= CK["max_gap"], f"{gap:.2f}")
  need = len(narr) / CK["read_cps"] + CK["tail_min"]
  ok("길이가 대본보다 길다", dur >= need, f"{dur} >= {need:.2f}")
  n = sum(1 for _, c, _ in res if c)
  if not quiet:
    for name, c, why in res:
      if not c:
        print(f"FAIL {name}  ({why})")
    print(f"score {n}/{len(res)} = {round(100 * n / len(res))}%")
  return n == len(res)


# ---------- 출력 ----------
def sketch_times(spec):
  ends = sorted(m["at"] + mark_dur(m) for c in spec["clips"] for m in c.get("marks", []))
  first = ends[0] + 0.2 if ends else 1.0
  last = ends[-1] + 0.2 if ends else spec["duration"] / 2
  return [min(0.4, spec["duration"]), first, last, spec["duration"] - 0.05]


def sketch(spec, base_dir, out):
  ts = spec.get("sketch") or sketch_times(spec)
  sw, sh = 960, 540
  sheet = Image.new("RGB", (sw * 2, sh * 2 + 60), (240, 238, 232))
  d = ImageDraw.Draw(sheet)
  font = ImageFont.load_default(28)
  for k, t in enumerate(ts):
    x, y = (k % 2) * sw, (k // 2) * (sh + 30)
    sheet.paste(frame(spec, base_dir, t).resize((sw, sh), Image.LANCZOS), (x, y))
    d.text((x + 12, y + sh + 2), f"{k + 1} · {t:.1f}s", fill=(20, 20, 20), font=font)
  out.parent.mkdir(parents=True, exist_ok=True)
  sheet.save(out)
  print(out)


def render(spec, base_dir, out):
  out.parent.mkdir(parents=True, exist_ok=True)
  p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
  last, buf = None, None
  for k in range(round(spec["duration"] * FPS)):
    step = math.floor(k / FPS * MFPS + 1e-6)
    if step != last:
      buf, last = frame(spec, base_dir, k / FPS).tobytes(), step
    p.stdin.write(buf)
  p.stdin.close()
  if p.wait():
    sys.exit("ffmpeg 실패")
  print(out)


def times(spec):
  items = [(c["id"], "드러남", c.get("cue")) for c in spec["clips"]]
  items += [(c["id"], m["shape"], m.get("cue")) for c in spec["clips"] for m in c.get("marks", [])]
  items += [("카메라", mv["kind"], mv.get("cue")) for mv in spec.get("moves", [])]
  for who, what, cue in items:
    if cue:
      t = cue_time(spec, cue)
      print(f"{who:12} {what:9} {cue!r:24} {'없음' if t is None else f'{t:.2f}s'}")


def selftest():
  tmp = Path(tempfile.mkdtemp())
  for k in range(2):
    im = Image.new("RGB", (1280, 1700), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((60, 100, 500 + 80 * k, 150), fill=(20, 20, 20))
    for r in range(20):
      d.rectangle((60, 200 + r * 70, 1200 - (r * 37 % 300), 250 + r * 70), fill=(90, 90, 90))
    im.save(tmp / f"d{k}.png")
  spec = {"id": "selftest", "duration": 9.0, "intent": "공식문서가 보안 테스트에 쓰지 말라고 적었다",
          "narration": "공식 문서는 이 도구로 보안을 테스트하지 말라고 적었습니다. 다른 문서도 같은 경고를 반복합니다.",
          "clips": [
            {"id": "warn", "src": "d0.png", "box": [40, 80, 1220, 480], "w": 1100, "x": 0, "y": 0, "z": 0, "at": -0.2, "main": True,
             "marks": [{"shape": "highlight", "box": [60, 200, 1200, 250], "cue": "보안을 테스트하지"},
                       {"shape": "circle", "box": [60, 100, 500, 150], "cue": "적었습니다"}]},
            {"id": "far", "src": "d1.png", "box": [40, 80, 1220, 600], "w": 900, "x": 500, "y": -250, "z": 650, "cue": "다른 문서도"},
            {"id": "far2", "src": "d0.png", "box": [40, 500, 1220, 1000], "w": 900, "x": -600, "y": 300, "z": 1200, "reveal": "ink", "cue": "반복합니다"}]}
  for m in spec["clips"][0]["marks"]:
    m["at"] = round(cue_time(spec, m["cue"]) - 0.2, 2)
  for c in spec["clips"][1:]:
    c["at"] = round(cue_time(spec, c["cue"]) - 0.2, 2)
  assert check(spec, tmp, quiet=True), "selftest spec이 검사를 통과해야 한다"
  a, b = np.asarray(frame(spec, tmp, 1.0)), np.asarray(frame(spec, tmp, 1.0 + 1 / FPS))
  assert (a == b).all(), "초당 12장: 같은 칸의 두 프레임은 같아야 한다"
  hl = spec["clips"][0]["marks"][0]["at"]
  before, after = np.asarray(frame(spec, tmp, hl - 0.1), np.float32), np.asarray(frame(spec, tmp, hl + 0.7), np.float32)
  assert np.abs(before - after).mean() > 0.5, "형광펜이 그어지면 화면이 달라야 한다"
  bad = json.loads(json.dumps(spec))
  bad["moves"] = [{"kind": "push", "at": 1.0, "focus": "warn", "zoom": 1.5}]
  assert not check(bad, tmp, quiet=True), "승인 없는 확대는 실패해야 한다"
  bad["camera_ok"] = True
  assert check(bad, tmp, quiet=True), "승인한 확대는 통과해야 한다"
  tiny = json.loads(json.dumps(spec))
  tiny["clips"][0]["w"] = 400
  assert not check(tiny, tmp, quiet=True), "글자가 너무 작으면 실패해야 한다"
  mc = json.loads(json.dumps(spec))
  mc["match"] = {"at": round(cue_time(spec, "같은 경고를") - 0.2, 2), "cue": "같은 경고를", "cuts": [{"src": "d0.png", "word": [60, 100, 300, 150]}, {"src": "d1.png", "word": [60, 100, 380, 150]}]}
  mc["clips"] = mc["clips"][:2]
  assert check(mc, tmp, quiet=True), "매치컷 spec이 검사를 통과해야 한다"
  t1, t2 = mc["match"]["at"] + 0.05, mc["match"]["at"] + MT["hold"] + 0.05
  assert np.abs(np.asarray(frame(mc, tmp, t1), np.float32) - np.asarray(frame(mc, tmp, t2), np.float32)).mean() > 0.5, "매치컷은 컷마다 문서가 바뀐다"
  small = json.loads(json.dumps(mc))
  small["match"]["cuts"][0]["word"] = [60, 100, 300, 120]
  assert not check(small, tmp, quiet=True), "너무 작은 낱말을 크게 키우면 실패해야 한다"
  idle = json.loads(json.dumps(spec))
  idle["duration"] = 14.0
  assert not check(idle, tmp, quiet=True), "끝에 움직임이 없는 긴 공백은 실패해야 한다"
  print("selftest ok")


def main():
  if len(sys.argv) < 2:
    sys.exit(__doc__)
  cmd, args = sys.argv[1], sys.argv[2:]
  if cmd == "selftest":
    return selftest()
  if cmd == "capture":
    return df.capture(args[0], Path(args[1]), *(int(a) for a in args[2:4]))
  if cmd == "grid":
    return df.grid(Path(args[0]), Path(args[1]))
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
