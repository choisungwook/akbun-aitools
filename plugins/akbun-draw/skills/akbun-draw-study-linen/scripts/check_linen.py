# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow", "svgpathtools"]
# ///
"""linen 장면(spec.json + 포즈 SVG + 스틸)을 references/style.json 기준으로 숫자로 검사한다.

  uv run check_linen.py spec.json                     # spec·SVG 검사
  uv run check_linen.py spec.json --stills d          # 스틸의 자막 자리(y 900 아래)가 비었는지도 본다
  uv run check_linen.py spec.json --after-recording   # 녹음 맞춤 뒤: 끝 여유 하한을 0.5초로
  uv run check_linen.py --selftest

틀린 곳을 한 줄씩 출력하고, 하나라도 있으면 종료 코드 1.
"""
import argparse
import json
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageChops
from svgpathtools import parse_path

STYLE = json.loads((Path(__file__).resolve().parent.parent / "references" / "style.json").read_text())
BUILDS = ("data-fade", "data-draw", "data-move")
EPS = 0.005


def attr(el, name):
  m = re.search(rf"(?:^|;)\s*{name}\s*:\s*([^;]+)", el.get("style") or "")
  return (m.group(1).strip() if m else None) or el.get(name)


def num(v):
  m = re.fullmatch(r"\s*(-?[\d.]+)\s*(px)?\s*", v or "")
  return float(m.group(1)) if m else None


def color(v):
  """#RGB·#RRGGBB를 #RRGGBB 대문자로. 그 밖의 색 표기는 None."""
  v = v.strip()
  if re.fullmatch(r"#[0-9A-Fa-f]{3}", v):
    v = "#" + "".join(ch * 2 for ch in v[1:])
  return v.upper() if re.fullmatch(r"#[0-9A-Fa-f]{6}", v) else None


def inherited(el, name, parent):
  while el is not None:
    v = attr(el, name)
    if v:
      return v
    el = parent.get(el)
  return None


def check_svg(path, duration, gap, errs):
  root = ET.parse(path).getroot()
  parent = {c: p for p in root.iter() for c in p}
  palette = {v.upper() for v in STYLE["colors"].values()}
  mo = STYLE["motion"]
  W, H = STYLE["canvas"]["size"]
  if root.get("width") or root.get("height"):
    errs.append(f"{path.name} <svg>에 width·height 금지")
  windows = []
  for el in root.iter():
    tag = el.tag.split("}")[-1]
    where = f"{path.name} <{tag}>"
    for name in ("fill", "stroke", "stop-color"):
      v = attr(el, name)
      if v and v not in ("none", "transparent") and color(v) not in palette:
        errs.append(f"{where} {name} {v} 가 팔레트 밖")
    if attr(el, "filter") or tag in ("image", "linearGradient", "radialGradient", "filter"):
      errs.append(f"{where} 그라데이션·필터·이미지 금지")
    if tag == "rect":
      w, h, rx = num(el.get("width")), num(el.get("height")), num(el.get("rx") or "0")
      if w and h and w >= W and h >= H:
        errs.append(f"{where} 배경 사각형 금지(배경은 spec background)")
      if rx is not None and rx > 8:
        errs.append(f"{where} 모서리 rx {rx} > 8")
    sw = attr(el, "stroke-width")
    if sw and num(sw) not in STYLE["stroke_widths"]:
      errs.append(f"{where} stroke-width {sw} 는 {STYLE['stroke_widths']} 밖")
    da = attr(el, "stroke-dasharray")
    if da and da != "none" and " ".join(da.replace(",", " ").split()) not in STYLE["dasharray"]:
      errs.append(f"{where} stroke-dasharray {da} 는 {STYLE['dasharray']} 밖")
    if tag in ("text", "tspan"):
      fam = inherited(el, "font-family", parent)
      if not (fam or "").startswith(STYLE["font_family_prefix"]):
        errs.append(f"{where} font-family {fam} 는 Pretendard가 아님")
      fs = num(inherited(el, "font-size", parent))
      if fs is None or not any(lo <= fs <= hi for lo, hi in STYLE["font_sizes"].values()):
        errs.append(f"{where} font-size {fs} 는 {list(STYLE['font_sizes'].values())} 어느 범위에도 없음")
    if el.get("data-write"):
      errs.append(f"{where} data-write 금지")
    for name in BUILDS:
      if not el.get(name):
        continue
      t0, t1 = (float(v) for v in el.get(name).split()[:2])
      d = t1 - t0
      if name == "data-draw":
        if tag != "path":
          errs.append(f"{where} data-draw는 <path>에만")
          continue
        want = max(mo["draw_min"], parse_path(el.get("d")).length() / mo["draw_px_per_second"])
        if abs(d - want) > 0.05 + EPS:
          errs.append(f"{where} data-draw 길이 {d:.2f}초, 선 길이 기준 {want:.2f}초(±0.05)")
      else:
        lo, hi = mo["fade"] if name == "data-fade" else mo["move"]
        if not lo - EPS <= d <= hi + EPS:
          errs.append(f"{where} {name} 길이 {d:.2f}초는 {lo}~{hi} 밖")
      if t1 > duration - gap + EPS:
        errs.append(f"{where} {name} 끝 {t1:.2f}초가 장면 끝 {gap}초 전({duration - gap:.2f})보다 늦음")
      node, inside = parent.get(el), False
      while node is not None:  # 빌드 그룹 안의 빌드는 그룹 하나로 센다
        inside = inside or any(node.get(b) for b in BUILDS)
        node = parent.get(node)
      if not inside:
        windows.append((t0, t1))
  for s, _ in windows:  # 포즈는 이전 빌드를 같은 시각으로 다시 적으므로 포즈마다 세면 그 시점까지의 장면 전체다
    n = sum(1 for a, b in windows if a <= s + EPS and s + EPS < b)
    if n > mo["max_concurrent_builds"]:
      errs.append(f"{path.name} {s:.2f}초에 빌드 {n}개 동시 진행(최대 {mo['max_concurrent_builds']})")
      break


