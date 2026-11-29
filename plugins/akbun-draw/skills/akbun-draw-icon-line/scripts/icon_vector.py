# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "numpy", "potracer", "resvg-py"]
# ///
"""akbun-draw-icon-line 아이콘 도구.

  uv run icon_vector.py trace sheet.png 3x2 name1,name2,... <skill>/icons/   # 시트를 칸마다 잘라 SVG로
  uv run icon_vector.py use <name> <x> <y> <크기px> <색>                     # 장면 SVG에 붙일 <g> 조각
  uv run icon_vector.py check                                                # icons/ 와 icons.jsonl 대조
  uv run icon_vector.py preview name1,name2 out.png                          # 흰·어두운 배경, 64px·200px 확인 시트
  uv run icon_vector.py --selftest

시트는 흰 바탕 검은 선 그림, 열×행 격자다.
- 칸 안의 검은 픽셀 경계 상자를 찾아 정사각형으로 맞추고 여백 8%를 둔 뒤 512px로 키워 추적한다.
- 결과 SVG는 viewBox 0 0 100 100, 채움 #000000 하나다. 쓰는 쪽이 fill을 팔레트 색으로 바꾼다.
"""
import sys, tempfile
from pathlib import Path

import numpy as np
import potrace
from PIL import Image, ImageDraw

SIZE, PAD = 512, 0.08


def trace(mask):
  bmp = potrace.Bitmap(~mask)  # potracer는 False(0)를 잉크로 본다
  plist = bmp.trace(turdsize=8, alphamax=1.0, opticurve=True, opttolerance=0.2)
  k = 100 / SIZE
  d = []
  for curve in plist:
    s = curve.start_point
    d.append(f"M{s.x * k:.1f} {s.y * k:.1f}")
    for seg in curve.segments:
      if seg.is_corner:
        d.append(f"L{seg.c.x * k:.1f} {seg.c.y * k:.1f} L{seg.end_point.x * k:.1f} {seg.end_point.y * k:.1f}")
      else:
        d.append(f"C{seg.c1.x * k:.1f} {seg.c1.y * k:.1f} {seg.c2.x * k:.1f} {seg.c2.y * k:.1f} {seg.end_point.x * k:.1f} {seg.end_point.y * k:.1f}")
    d.append("Z")
  return " ".join(d)


def cell_mask(img):
  g = np.asarray(img.convert("L"), dtype=np.uint8)
  ink = g < 128
  ys, xs = np.where(ink)
  if len(xs) == 0:
    return None
  x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
  side = max(x1 - x0, y1 - y0)
  side = int(side / (1 - 2 * PAD))
  cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
  gray = Image.new("L", (img.width + 2 * side, img.height + 2 * side), 255)  # 칸 밖은 흰색(crop 기본값 검정 방지)
  gray.paste(img.convert("L"), (side, side))
  box = gray.crop((cx + side - side // 2, cy + side - side // 2, cx + side - side // 2 + side, cy + side - side // 2 + side))
  big = box.resize((SIZE, SIZE), Image.LANCZOS)
  return np.asarray(big, dtype=np.uint8) < 128


def run(sheet, grid, names, out):
  cols, rows = (int(v) for v in grid.split("x"))
  if len(names) > cols * rows:
    sys.exit(f"error: 이름 {len(names)}개가 칸 {cols * rows}개보다 많음")
  img = Image.open(sheet).convert("RGB")
  w, h = img.size
  out = Path(out)
  out.mkdir(parents=True, exist_ok=True)
  for i, name in enumerate(names):
    r, c = divmod(i, cols)
    cell = img.crop((c * w // cols, r * h // rows, (c + 1) * w // cols, (r + 1) * h // rows))
    mask = cell_mask(cell)
    if mask is None:
      sys.exit(f"error: {name} 칸에 그림이 없음")
    d = trace(mask)
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path fill="#000000" fill-rule="evenodd" d="{d}"/></svg>\n'
    (out / f"{name}.svg").write_text(svg)
    print(f"{name}.svg {len(svg)} bytes")


SKILL = Path(__file__).resolve().parents[1]


def use(name, x, y, size, color):
  d = (SKILL / "icons" / f"{name}.svg").read_text().split(' d="', 1)[1].split('"', 1)[0]
  k = float(size) / 100
  return f'<g transform="translate({x} {y}) scale({k:g})"><path fill="{color}" fill-rule="evenodd" d="{d}"/></g>'


def check():
  import json
  listed = [json.loads(l)["name"] for l in (SKILL / "references" / "icons.jsonl").read_text().splitlines() if l.strip()]
  files = sorted(p.stem for p in (SKILL / "icons").glob("*.svg"))
  errs = [f"icons.jsonl에 없음: {n}" for n in files if n not in listed] + [f"SVG 없음: {n}" for n in listed if n not in files]
  errs += [f"중복: {n}" for n in set(listed) if listed.count(n) > 1]
  return errs


def preview(names, out):
  import io, resvg_py
  tiles = []
  for bg, fg in (("#FFFFFF", "#000000"), ("#252525", "#FFFFFF")):
    for n in names:
      svg = (SKILL / "icons" / f"{n}.svg").read_text().replace('fill="#000000"', f'fill="{fg}"')
      for size in (64, 200):
        im = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=size, height=size)))).convert("RGBA")
        cell = Image.new("RGB", (220, 220), bg)
        cell.paste(im, ((220 - size) // 2, (220 - size) // 2), im)
        tiles.append(cell)
  cols = len(names) * 2
  sheet = Image.new("RGB", (220 * cols, 440))
  for i, t in enumerate(tiles):
    sheet.paste(t, ((i % cols) * 220, (i // cols) * 220))
  sheet.save(out)


def selftest():
  with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    img = Image.new("RGB", (600, 300), "white")
    dr = ImageDraw.Draw(img)
    dr.ellipse((10, 60, 290, 240), outline="black", width=16)
    dr.rectangle((360, 80, 540, 220), outline="black", width=16)
    img.save(d / "s.png")
    run(d / "s.png", "2x1", ["ring", "box"], d / "o")
    for n in ("ring", "box"):
      t = (d / "o" / f"{n}.svg").read_text()
      assert t.count("Z") >= 2 and 'viewBox="0 0 100 100"' in t, t[:200]
      import io, resvg_py
      a = np.asarray(Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=t, width=100, height=100)))).getchannel("A"))
      assert a[2, 2] == 0 and a[50, 50] == 0, (n, a[2, 2], a[50, 50])  # 모서리·가운데는 비어 있어야 한다(선만 채움)
  assert check() == [], check()
  with tempfile.TemporaryDirectory() as d:
    preview(["cache", "database"], Path(d) / "p.png")
    assert Image.open(Path(d) / "p.png").size == (880, 440)
  g = use("cache", 10, 20, 200, "#FFC000")
  assert g.startswith('<g transform="translate(10 20) scale(2)"><path fill="#FFC000"') and len(g) > 500
  print("selftest ok")


if __name__ == "__main__":
  a = sys.argv[1:]
  if a == ["--selftest"]:
    selftest()
  elif a[:1] == ["trace"]:
    run(a[1], a[2], a[3].split(","), a[4])
  elif a[:1] == ["use"]:
    print(use(*a[1:6]))
  elif a[:1] == ["preview"]:
    preview(a[1].split(","), a[2])
  elif a[:1] == ["check"]:
    e = check()
    print("\n".join(e) or "ok")
    sys.exit(1 if e else 0)
  else:
    sys.exit(__doc__)
