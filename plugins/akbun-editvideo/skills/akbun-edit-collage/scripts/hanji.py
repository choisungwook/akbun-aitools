"""hanji: 장면 spec(JSON) 하나로 4프레임 스케치, 검사, 렌더를 한다.

uv run --no-project --python 3.12 --with pillow --with numpy python scripts/hanji.py check  scene.json
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/hanji.py times  scene.json   # cue 낱말이 나오는 예상 시각
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/hanji.py sketch scene.json out/sketch.png
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/hanji.py render scene.json out/scene.mp4
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/hanji.py sound  scene.json out/scene.wav   # 효과음 큐 + 장면 오디오
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/hanji.py export hanji/ a/scene.json b/scene.json   # storyboard.json + sketches/
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/hanji.py pull   hanji/storyboard.json a/scene.json b/scene.json
uv run --no-project --python 3.12 --with pillow --with numpy python scripts/hanji.py selftest

모양·색·글꼴·모션 값은 references/style.json 하나에서 읽는다. 이 파일에 값을 쓰지 않는다.
"""
import json, math, os, random, re, subprocess, sys, tempfile, urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
STYLE = json.loads((HERE.parent / "references" / "style.json").read_text())
W, H = STYLE["canvas"]["width"], STYLE["canvas"]["height"]
FPS = STYLE["canvas"]["fps"]
COL = STYLE["colors"]
FONT_DIR = Path(os.environ.get("HANJI_FONT_DIR", Path.home() / ".cache" / "akbun-hanji" / "fonts"))


# ---------- 기본 도구 ----------
def rgb(name_or_hex):
  v = COL.get(name_or_hex, name_or_hex)
  v = v.lstrip("#")
  return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def clamp(v, a=0.0, b=1.0):
  return max(a, min(b, v))


EASE = {
  "linear": lambda t: t,
  "out": lambda t: 1 - (1 - t) ** 3,
  "in": lambda t: t ** 3,
  "inout": lambda t: 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2,
  "back": lambda t: 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2,
}


def prog(t, a, dur):
  return clamp((t - a) / dur) if dur > 0 else float(t >= a)


def font(role, size):
  name = STYLE["fonts"][role]["file"]
  path = FONT_DIR / name
  if not path.exists():
    FONT_DIR.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(STYLE["fonts"][role]["url"], path)
  return ImageFont.truetype(str(path), int(size))


# ---------- 종이 바탕과 필름 ----------
_cache = {}