def drawn(png, background):
  """그림이 있는 픽셀을 255로 표시한 L 마스크. 투명 배경(MOV) 스틸은 알파로, 그 밖은 배경색과 16 넘게 다른 픽셀로 본다."""
  im = Image.open(png)
  if "A" in im.getbands() and im.getpixel((0, 0))[3] < 16:
    return im.getchannel("A").point(lambda a: 255 if a > 16 else 0)
  bg = Image.new("RGB", im.size, background)
  diff = ImageChops.difference(im.convert("RGB"), bg).split()
  return ImageChops.lighter(ImageChops.lighter(diff[0], diff[1]), diff[2]).point(lambda v: 255 if v > 16 else 0)


def check(spec_path, stills=None, after_recording=False):
  errs = []
  spec_path = Path(spec_path)
  spec, c = json.loads(spec_path.read_text()), STYLE["canvas"]
  gap = STYLE["motion"]["last_build_gap_after_recording" if after_recording else "last_build_gap"]
  if spec.get("size") != c["size"]:
    errs.append(f"spec size {spec.get('size')} != {c['size']}")
  if spec.get("drawings_per_second") != spec.get("fps"):
    errs.append("spec drawings_per_second 는 fps와 같아야 함")
  if (spec.get("background") or "").upper() != c["background"]:
    errs.append(f"spec background {spec.get('background')} != {c['background']}")
  for sc in spec["scenes"]:
    if sc["duration"] > STYLE["motion"]["max_scene"]:
      errs.append(f"장면 {sc['id']} 길이 {sc['duration']}초 > {STYLE['motion']['max_scene']}")
    if sc.get("camera"):
      errs.append(f"장면 {sc['id']} camera 금지(화면은 고정)")
    for pose in sc["poses"]:
      check_svg(spec_path.parent / pose["svg"], sc["duration"], gap, errs)
  if stills:
    pngs = sorted(Path(stills).glob("*.png"))
    last = {}  # 렌더러 스틸 이름은 NN_<장면 id>_<포즈 번호>.png. 장면마다 마지막 포즈만 화면 쓰기를 본다
    for png in pngs:
      last[png.stem.rsplit("_", 1)[0]] = png
    f = STYLE["frame_use"]
    for png in pngs:
      mask = drawn(png, c["background"])
      top = round(mask.height * STYLE["caption_zone_top"] / c["size"][1])
      bad = mask.crop((0, top, mask.width, mask.height)).histogram()[255]
      if bad > STYLE["caption_zone_tolerance_px"]:
        errs.append(f"{png.name} 자막 자리(y {STYLE['caption_zone_top']} 아래)에 그림 {bad}px")
      if png not in last.values():
        continue
      box = mask.crop((0, 0, mask.width, top)).getbbox()
      k = c["size"][0] / mask.width
      if not box:
        errs.append(f"{png.name} 그림이 없음")
        continue
      x0, y0, x1, y1 = (v * k for v in box)
      cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
      if not (f["center_x"][0] <= cx <= f["center_x"][1] and f["center_y"][0] <= cy <= f["center_y"][1]):
        errs.append(f"{png.name} 그림 묶음 중심 ({cx:.0f}, {cy:.0f})이 x {f['center_x']}, y {f['center_y']} 밖")
      if x1 - x0 < f["min_width"] and y1 - y0 < f["min_height"]:
        errs.append(f"{png.name} 그림 묶음 {x1 - x0:.0f}×{y1 - y0:.0f}px: 폭 {f['min_width']} 이상 또는 높이 {f['min_height']} 이상이어야 함")
  return errs


def selftest():
  with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    good = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" font-family="\'Pretendard\', sans-serif">'
            '<g data-fade="0 0.3"><circle cx="500" cy="400" r="80" fill="#D3C8F2" stroke="#4A42D8" stroke-width="2.5px"/>'
            '<text x="500" y="410" font-size="30" fill="#1c1612" data-fade="0 0.3">P<tspan font-size="20">x</tspan></text></g>'
            '<rect x="10" y="10" width="40" height="40" rx="8" fill="#FFF"/>'
            '<path d="M100 600 L940 600" stroke="#1C1612" stroke-width="2.5" stroke-dasharray="6 6" data-draw="0.5 1.2"/></svg>')
    bad = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920">'
           '<rect x="0" y="0" width="1920" height="1080" rx="12" fill="#FF0000" stroke="red" stroke-width="5" data-fade="0 1"/>'
           '<text x="10" y="10" font-family="Arial" font-size="45" data-write="0 1">x</text>'
           '<line x1="0" y1="0" x2="9" y2="9" stroke="#1C1612" stroke-width="2" data-draw="0 0.4"/>'
           '<path d="M0 0 L9 9" stroke="#1C1612" stroke-width="2" data-draw="0 0.4"/>'
           '<path d="M0 0 L9 9" stroke="#1C1612" stroke-width="2" data-draw="0 0.3"/>'
           '<path d="M0 0 L9 9" stroke="#1C1612" stroke-width="2" data-draw="2.2 2.5"/></svg>')
    (d / "good.svg").write_text(good)
    (d / "bad.svg").write_text(bad)
    base = {"size": [1920, 1080], "fps": 30, "drawings_per_second": 30, "background": "#F4ECE2"}
    (d / "good.json").write_text(json.dumps({**base, "scenes": [{"id": "a", "duration": 3, "poses": [{"svg": "good.svg", "at": 0}]}]}))
    (d / "bad.json").write_text(json.dumps({**base, "fps": 24, "scenes": [{"id": "b", "duration": 3, "camera": [{"at": 0}], "poses": [{"svg": "bad.svg", "at": 0}]}]}))
    (d / "stills").mkdir()
    im = Image.new("RGB", (1920, 1080), (0xF4, 0xEC, 0xE2))
    im.paste((0, 0, 0), (100, 100, 300, 200))
    im.save(d / "stills" / "01_a_1.png")  # 첫 포즈는 구석에 작아도 된다
    im.paste((0, 0, 0), (400, 300, 1500, 600))
    im.paste((0, 0, 0), (100, 950, 400, 952))
    im.save(d / "stills" / "01_a_2.png")  # 마지막 포즈: 화면 쓰기는 맞고 자막 자리만 틀림
    small = Image.new("RGB", (1920, 1080), (0xF4, 0xEC, 0xE2))
    small.paste((0, 0, 0), (100, 100, 400, 300))
    small.save(d / "stills" / "02_b_1.png")
    mov = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    mov.paste((0, 0, 0, 255), (500, 300, 1500, 600))
    mov.save(d / "stills" / "03_c_1.png")
    got = check(d / "good.json", d / "stills")
    assert got[0] == "01_a_2.png 자막 자리(y 900 아래)에 그림 600px", got
    assert any("02_b_1.png 그림 묶음 중심 (250, 200)" in e for e in got) and any("02_b_1.png 그림 묶음 300×200px" in e for e in got), got
    assert len(got) == 3, got
    errs = "\n".join(check(d / "bad.json"))
    for want in ("#FF0000", "stroke red", "stroke-width 5", "width·height", "배경 사각형", "rx 12", "Arial", "font-size 45",
                 "data-write", "data-draw는 <path>에만", "data-fade 길이 1.00", "동시 진행", "2.50초", "drawings_per_second", "camera"):
      assert want in errs, (want, errs)
    assert "2.50초" not in "\n".join(check(d / "bad.json", after_recording=True))
  print("selftest ok")


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("spec", nargs="?")
  p.add_argument("--stills")
  p.add_argument("--after-recording", action="store_true")
  p.add_argument("--selftest", action="store_true")
  a = p.parse_args()
  if a.selftest:
    selftest()
    sys.exit(0)
  errs = check(a.spec, a.stills, a.after_recording)
  print("\n".join(errs) or "ok")
  sys.exit(1 if errs else 0)