def paper():
  if "paper" not in _cache:
    rng = np.random.default_rng(STYLE["texture"]["seed"])
    base = np.array(rgb("paper"), dtype=np.float32)
    low = Image.fromarray((rng.random((14, 24)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    low = (np.asarray(low, np.float32) / 255 - 0.5) * STYLE["texture"]["crumple"]
    fine = (rng.random((H, W)) - 0.5) * STYLE["texture"]["fiber"]
    img = base[None, None, :] * (1 + low + fine)[..., None]
    _cache["paper"] = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
  return _cache["paper"]


def backdrop(spec, base_dir):
  """주제 사진을 단색 대신 바탕에 깐다: 흑백으로 바꿔 검정은 진회색, 흰색은 조금 밝게 눌러 대비를 낮추고,
  종이 결을 곱한 뒤 종이 위에 연하게 섞는다. 여러 장이면 가로로 나눠 나란히 둔다."""
  srcs = spec.get("backdrop") or []
  srcs = [srcs] if isinstance(srcs, str) else srcs
  key = ("bd", str(base_dir), tuple(srcs))
  if key not in _cache:
    b = STYLE["backdrop"]
    pap = np.asarray(paper(), np.float32)
    canvas = Image.new("L", (W, H), 128)
    files = [base_dir / x for x in srcs if (base_dir / x).exists()]
    if not files:
      _cache[key] = paper()
      return _cache[key]
    cw = W // len(files)
    for i, f in enumerate(files):
      im = Image.open(f).convert("L")
      sc = max(cw / im.width, H / im.height)
      im = im.resize((math.ceil(im.width * sc), math.ceil(im.height * sc)), Image.BICUBIC)
      l, t = (im.width - cw) // 2, (im.height - H) // 2
      canvas.paste(im.crop((l, t, l + cw, t + H)), (i * cw, 0))
    canvas = canvas.filter(ImageFilter.GaussianBlur(b["blur"]))
    v = b["black"] + (b["white"] - b["black"]) * np.asarray(canvas, np.float32) / 255
    tinted = v[..., None] * pap / pap.mean()
    out = pap * (1 - b["opacity"]) + tinted * b["opacity"]
    _cache[key] = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
  return _cache[key]


def film(arr, f):
  if "vig" not in _cache:
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    _cache["vig"] = (1 - STYLE["texture"]["vignette"] * np.clip(d - 0.55, 0, None) ** 1.5)[..., None].astype(np.float32)
    rng = np.random.default_rng(7)
    _cache["grain"] = [(rng.standard_normal((H, W, 1)) * STYLE["texture"]["grain"]).astype(np.float32) for _ in range(4)]
  out = arr.astype(np.float32) * _cache["vig"] + _cache["grain"][f % 4]
  return np.clip(out, 0, 255).astype(np.uint8)


# ---------- 컷아웃 처리 ----------
def key_alpha(img):
  img = img.convert("RGBA")
  a = np.asarray(img)[..., 3]
  if (a < 250).mean() > 0.02:
    return img
  rgb_arr = np.asarray(img.convert("RGB"), np.int16)
  corners = np.array([rgb_arr[2, 2], rgb_arr[2, -3], rgb_arr[-3, 2], rgb_arr[-3, -3]]).mean(0)
  dist = np.abs(rgb_arr - corners).sum(-1)
  alpha = np.clip((dist - 40) * 4, 0, 255).astype(np.uint8)
  img.putalpha(Image.fromarray(alpha).filter(ImageFilter.MedianFilter(3)))
  return img


def halftone(img, cell):
  g = np.asarray(img.convert("L"), np.float32) / 255
  g = np.clip((g - 0.5) * STYLE["cutout"]["contrast"] + 0.5, 0, 1)
  dark = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(cell / 2)), np.float32) / 255
  dark = 1 - dark
  h, w = g.shape
  yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
  u, v = (xx + yy) / math.sqrt(2) / cell, (xx - yy) / math.sqrt(2) / cell
  d = np.sqrt((u - np.round(u)) ** 2 + (v - np.round(v)) ** 2)
  ink = d < np.sqrt(dark) * 0.72
  lo, hi = np.array(rgb("ink"), np.float32), np.array(rgb("print"), np.float32)
  tone = hi * (1 - dark[..., None] * 0.25)
  out = np.where(ink[..., None], lo, tone)
  return Image.fromarray(out.astype(np.uint8))


def treat(img, width, mode):
  """mode: cutout(흑백 하프톤+흰 테두리), photo(컬러+사각 흰 테두리)."""
  c = STYLE["cutout"]
  b = max(2, round(width * c["border_ratio"]))
  if mode == "photo":
    img = img.convert("RGB")
    h = round(width * img.height / img.width)
    img = img.resize((width - 2 * b, h - 2 * b), Image.LANCZOS)
    card = Image.new("RGBA", (width, h), rgb("print") + (255,))
    card.paste(img, (b, b))
    return card
  img = key_alpha(img)
  bbox = img.getchannel("A").point(lambda v: 255 if v > 128 else 0).getbbox() or (0, 0, img.width, img.height)
  img = img.crop(bbox)
  inner = width - 2 * b
  img = img.resize((inner, max(1, round(inner * img.height / img.width))), Image.LANCZOS)
  a = img.getchannel("A").point(lambda v: 255 if v > 128 else 0)
  tone = halftone(img, max(3, round(width * c["dot_ratio"])))
  canvas = Image.new("RGBA", (width, img.height + 2 * b), (0, 0, 0, 0))
  big = Image.new("L", canvas.size, 0)
  big.paste(a, (b, b))
  border = big.filter(ImageFilter.MaxFilter(2 * (b // 2) + 1))
  for _ in range(max(0, b // 6)):
    border = border.filter(ImageFilter.MaxFilter(3))
  canvas.paste(Image.new("RGBA", canvas.size, rgb("print") + (255,)), (0, 0), border)
  canvas.paste(tone.convert("RGBA"), (b, b), a)
  return canvas


def placeholder(width, aspect, label, mode):
  h = round(width / aspect)
  img = Image.new("RGBA", (width, h), (0, 0, 0, 0))
  d = ImageDraw.Draw(img)
  b = max(2, round(width * STYLE["cutout"]["border_ratio"]))
  d.rectangle([0, 0, width - 1, h - 1], fill=rgb("print") + (255,))
  d.rectangle([b, b, width - 1 - b, h - 1 - b], fill=rgb("placeholder" if mode != "photo" else "placeholder_photo") + (255,))
  f = font("caption", max(14, min(width, h) // 7))
  d.text((width / 2, h / 2), label, font=f, fill=rgb("print"), anchor="mm")
  return img


def with_shadow(img):
  s = STYLE["cutout"]
  pad = s["shadow_blur"] * 2 + max(s["shadow_offset"])
  out = Image.new("RGBA", (img.width + 2 * pad, img.height + 2 * pad), (0, 0, 0, 0))
  sh = Image.new("L", out.size, 0)
  sh.paste(img.getchannel("A"), (pad + s["shadow_offset"][0], pad + s["shadow_offset"][1]))
  sh = sh.filter(ImageFilter.GaussianBlur(s["shadow_blur"])).point(lambda v: int(v * s["shadow_alpha"]))
  out.paste(Image.new("RGBA", out.size, (0, 0, 0, 255)), (0, 0), sh)
  out.alpha_composite(img, (pad, pad))
  return out, pad


def asset(layer, base_dir):
  key = (layer["id"], layer.get("src"), layer.get("w"))
  if key in _cache:
    return _cache[key]
  mode = "photo" if layer["kind"] == "photo" else "cutout"
  src = layer.get("src")
  path = (base_dir / src) if src else None
  if path and path.exists():
    img = treat(Image.open(path), int(layer["w"]), mode)
  else:
    img = placeholder(int(layer["w"]), layer.get("aspect", 1.0), layer.get("label", layer["id"]), mode)
  _cache[key] = with_shadow(img)
  return _cache[key]


# ---------- 시간에 따른 레이어 상태 ----------
def entrance(layer):
  return layer.get("in") or {"at": 0, "how": "none"}


def state(layer, t):
  """현재 x, y, s, r, o와 그리기 진행률 p(0~1)를 돌려준다. 보이지 않으면 None."""
  x, y, s, r, o = layer.get("x", W / 2), layer.get("y", H / 2), layer.get("s", 1.0), layer.get("r", 0.0), 1.0
  for k in layer.get("move", []):
    p = EASE[k.get("ease", "inout")](prog(t, k["t"], k.get("dur", STYLE["motion"]["move"])))
    x, y, s, r = (L(x, k.get("x", x), p), L(y, k.get("y", y), p), L(s, k.get("s", s), p), L(r, k.get("r", r), p))
    o = L(o, k.get("o", o), p)
  ent = entrance(layer)
  how, at = ent.get("how", "none"), ent.get("at", 0)
  m = STYLE["motion"]["in"].get(how, {"dur": 0})
  dur = ent.get("dur", m.get("dur", 0))
  if how != "none" and t < at:
    return None
  p = EASE[m.get("ease", "out")](prog(t, at, dur)) if dur else 1.0
  draw_p = 1.0
  if how == "rise":
    y += (1 - p) * H * m["dist"]; o *= clamp(prog(t, at, dur * 0.3))
  elif how == "pop":
    s *= max(0.0, p)
  elif how == "drop":
    s *= L(m["from_scale"], 1, p); r += (1 - p) * m["from_rot"]; o *= clamp(prog(t, at, dur * 0.25))
  elif how == "slide":
    fx, fy = ent.get("from", [0, H * 0.4])
    x += (1 - p) * fx; y += (1 - p) * fy
  elif how == "fade":
    o *= p
  elif how in ("type", "draw", "odometer", "count"):
    draw_p = p
  elif how == "accent":
    s *= max(0.0, p)
  for c in layer.get("click", []):  # 커서 누름: 잠깐 작아졌다 돌아옴
    s *= 1 - (1 - STYLE["cursor"]["click_scale"]) * math.sin(math.pi * clamp(prog(t, c, STYLE["cursor"]["click"])))
  out = layer.get("out")
  if out:
    om = STYLE["motion"]["out"][out["how"]]
    q = EASE[om.get("ease", "in")](prog(t, out["at"], om["dur"]))
    if q >= 1:
      return None
    if out["how"] == "fade":
      o *= 1 - q
    elif out["how"] == "fall":
      y += q * H * om["dist"]; o *= 1 - q * 0.3
    elif out["how"] == "pop":
      s *= 1 - q
  return {"x": x, "y": y, "s": s, "r": r, "o": clamp(o), "p": draw_p}


def L(a, b, t):
  return a + (b - a) * t


def text_of(layer, st):
  txt = layer["text"]
  how = entrance(layer).get("how")
  if how == "type":
    n = len(txt)
    return txt[: math.ceil(n * st["p"])]
  if how == "count":
    return count_text(txt, st["p"])
  if how == "odometer" and st["p"] < 1:
    # 슬롯머신: i번째 글자는 p가 (i+1)/n에 닿을 때 멈추고, 그 전에는 같은 종류의 글자가 굴러간다
    n, flip = len(txt), int(st["p"] * STYLE["motion"]["in"]["odometer"]["flips"])
    out = []
    for i, ch in enumerate(txt):
      if ch.isspace() or st["p"] >= (i + 1) / n:
        out.append(ch)
      else:
        r = random.Random(f"{layer['id']}:{i}:{flip}")
        out.append(chr(0xAC00 + r.randrange(11172)) if "가" <= ch <= "힣" else
                   r.choice("0123456789") if ch.isdigit() else r.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"))
    return "".join(out)
  return txt


NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?")  # 천 단위 쉼표만 숫자로, "1, 2"의 쉼표는 남김


def count_text(txt, p):
  """숫자 카운터: 글자 속 숫자를 0부터 끝 값의 p(0~1)만큼 센 값으로 바꾼다. 소수 자리·천 단위 쉼표·앞자리 0은 끝 값을 따르고, 끝(p=1)은 쓴 글자 그대로다."""
  if p >= 1: return txt
  def f(m):
    v = m.group(); dec = len(v.split(".")[1]) if "." in v else 0
    pad = len(v) if v[0] == "0" and len(v) > 1 and "," not in v else 0
    return f"{float(v.replace(',', '')) * p:0{pad}{',' if ',' in v else ''}.{dec}f}"
  return NUMBER.sub(f, txt)


def mono_len(txt, f):
  cell = max(f.getlength(c) for c in "0123456789")
  return sum(cell if c.isdigit() else f.getlength(c) for c in txt)


def draw_mono(d, right, y, txt, f, fill):
  """숫자를 같은 폭 칸에 오른쪽 맞춤으로 그린다. 세는 동안 자리가 흔들리지 않는다."""
  cell = max(f.getlength(c) for c in "0123456789")
  x = right - mono_len(txt, f)
  for ch in txt:
    w = cell if ch.isdigit() else f.getlength(ch)
    d.text((x + (w - f.getlength(ch)) / 2, y), ch, font=f, fill=fill)
    x += w


_cursor = {}
def cursor_img(shape, size):
  """커서 그림: arrow(화살표), hand(손), text(글자 입력). 흰 몸통에 먹 테두리, 누르는 점이 그림 가운데에 온다."""
  key = (shape, int(size))
  if key in _cursor:
    return _cursor[key]
  S = int(size)
  m = Image.new("L", (2 * S, 2 * S), 0)
  d = ImageDraw.Draw(m)
  P = lambda *pts: [(S + x * S, S + y * S) for x, y in pts]
  if shape == "hand":
    d.rounded_rectangle(P((-.11, 0), (.11, .62)), radius=.11 * S, fill=255)
    d.rounded_rectangle(P((-.11, .36), (.52, .98)), radius=.16 * S, fill=255)
  elif shape == "text":
    d.rectangle(P((-.05, -.42), (.05, .42)), fill=255)
    for y in (-.42, .34):
      d.rectangle(P((-.2, y), (.2, y + .08)), fill=255)
  else:
    d.polygon(P((0, 0), (0, 1), (.25, .78), (.42, 1.12), (.57, 1.05), (.4, .7), (.72, .7)), fill=255)
  out = Image.new("RGBA", m.size, rgb("ink") + (0,))
  out.putalpha(m.filter(ImageFilter.MaxFilter(2 * max(1, S // 16) + 1)))
  out.paste(rgb("print") + (255,), (0, 0), m)
  if shape == "hand":
    o = ImageDraw.Draw(out)
    for x in (.25, .39):
      o.line(P((x, .4), (x, .6)), fill=rgb("ink"), width=max(2, S // 20))
  _cursor[key] = out
  return out


def cursor_shape(layer, t):
  """move의 shape로 바뀐 지금의 커서 모양."""
  shape = layer.get("shape", "arrow")
  for k in layer.get("move", []):
    if "shape" in k and t >= k["t"]:
      shape = k["shape"]
  return shape


def text_color(layer, t):
  """accent 등장: 강조색으로 튀어나와 잠깐 머문 뒤 먹색으로 바래 읽기 쉽게 된다."""
  ent = entrance(layer)
  base = rgb(layer.get("color", "ink"))
  if ent.get("how") != "accent":
    return base
  m = STYLE["motion"]["in"]["accent"]
  q = clamp(prog(t, ent["at"] + ent.get("dur", m["dur"]) + m["hold"], m["fade"]))
  a = rgb(layer.get("fill", "accent"))
  return tuple(round(L(x, y, q)) for x, y in zip(a, base))


TEXT_ROLE = {"title": "title", "caption": "caption", "tag": "tag"}


def text_box(layer, txt=None):
  role = TEXT_ROLE[layer["kind"]]
  size = layer.get("size", STYLE["fonts"][role]["size"])
  f = font(role, size)
  txt = layer["text"] if txt is None else txt
  img = Image.new("L", (1, 1))
  bb = ImageDraw.Draw(img).multiline_textbbox((0, 0), txt or " ", font=f, spacing=size * 0.18)
  w, h = bb[2] - bb[0], bb[3] - bb[1]
  if entrance(layer).get("how") == "count":
    w = mono_len(layer["text"], f)
  pad = round(size * STYLE["fonts"]["tag"]["pad_ratio"]) if layer["kind"] == "tag" else 0
  return f, size, w + 2 * pad, h + 2 * pad, pad, bb


def layer_size(layer, base_dir):
  k = layer["kind"]
  if k in ("cutout", "photo"):
    img, pad = asset(layer, base_dir)
    return img.width - 2 * pad, img.height - 2 * pad
  if k in TEXT_ROLE:
    _, _, w, h, _, _ = text_box(layer)
    return w, h
  if k == "disc":
    return layer["d"], layer["d"]
  if k == "box":
    return layer["w"], layer["h"]
  if k == "cursor":
    s = 2 * layer.get("size", STYLE["cursor"]["size"])
    return s, s
  return 0, 0


def world_bbox(layer, st, base_dir):
  w, h = layer_size(layer, base_dir)
  w, h = w * st["s"], h * st["s"]
  a = math.radians(st["r"])
  bw, bh = abs(w * math.cos(a)) + abs(h * math.sin(a)), abs(w * math.sin(a)) + abs(h * math.cos(a))
  return (st["x"] - bw / 2, st["y"] - bh / 2, st["x"] + bw / 2, st["y"] + bh / 2)


def camera(spec, t):
  keys = spec.get("camera") or [{"t": 0, "z": 1.0}]
  c = {"x": W / 2, "y": H / 2, "z": 1.0}
  c.update({k: keys[0][k] for k in ("x", "y", "z") if k in keys[0]})
  for a, b in zip(keys, keys[1:]):
    if t >= a["t"]:
      p = EASE[b.get("ease", "inout")](prog(t, a["t"], b["t"] - a["t"]))
      for k in ("x", "y", "z"):
        if k in b:
          c[k] = L(c[k] if k not in a else a[k], b[k], p)
  z = max(1.0, c["z"])
  hw, hh = W / 2 / z, H / 2 / z
  return {"x": clamp(c["x"], hw, W - hw), "y": clamp(c["y"], hh, H - hh), "z": z}


def to_screen(box, cam):
  return tuple((v - (cam["x"] if i % 2 == 0 else cam["y"])) * cam["z"] + (W / 2 if i % 2 == 0 else H / 2) for i, v in enumerate(box))


# ---------- 그리기 ----------
def wobbly(cx, cy, rx, ry, seed, p):
  rnd = random.Random(seed)
  turns = STYLE["marks"]["circle_turns"]
  n = 90
  pts = []
  a0 = rnd.uniform(0, math.tau)
  for i in range(int(n * p) + 1):
    a = a0 + turns * math.tau * i / n
    k = 1 + 0.035 * math.sin(3 * a + rnd.random()) + 0.04 * i / n
    pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
  return pts


def partial(pts, p):
  if p >= 1 or len(pts) < 2:
    return pts
  seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
  goal, acc, out = sum(seg) * p, 0.0, [pts[0]]
  for (a, b), d in zip(zip(pts, pts[1:]), seg):
    if acc + d >= goal:
      q = (goal - acc) / d if d else 0
      out.append((L(a[0], b[0], q), L(a[1], b[1], q)))
      return out
    out.append(b); acc += d
  return out


def draw_mark(d, layer, st, layers, t, base_dir):
  col = rgb(layer.get("color", "ink"))
  wid = layer.get("width", STYLE["marks"]["width"])
  shape = layer["shape"]
  tgt = next((l for l in layers if l["id"] == layer.get("target")), None)
  tb = None
  if tgt:
    ts = state(tgt, t)
    if ts:
      tb = world_bbox(tgt, ts, base_dir)
  if layer.get("target") and tb is None:
    return
  if shape == "pulse":  # 전파 링: 대상 가장자리(또는 한 점)에서 동심원이 차례로 퍼지며 옅어진다
    pk = STYLE["marks"]["pulse"]
    cx, cy = ((tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2) if tb else (layer["cx"], layer["cy"])
    r0 = max(tb[2] - tb[0], tb[3] - tb[1]) / 2 if tb else 0
    age = t - entrance(layer).get("at", 0)
    for i in range(pk["rings"]):
      q = age / pk["period"] - i / pk["rings"]
      if q >= 0:
        q %= 1
        r = r0 + pk["reach"] * q
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col + (int(255 * (1 - q) * st["o"]),), width=wid)
    return
  if shape == "circle":
    if tb:
      pad = STYLE["marks"]["circle_pad"]
      cx, cy, rx, ry = (tb[0] + tb[2]) / 2, (tb[1] + tb[3]) / 2, (tb[2] - tb[0]) / 2 * pad, (tb[3] - tb[1]) / 2 * pad
    else:
      cx, cy, rx, ry = layer["cx"], layer["cy"], layer["rx"], layer["ry"]
    pts = wobbly(cx, cy, rx, ry, layer.get("seed", 3), st["p"])
  elif shape == "underline":
    if tb:
      x0, x1, y0 = tb[0], tb[2], tb[3] + wid * 2
    else:
      (x0, y0), (x1, _) = layer["points"][:2]
    pts = [(L(x0, x1, i / 30), y0 + 4 * math.sin(i / 30 * math.pi * 2 + 1)) for i in range(31)]
    pts = partial(pts, st["p"])
  else:  # arrow, route
    pts = partial([tuple(p) for p in layer["points"]], st["p"])
  if len(pts) < 2:
    return
  if shape == "route":
    dash, gap = STYLE["marks"]["dash"]
    acc = 0.0
    for a, b in zip(pts, pts[1:]):
      seg = math.dist(a, b)
      steps = max(1, int(seg / 4))
      for i in range(steps):
        if (acc + seg * i / steps) % (dash + gap) < dash:
          q0, q1 = i / steps, (i + 1) / steps
          d.line([(L(a[0], b[0], q0), L(a[1], b[1], q0)), (L(a[0], b[0], q1), L(a[1], b[1], q1))], fill=col, width=wid)
      acc += seg
  else:
    d.line(pts, fill=col, width=wid, joint="curve")
  if shape == "arrow" and st["p"] >= 1:
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    ang = math.atan2(by - ay, bx - ax)
    mk = STYLE["marks"]
    hl, ha = max(mk["head_min"], wid * mk["head_ratio"]), mk["head_angle"]  # 촉이 작으면 직선으로 읽힌다
    d.polygon([(bx, by), (bx - hl * math.cos(ang - ha), by - hl * math.sin(ang - ha)),
               (bx - hl * math.cos(ang + ha), by - hl * math.sin(ang + ha))], fill=col)


def paste_rgba(world, img, st):
  if st["s"] <= 0.01 or st["o"] <= 0.01:
    return
  if abs(st["s"] - 1) > 1e-3:
    img = img.resize((max(1, round(img.width * st["s"])), max(1, round(img.height * st["s"]))), Image.BICUBIC)
  if abs(st["r"]) > 0.05:
    img = img.rotate(st["r"], resample=Image.BICUBIC, expand=True)
  if st["o"] < 1:
    img = img.copy(); img.putalpha(img.getchannel("A").point(lambda v: int(v * st["o"])))
  world.alpha_composite(img, (round(st["x"] - img.width / 2), round(st["y"] - img.height / 2))) if (
    0 <= round(st["x"] - img.width / 2) and 0 <= round(st["y"] - img.height / 2)) else _composite_clip(world, img, st)


def _composite_clip(world, img, st):
  x, y = round(st["x"] - img.width / 2), round(st["y"] - img.height / 2)
  layer = Image.new("RGBA", world.size, (0, 0, 0, 0))
  layer.paste(img, (x, y), img)
  world.alpha_composite(layer)


def draw_layer(world, layer, st, layers, t, base_dir):
  k = layer["kind"]
  if k in ("cutout", "photo"):
    img, _ = asset(layer, base_dir)
    paste_rgba(world, img, st)
  elif k in TEXT_ROLE:
    txt = text_of(layer, st)
    f, size, w, h, pad, bb = text_box(layer)
    img = Image.new("RGBA", (int(w) + 4, int(h) + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if k == "tag":
      d.rectangle([0, 0, w, h], fill=rgb(layer.get("fill", "accent")))
      fill = rgb("print")
    else:
      fill = text_color(layer, t)
    if txt and entrance(layer).get("how") == "count":
      draw_mono(d, w - pad, pad - bb[1], txt, f, fill)
    elif txt:
      d.multiline_text((pad - bb[0], pad - bb[1]), txt, font=f, fill=fill, spacing=size * 0.18,
                       align=layer.get("align", "center"))
    paste_rgba(world, img, st)
  elif k == "disc":
    dd = layer["d"]
    img = Image.new("RGBA", (dd + 2, dd + 2), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse([1, 1, dd, dd], fill=rgb(layer.get("fill", "accent")))
    paste_rgba(world, img, st)
  elif k == "box":
    w, h = layer["w"], layer["h"]
    img = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if layer.get("solid"):
      d.rectangle([4, 4, w + 3, h + 3], fill=rgb(layer.get("color", "ink")))
      paste_rgba(world, img, st)
      return
    if layer.get("fill"):
      d.rectangle([4, 4, w + 3, h + 3], fill=rgb(layer["fill"]))
    dash, gap = STYLE["marks"]["dash"]
    col, wid = rgb(layer.get("color", "ink")), STYLE["marks"]["width"] - 2
    if layer.get("line") == "solid":
      d.rectangle([4, 4, w + 3, h + 3], outline=col, width=wid)
      paste_rgba(world, img, st)
      return
    per = [(4, 4, w + 3, 4), (w + 3, 4, w + 3, h + 3), (w + 3, h + 3, 4, h + 3), (4, h + 3, 4, 4)]
    for x0, y0, x1, y1 in per:
      seg = math.dist((x0, y0), (x1, y1))
      for s0 in range(0, int(seg), dash + gap):
        q0, q1 = s0 / seg, min(1, (s0 + dash) / seg)
        d.line([(L(x0, x1, q0), L(y0, y1, q0)), (L(x0, x1, q1), L(y0, y1, q1))], fill=col, width=wid)
    paste_rgba(world, img, st)
  elif k == "cursor":
    paste_rgba(world, cursor_img(cursor_shape(layer, t), layer.get("size", STYLE["cursor"]["size"])), st)
  elif k == "mark":
    if st["o"] > 0.01:
      draw_mark(ImageDraw.Draw(world, "RGBA"), layer, st, layers, t, base_dir)


def transition(img, spec, t):
  tr = spec.get("transition", "cut")
  m = STYLE["motion"]["transition"].get(tr)
  if not m or t >= m["dur"]:
    return img
  p = EASE[m.get("ease", "in")](t / m["dur"])
  if tr == "flash":
    return Image.blend(img, Image.new("RGB", img.size, rgb("print")), 1 - p)
  sheet = Image.new("RGB", img.size, rgb("paper_dark"))
  mask = Image.new("L", img.size, 0)
  d = ImageDraw.Draw(mask)
  rnd = random.Random(11)
  if tr == "rip":
    edge = H * (1 - p) * 1.1
    pts = [(0, -10)] + [(x, edge + rnd.uniform(-18, 18)) for x in range(0, W + 40, 40)] + [(W, -10)]
  else:  # slide
    edge = W * (1 - p) * 1.05
    pts = [(-10, 0), (edge, 0), (edge, H), (-10, H)]
  d.polygon(pts, fill=255)
  img = img.copy()
  sh = mask.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.4))
  img.paste((0, 0, 0), (0, 0), ImageChops.offset(sh, 0, 12) if tr == "rip" else ImageChops.offset(sh, 12, 0))
  img.paste(sheet, (0, 0), mask)
  return img


def frame(spec, t, base_dir, f=0):
  world = backdrop(spec, base_dir).convert("RGBA").copy()
  layers = spec["layers"]
  for layer in layers:
    st = state(layer, t)
    if st:
      draw_layer(world, layer, st, layers, t, base_dir)
  cam = camera(spec, t)
  box = (cam["x"] - W / 2 / cam["z"], cam["y"] - H / 2 / cam["z"], cam["x"] + W / 2 / cam["z"], cam["y"] + H / 2 / cam["z"])
  img = world.convert("RGB").resize((W, H), Image.BICUBIC, box=box)
  img = transition(img, spec, t)
  return Image.fromarray(film(np.asarray(img), f))


# ---------- 검사 ----------
HANGUL = re.compile(r"[가-힣]+")
def off_script(text, narr):
  """화면 글자 중 대본에 없는 낱말. 한글은 끝 글자 하나를 뗀 앞부분, 영문·숫자는 그대로 대본에 있어야 한다."""
  bad = [w for w in HANGUL.findall(text) if (w[:-1] if len(w) > 1 else w) not in narr]
  return bad + [w for w in re.findall(r"[A-Za-z0-9]+", text) if w not in narr]


VERB_END = re.compile(r"(다|요|죠|까)[.!?…]*$")  # 화면 글자는 명사로 끝낸다(미구현 O, 없습니다 X)


def events(spec):
  ev = []
  for l in spec["layers"]:
    if l.get("in"):
      ev.append((l["in"]["at"], l["id"]))
    for k in l.get("move", []):
      ev.append((k["t"], l["id"]))
    if l.get("out"):
      ev.append((l["out"]["at"], l["id"]))
  return sorted(ev)


def check(spec, base_dir):
  c = STYLE["checks"]
  res = []

  def ok(name, cond, why=""):
    res.append((name, bool(cond), why))

  dur = spec.get("duration", 0)
  intent = spec.get("intent", "").strip()
  ok("의도 한 문장", intent and len(re.findall(r"[.!?]\s|[.!?]$|다\.|음\.", intent)) <= 1 and len(intent) <= c["intent_max_chars"],
     f"intent {len(intent)}자")
  fr = spec.get("frames", [])
  ok("프레임 4개", len(fr) == 4, f"{len(fr)}개")
  ok("프레임 시간 순서", all(0 <= a["t"] < b["t"] <= dur for a, b in zip(fr, fr[1:])) if len(fr) == 4 else False)
  ids = {l["id"] for l in spec["layers"]}
  ok("id 중복 없음", len(ids) == len(spec["layers"]))
  ok("프레임마다 focus와 see", all(f.get("see") and f.get("focus") in ids for f in fr))
  for f in fr:
    lay = next((l for l in spec["layers"] if l["id"] == f.get("focus")), None)
    ok(f"프레임 {f['t']}s focus가 보임", lay and state(lay, f["t"]), f.get("focus"))
  sig = []
  for f in fr:
    s = []
    for l in spec["layers"]:
      st = state(l, f["t"])
      if st:
        s.append((l["id"], round(st["x"] / 20), round(st["y"] / 20), round(st["s"], 1), round(st["p"], 1),
                  len(text_of(l, st)) if l["kind"] in TEXT_ROLE else 0))
    sig.append(tuple(s))
  ok("네 프레임이 서로 다름", len(set(sig)) == len(sig))
  ent = sorted((l["in"]["at"], l["id"], l.get("with")) for l in spec["layers"] if l.get("in"))
  loud = [e for e in ent if not e[2]]
  close = [(a[1], b[1]) for a, b in zip(loud, loud[1:]) if b[0] - a[0] < c["entrance_gap"]]
  ok("한 번에 하나만 등장", not close, f"{close}")
  bent = [l["id"] for l in spec["layers"] if l.get("shape") == "arrow" and len(l.get("points", [])) != 2]
  ok("화살표는 꺾이지 않은 직선(점 2개)", not bent, f"{bent}")
  win = []
  for l in spec["layers"]:
    if l["kind"] in TEXT_ROLE and l.get("in"):
      m = STYLE["motion"]["in"].get(l["in"]["how"], {"dur": 0})
      end = l["in"]["at"] + l["in"].get("dur", m.get("dur", 0)) + m.get("hold", 0) + m.get("fade", 0)
      win.append((l["in"]["at"], end, l["id"]))
  win.sort()
  clash = [(a[2], b[2]) for i, a in enumerate(win) for b in win[i + 1:] if b[0] < a[1]]
  ok("글자 애니메이션은 한 번에 하나", not clash, f"{clash}")
  for l in spec["layers"]:
    w = l.get("with")
    if w:
      ok(f"{l['id']} with 대상 있음", w in ids, w)
  ev = [e[0] for e in events(spec)]
  gaps = [b - a for a, b in zip([0] + ev, ev + [dur])]
  ok("멈춘 시간 없음", max(gaps) <= c["max_still"], f"최대 {max(gaps):.2f}s")
  ok("끝에 여유", dur - (ev[-1] if ev else 0) >= c["tail_min"], f"마지막 사건 뒤 {dur - (ev[-1] if ev else 0):.2f}s")
  cue_missing = [l["id"] for l in spec["layers"] if l.get("in") and not l.get("cue")]
  cue_missing += [f"{l['id']}.move@{k['t']}" for l in spec["layers"] for k in l.get("move", []) if not k.get("cue")]
  ok("등장·이동마다 cue", not cue_missing, f"{cue_missing}")
  narr = spec.get("narration", "")
  if narr:
    miss = [l["id"] for l in spec["layers"] if l.get("cue") and l["cue"] not in narr]
    ok("cue가 대본에 있음", not miss, f"{miss}")
    if not spec.get("voice"):
      cps, (early, late) = c["read_cps"], c["cue_window"]
      off = []
      for l in spec["layers"]:
        if l.get("in") and l.get("cue") in narr:
          est = narr.index(l["cue"]) / cps
          if not (est - early <= l["in"]["at"] <= est + late):
            off.append(f"{l['id']} {l['in']['at']}s(말 {est:.1f}s)")
      ok("등장이 말에 맞음", not off, f"{off}")
      need = len(narr) / cps + c["tail_min"]
      ok("길이가 대본을 담음", dur >= need, f"{dur}s < {need:.1f}s")
    bad = [w for l in spec["layers"] if l["kind"] in TEXT_ROLE for w in off_script(l["text"], narr)]
    ok("화면 글자는 대본 낱말", not bad, f"{bad}")
  nonum = [l["id"] for l in spec["layers"] if l.get("in", {}).get("how") == "count" and not NUMBER.search(l.get("text", ""))]
  ok("count 글자에 숫자", not nonum, f"{nonum}")
  verbs = [l["text"] for l in spec["layers"] if l["kind"] in TEXT_ROLE and VERB_END.search(l["text"].strip())]
  ok("화면 글자는 명사로 끝남(동사·존댓말 어미 금지)", not verbs, f"{verbs}")
  ids = {l["id"]: l for l in spec["layers"]}
  ofs = lambda l: [l["of"]] if isinstance(l.get("of"), str) else l.get("of") or []
  unnamed = [l["id"] for l in spec["layers"] if l["kind"] in ("caption", "tag") and (not ofs(l) or any(o not in ids or ids[o]["kind"] in ("caption", "tag", "mark") for o in ofs(l)))]
  ok("글자는 그림·제목의 이름표(of)", not unnamed, f"{unnamed}")
  for l in spec["layers"]:
    if l["kind"] in TEXT_ROLE:
      lim = c["text_max"][l["kind"]]
      ok(f"{l['id']} 글자 수 ≤ {lim}", len(l["text"].replace("\n", "")) <= lim, f"{len(l['text'])}자")
  allowed = set(STYLE["colorRoles"]["layer"])
  badc = [l["id"] for l in spec["layers"] for key in ("color", "fill") if l.get(key) and l[key] not in allowed]
  ok("팔레트 이름만", not badc, f"{badc}")
  an = set(STYLE["colorRoles"]["accent_names"])
  accents = [l["id"] for l in spec["layers"] if an & {l.get("color"), l.get("fill")} or (l["kind"] in ("tag", "disc") and not l.get("fill"))]
  ok(f"강조색 레이어 ≤ {c['accent_layers']}", len(accents) <= c["accent_layers"], f"{accents}")
  ok("카메라 z ≥ 1", all(k.get("z", 1) >= 1 for k in spec.get("camera", [])))
  m = c["safe_margin"]
  safe = (W * m, H * m, W * (1 - m), H * (1 - m))
  out_of, overl = set(), set()
  t = 0.0
  while t <= dur:
    cam = camera(spec, t)
    boxes = []
    for l in spec["layers"]:
      st = state(l, t)
      if not st or l["kind"] == "mark" or st["o"] < 0.5:
        continue
      if l.get("out") and t >= l["out"]["at"]:
        continue
      sb = to_screen(world_bbox(l, st, base_dir), cam)
      if l["kind"] in TEXT_ROLE:
        if sb[0] < safe[0] or sb[1] < safe[1] or sb[2] > safe[2] or sb[3] > safe[3]:
          out_of.add(l["id"])
        boxes.append((l["id"], sb))
    for i, (a, ba) in enumerate(boxes):
      for b, bb in boxes[i + 1:]:
        if ba[0] < bb[2] and bb[0] < ba[2] and ba[1] < bb[3] and bb[1] < ba[3]:
          overl.add((a, b))
    t += c["sample_step"]
  ok("글자는 안전 영역 안", not out_of, f"{sorted(out_of)}")
  ok("글자끼리 겹치지 않음", not overl, f"{sorted(overl)}")
  res += composition(spec, base_dir)
  return res


PICTURE = ("cutout", "photo", "disc", "box")


def frame_view(spec, t, base_dir):
  """프레임 시각의 화면 상태: {id: (layer, 화면 bbox, state)}. 보이는 것만."""
  cam = camera(spec, t)
  out = {}
  for l in spec["layers"]:
    st = state(l, t)
    if not st or st["o"] < 0.5 or l["kind"] == "mark":
      if st and l["kind"] == "mark":
        out[l["id"]] = (l, None, st)
      continue
    out[l["id"]] = (l, to_screen(world_bbox(l, st, base_dir), cam), st)
  return out, cam


def area(b):
  x0, y0, x1, y1 = max(0, b[0]), max(0, b[1]), min(W, b[2]), min(H, b[3])
  return max(0, x1 - x0) * max(0, y1 - y0) / (W * H)


def hit(a, b):
  return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def composition(spec, base_dir):
  c = STYLE["composition"]
  res = []

  def ok(name, cond, why=""):
    res.append((name, bool(cond), why))

  fr = spec.get("frames", [])
  if len(fr) != 4:
    return res
  views = [frame_view(spec, f["t"], base_dir) for f in fr]
  an = set(STYLE["colorRoles"]["accent_names"])
  for i, (f, (v, cam)) in enumerate(zip(fr, views)):
    n = i + 1
    pics = sorted((area(b) for l, b, _ in v.values() if b and l["kind"] in PICTURE), reverse=True)
    if i > 0:
      ok(f"프레임 {n} 큰 그림 하나(≥{c['hero_area']:.0%})", pics and pics[0] >= c["hero_area"], f"{pics[0]:.0%}" if pics else "그림 없음")
    if len(pics) >= 2:
      ok(f"프레임 {n} 크기 대비(≥{c['scale_ratio']}배)", pics[0] >= c["scale_ratio"] * pics[1], f"{pics[0]:.0%} vs {pics[1]:.0%}")
    chars = sum(len(re.sub(r"\s", "", text_of(l, st))) for l, b, st in v.values() if l["kind"] in TEXT_ROLE)
    ok(f"프레임 {n} 글자 {c['text_chars']}자 이하", chars <= c["text_chars"], f"{chars}자")
    full = lambda b: (b[2] - b[0]) * (b[3] - b[1]) / (W * H)
    cut = [l["id"] for l, b, _ in v.values() if b and cam["z"] < 1.1 and l["kind"] in ("cutout", "photo") and area(b) < c["onscreen"] * full(b)]
    ok(f"프레임 {n} 그림이 화면 안({c['onscreen']:.0%} 이상)", not cut, f"{cut}")
    cov = sum(area(b) for l, b, _ in v.values() if b and l["kind"] in PICTURE)
    ok(f"프레임 {n} 여백(그림 ≤{c['coverage']:.0%})", cov <= c["coverage"], f"{cov:.0%}")
    over = [l["id"] for l, b, _ in v.values() if b and l["kind"] == "title" and any(pb and pl["kind"] in ("cutout", "photo") and hit(b, pb) for pl, pb, _ in v.values())]
    ok(f"프레임 {n} 제목은 종이 위에", not over, f"{over}")
    caps = [(l["id"], b) for l, b, _ in v.values() if b and l["kind"] == "caption" and l.get("color", "ink") == "ink"]
    if caps:
      lum = np.asarray(frame(spec, f["t"], base_dir).convert("L"), np.float32)
      dark = [lid for lid, b in caps if np.percentile(lum[max(0, int(b[1])):max(1, int(b[3])), max(0, int(b[0])):max(1, int(b[2]))], 75) < c["caption_bg"]]
      ok(f"프레임 {n} 캡션 바탕이 밝음(≥{c['caption_bg']})", not dark, f"{dark}")
    order = {l["id"]: k for k, l in enumerate(spec["layers"])}
    hidden = [l["id"] for l, b, _ in v.values() if b and l["kind"] in TEXT_ROLE
              and any(pb and pl["kind"] in PICTURE and order[pl["id"]] > order[l["id"]] and hit(b, pb) for pl, pb, _ in v.values())]
    ok(f"프레임 {n} 글자가 그림에 가리지 않음", not hidden, f"{hidden}")
    m = c["text_inset"]
    inside = lambda a, b: a[0] >= b[0] + m and a[1] >= b[1] + m and a[2] <= b[2] - m and a[3] <= b[3] - m
    holds = lambda a, b: a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]
    stick = [l["id"] for l, b, _ in v.values() if b and l["kind"] in TEXT_ROLE
             and any(pb and pl["kind"] in PICTURE and hit(b, pb) and not inside(b, pb) for pl, pb, _ in v.values())]
    stick += [l["id"] for l, b, _ in v.values() if b and l["kind"] == "box"
              and any(pb and pl is not l and pl["kind"] in PICTURE and hit(b, pb) and not (holds(b, pb) or holds(pb, b)) for pl, pb, _ in v.values())]
    ok(f"프레임 {n} 글자·상자가 그림 밖으로 튀어나오지 않음(안에 다 들거나 완전히 밖)", not stick, f"{stick}")
    gap = lambda a, b: max(0, a[0] - b[2], b[0] - a[2], a[1] - b[3], b[1] - a[3])
    ofs = lambda l: [l["of"]] if isinstance(l.get("of"), str) else l.get("of") or []
    far = [l["id"] for l, b, _ in v.values() if b and l["kind"] in ("caption", "tag") and ofs(l)
           and not any(v.get(o) and v[o][1] and gap(b, v[o][1]) <= c["label_gap"] for o in ofs(l))]
    ok(f"프레임 {n} 이름표는 그 대상 곁에(≤{c['label_gap']}px)", not far, f"{far}")
    if i >= 2:
      foc = v.get(f["focus"])
      fb = foc[1] if foc else None
      bad = []
      for lid, (l, b, _) in v.items():
        if lid == f["focus"] or not (an & {l.get("color"), l.get("fill")} or (l["kind"] in ("tag", "disc") and not l.get("fill"))):
          continue
        near = l.get("target") == f["focus"] or (b and fb and hit(b, fb))
        if l["kind"] == "mark" and l.get("target") and l["target"] in v and v[l["target"]][1] and fb:
          near = near or hit(v[l["target"]][1], fb)
        if not near:
          bad.append(lid)
      ok(f"프레임 {n} 강조색은 시선 곁에", not bad, f"{bad}")
  boxes = [(lid, b) for lid, (l, b, _) in views[2][0].items() if b]
  ok("프레임 3 겹침(콜라주 층)", any(hit(a, b) for i, (_, a) in enumerate(boxes) for _, b in boxes[i + 1:]))
  for i in range(3):
    (va, ca), (vb, cb) = views[i], views[i + 1]
    fa, fb = fr[i]["focus"], fr[i + 1]["focus"]
    changed = fa != fb or abs(cb["z"] - ca["z"]) >= c["zoom_step"]
    if not changed and va.get(fa) and vb.get(fb) and va[fa][1] and vb[fb][1]:
      (a, sa), (b, sb) = (va[fa][1], va[fa][2]), (vb[fb][1], vb[fb][2])
      dx = abs((a[0] + a[2]) / 2 - (b[0] + b[2]) / 2) / W
      dy = abs((a[1] + a[3]) / 2 - (b[1] + b[3]) / 2) / H
      changed = max(dx, dy) >= c["move_ratio"] or abs(sb["s"] - sa["s"]) >= c["scale_step"]
    ok(f"프레임 {i + 1}→{i + 2} 구도가 바뀜", changed)
  return res


def report(res):
  passed = sum(1 for _, p, _ in res if p)
  for name, p, why in res:
    print(("PASS " if p else "FAIL ") + name + ("" if p or not why else f"  ({why})"))
  print(f"score {passed}/{len(res)} = {passed / len(res) * 100:.0f}%")
  return passed == len(res)


# ---------- 스케치와 렌더 ----------
def sketch(spec, base_dir, out):
  fr = spec["frames"]
  cw, ch = W // 2, H // 2
  cap = 70
  sheet = Image.new("RGB", (cw * 2 + 30, (ch + cap) * 2 + 30), rgb("print"))
  f = font("caption", 22)
  d = ImageDraw.Draw(sheet)
  for i, fm in enumerate(fr):
    img = frame(spec, fm["t"], base_dir, i).resize((cw, ch), Image.LANCZOS)
    x, y = 10 + (i % 2) * (cw + 10), 10 + (i // 2) * (ch + cap + 10)
    sheet.paste(img, (x, y))
    d.text((x, y + ch + 8), f"{i + 1} · {fm['t']:.1f}s · {fm.get('focus', '')}", font=f, fill=rgb("ink"))
    d.text((x, y + ch + 36), fm.get("see", "")[:46], font=f, fill=rgb("ink"))
  Path(out).parent.mkdir(parents=True, exist_ok=True)
  sheet.save(out)
  return out


def render(spec, base_dir, out, scale=1.0, until=None):
  missing = [l["id"] for l in spec["layers"] if l["kind"] in ("cutout", "photo") and not (base_dir / l.get("src", "_")).exists()]
  if missing:
    print(f"소재 없음, 자리표시로 렌더: {missing}")
  dur = until or spec["duration"]
  ow, oh = int(W * scale) // 2 * 2, int(H * scale) // 2 * 2
  Path(out).parent.mkdir(parents=True, exist_ok=True)
  p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}",
                        "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", str(out)],
                       stdin=subprocess.PIPE)
  for f in range(round(dur * FPS)):
    img = frame(spec, f / FPS, base_dir, f)
    if scale != 1.0:
      img = img.resize((ow, oh), Image.BILINEAR)
    p.stdin.write(img.tobytes())
  p.stdin.close()
  if p.wait():
    sys.exit("ffmpeg 실패")
  return out


def sound_cues(spec):
  """사건에서 효과음 큐 [(시각, 이름, dB)]를 뽑는다. 위계: 그림·표시·태그·카메라만, 글자는 소리 없음.
  시선을 받는 그림(어느 프레임의 focus)만 휙+종이를 겹치고, 나머지 그림은 종이 소리만 작게 단다."""
  c = STYLE["sound"]
  focus = {f["focus"] for f in spec.get("frames", [])}
  cues = []
  def add(t, name, minor=False):
    cues.append((max(0.0, t - c["lead"]), name, c["db"][name] + (c["minor_db"] if minor else 0)))
  if spec.get("transition") in c["transition"]:
    add(0.0, c["transition"][spec["transition"]])
  for l in spec["layers"]:
    how = l.get("in", {}).get("how")
    if how is None:
      continue
    at = l["in"]["at"]
    if l["kind"] in ("cutout", "photo", "disc") and how in c["picture_in"]:
      if l["id"] in focus or l["kind"] == "photo":
        for name in c["picture_in"][how]:
          add(at, name)
      else:
        add(at, c["picture_minor"], minor=True)
    elif l["kind"] == "mark" and l.get("shape") in c["mark"]:
      add(at, c["mark"][l["shape"]], minor=l.get("color") not in STYLE["colorRoles"]["accent_names"] and l["id"] not in focus)
    elif l["kind"] == "tag":
      add(at, c["tag"])
  for l in spec["layers"]:
    for ct in l.get("click", []):
      add(ct, c["cursor_click"])
  cam = spec.get("camera", [])
  for a, b in zip(cam, cam[1:]):
    if (a.get("x"), a.get("y")) != (b.get("x"), b.get("y")):
      add(a["t"], c["camera_shift"])
  out = []
  for cue in sorted(cues):
    if not any(o[1] == cue[1] and cue[0] - o[0] < c["min_gap"] for o in out):
      out.append(cue)
  return out


def sound(spec, base_dir, out):
  """큐마다 같은 이름의 파일을 돌려 가며(-1, -2 ...) 깔고 방 소리를 아래에 깔아 장면 길이 wav를 쓴다. 음악은 넣지 않는다."""
  c = STYLE["sound"]
  sdir = (base_dir / spec.get("sound_dir", c["dir"])).resolve()
  def files(name):
    return sorted(sdir.glob(f"{name}-*.*")) or sorted(sdir.glob(f"{name}.*"))
  cues = sound_cues(spec)
  inputs, filt, used, k = [], [], {}, 0
  for t, name, db in cues:
    fs = files(name)
    if not fs:
      print(f"효과음 없음: {name} ({sdir})"); continue
    f = fs[used.get(name, 0) % len(fs)]; used[name] = used.get(name, 0) + 1
    inputs += ["-i", str(f)]
    ms = int(t * 1000)
    filt.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={db}dB,adelay={ms}|{ms}[a{k}]"); k += 1
  amb = files(c["ambience"]["file"])
  if amb:
    inputs += ["-stream_loop", "-1", "-i", str(amb[0])]
    filt.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={c['ambience']['db']}dB[a{k}]"); k += 1
  if not k:
    sys.exit("깔 소리가 없음")
  filt.append("".join(f"[a{i}]" for i in range(k)) + f"amix=inputs={k}:normalize=0:duration=longest,atrim=0:{spec['duration']},apad=whole_dur={spec['duration']}[out]")
  Path(out).parent.mkdir(parents=True, exist_ok=True)
  subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-ar", "48000", str(out)], check=True)
  for t, name, db in cues:
    print(f"{t:5.2f}s  {name:<11} {db:+d}dB")
  return out


def export_board(paths, out_dir):
  """hanji 장면들을 storyboard.json + sketches/cut_NN.png로 낸다. 장면 하나 = 컷 하나, 4프레임 = beats."""
  out_dir = Path(out_dir)
  (out_dir / "sketches").mkdir(parents=True, exist_ok=True)
  parts, cuts = [], []
  for i, path in enumerate(paths, 1):
    spec, base = load(path)
    sketch(spec, base, out_dir / "sketches" / f"cut_{i:02d}.png")
    layers = {l["id"]: l for l in spec["layers"]}
    beats = [[f"{f['t']:.1f}초", f["see"], f"focus {f['focus']} · {layers.get(f['focus'], {}).get('cue', '')}"] for f in spec["frames"]]
    texts = [l["text"].replace("\n", " ") for l in spec["layers"] if l["kind"] in TEXT_ROLE]
    assets = [f"{l['id']}: {l.get('label', l['id'])}" + ("" if l.get("src") else " (소재 없음)") for l in spec["layers"] if l["kind"] in ("cutout", "photo")]
    parts.append({"id": spec["id"], "title": spec["intent"]})
    cuts.append({"part": spec["id"], "dur": spec["duration"], "source": "motion graphic", "move": spec.get("transition", "cut"),
                 "desc": " / ".join(f["see"] for f in spec["frames"]), "intent": spec["intent"], "narration": spec.get("narration", ""),
                 "overlay": " · ".join(texts), "sketch": "; ".join(assets), "beats": beats,
                 "sfx": [f"{t:.1f}s {name} {db:+d}dB" for t, name, db in sound_cues(spec)]})
  board = {"title": out_dir.parent.name if out_dir.name == "hanji" else out_dir.name, "motion_style": STYLE["concept"], "parts": parts, "music": [], "cuts": cuts}
  (out_dir / "storyboard.json").write_text(json.dumps(board, ensure_ascii=False, indent=2))
  return out_dir / "storyboard.json"


def pull_board(board_path, paths):
  """storyboard에서 고친 의도·대본·길이·4프레임 시각과 설명을 scene.json에 되돌린다. 레이어는 건드리지 않는다."""
  board = json.loads(Path(board_path).read_text())
  by_part = {c.get("part"): c for c in board.get("cuts", [])}
  for path in paths:
    path = Path(path)
    spec = json.loads(path.read_text())
    c = by_part.get(spec["id"])
    if not c:
      print(f"{spec['id']}: storyboard에 없음, 건너뜀"); continue
    for key, src in (("intent", "intent"), ("narration", "narration"), ("duration", "dur")):
      if c.get(src) not in (None, ""):
        spec[key] = c[src]
    for f, beat in zip(spec["frames"], c.get("beats", [])):
      m = re.search(r"[0-9]+(?:\.[0-9]+)?", str(beat[0]))
      if m:
        f["t"] = float(m.group())
      if len(beat) > 1 and beat[1]:
        f["see"] = beat[1]
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2))
    print(f"{spec['id']}: 되돌림")


def load(path):
  path = Path(path)
  return json.loads(path.read_text()), path.parent


def selftest():
  spec = {
    "id": "selftest", "duration": 4.5,
    "intent": "요청이 큐를 지나 처리기에 닿는다",
    "narration": "요청은 큐에 들어갔다가 처리기가 꺼내 갑니다",
    "transition": "rip",
    "camera": [{"t": 0, "z": 1.0}, {"t": 4.5, "z": 1.05}],
    "frames": [
      {"t": 0.2, "focus": "title", "see": "제목만"},
      {"t": 1.3, "focus": "queue", "see": "큐가 섬"},
      {"t": 2.5, "focus": "route", "see": "길이 그려짐"},
      {"t": 3.6, "focus": "circle", "see": "처리기에 동그라미"}],
    "layers": [
      {"id": "title", "kind": "title", "text": "큐", "x": 1420, "y": 250, "in": {"at": 0.0, "how": "type"}, "cue": "큐에"},
      {"id": "queue", "kind": "cutout", "w": 640, "aspect": 0.8, "x": 620, "y": 600, "in": {"at": 0.8, "how": "rise"}, "cue": "들어갔다가"},
      {"id": "worker", "kind": "cutout", "w": 300, "aspect": 0.8, "x": 1050, "y": 640, "in": {"at": 1.6, "how": "drop"}, "cue": "처리기가"},
      {"id": "route", "kind": "mark", "shape": "route", "points": [[700, 860], [1050, 860]], "in": {"at": 2.2, "how": "draw"}, "cue": "꺼내"},
      {"id": "circle", "kind": "mark", "shape": "circle", "target": "worker", "color": "accent", "in": {"at": 3.0, "how": "draw"}, "cue": "갑니다"}],
  }
  base = Path(tempfile.mkdtemp())
  res = check(spec, base)
  assert all(p for _, p, _ in res), [r for r in res if not r[1]]
  bad = json.loads(json.dumps(spec))
  bad["layers"][2]["in"]["at"] = 0.9
  bad["frames"] = bad["frames"][:3]
  names = {n for n, p, _ in check(bad, base) if not p}
  assert {"한 번에 하나만 등장", "프레임 4개"} <= names, names
  edge = json.loads(json.dumps(spec))
  edge["layers"][0].update(x=620, y=350)
  edge["layers"].insert(0, {"id": "set", "kind": "box", "line": "solid", "w": 700, "h": 500, "x": 620, "y": 600, "in": {"at": 0.0, "how": "fade"}, "cue": "요청은"})
  assert any("튀어나오지" in n and not p for n, p, _ in check(edge, base)), "튀어나옴 미검출"
  bend = json.loads(json.dumps(spec))
  bend["layers"][3].update(shape="arrow", points=[[700, 860], [900, 860], [1050, 700]])
  assert any("직선" in n and not p for n, p, _ in check(bend, base)), "꺾인 화살표 미검출"
  verb = json.loads(json.dumps(spec))
  next(l for l in verb["layers"] if l["kind"] in TEXT_ROLE)["text"] = "없습니다"
  assert any("명사" in n and not p for n, p, _ in check(verb, base)), "동사 끝 미검출"
  assert count_text("3,224명", 0.5) == "1,612명" and count_text("1.50초", 1) == "1.50초", count_text("3,224명", 0.5)
  assert count_text("1, 2", 0.5) == "0, 1" and count_text("007", 0.5) == "004" and count_text("1,2,3", 1) == "1,2,3", count_text("1, 2", 0.5)
  f = font("caption", 52)
  assert mono_len("1,111", f) == mono_len("9,999", f), "숫자 폭이 고정되지 않음"
  ext = json.loads(json.dumps(spec))
  ext["layers"] += [
    {"id": "n", "kind": "caption", "text": "88%", "x": 1420, "y": 420, "in": {"at": 0.5, "how": "count"}, "cue": "큐에"},
    {"id": "cur", "kind": "cursor", "x": 1050, "y": 640, "in": {"at": 0.5, "how": "pop"}, "move": [{"t": 1.0, "x": 900, "shape": "hand", "cue": "꺼내"}], "click": [1.6], "cue": "처리기가"},
    {"id": "ping", "kind": "mark", "shape": "pulse", "target": "worker", "in": {"at": 1.7, "how": "draw"}, "cue": "갑니다"}]
  assert cursor_shape(ext["layers"][-2], 1.2) == "hand"
  assert any("count" in n and not p for n, p, _ in check({**ext, "layers": ext["layers"] + [{**ext["layers"][-3], "id": "n2", "text": "큐"}]}, base)), "숫자 없는 count 미검출"
  frame(ext, 2.0, base)
  out = sketch(spec, base, base / "s.png")
  assert Image.open(out).size[0] > W
  mp4 = render(spec, base, base / "s.mp4", scale=0.25, until=1.0)
  assert Path(mp4).stat().st_size > 1000
  print("selftest ok")


def main():
  if len(sys.argv) < 2:
    sys.exit(__doc__)
  cmd = sys.argv[1]
  if cmd == "selftest":
    return selftest()
  if cmd == "export":
    return print(export_board(sys.argv[3:], sys.argv[2]))
  if cmd == "pull":
    return pull_board(sys.argv[2], sys.argv[3:])
  spec, base = load(sys.argv[2])
  if cmd == "times":
    narr = spec.get("narration", "")
    for l in spec["layers"]:
      if l.get("cue") in narr and l.get("cue"):
        print(f"{l['id']:>12}  말 {narr.index(l['cue']) / STYLE['checks']['read_cps']:5.1f}s  등장 {l.get('in', {}).get('at', '-')}")
    print(f"대본 길이 {len(narr) / STYLE['checks']['read_cps']:.1f}s")
    return
  if cmd == "check":
    sys.exit(0 if report(check(spec, base)) else 1)
  if cmd == "sketch":
    print(sketch(spec, base, sys.argv[3]))
  elif cmd == "render":
    print(render(spec, base, sys.argv[3]))
  elif cmd == "sound":
    print(sound(spec, base, sys.argv[3]))
  elif cmd == "frame":
    frame(spec, float(sys.argv[3]), base).save(sys.argv[4]); print(sys.argv[4])
  else:
    sys.exit(__doc__)


if __name__ == "__main__":
  main()
