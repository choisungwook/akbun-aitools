"""장면 SVG를 왁스 크레용 그림으로 바꾸고, 선 끓음(boil) 포즈와 render_doodle.py용 spec.json을 만든다.

모델은 장면마다 필터 없는 SVG 한 장을 쓴다. 이 스크립트가 맨 위층 <text>를 뺀 그림 전체를
<g filter="url(#wax)"> 하나로 감싸고(필터를 그림마다 한 번만 돌려 빠르고, 얇은 선도 잘리지 않는다),
맨 위층 <text>는 그 뒤에 filter="url(#hand)"로 둔다. boil이 0보다 크면 필터 seed만 다른 SVG 3장을 만들어
1/boil초마다 번갈아 보이게 spec의 poses를 채운다. 필터 수치는 캔버스 짧은 변 1080px 기준이며
짧은 변 길이에 비례해 늘이거나 줄인다.

plan.json(경로는 plan 기준 상대 경로):

  {"size": [1920, 1080], "fps": 24,
   "scenes": [{"id": "lookup", "svg": "lookup.svg", "duration": 8.0, "boil": 6,
               "camera": [{"at": 0, "zoom": 1}, {"at": 8, "zoom": 1.04, "ease": "linear"}]}]}

  python3 wax_svg.py plan.json            # plan 옆에 <id>_b1.svg… 와 spec.json
  python3 wax_svg.py --selftest
"""
import json
import math
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
TEXT = f"{{{SVG_NS}}}text"

PALETTE = {
  "PAPER": "#EAE0D5", "LINE": "#332B2C", "SHADOW": "#214544", "GRAPHITE": "#8F8A80", "CREAM": "#F3EEE6",
  "ORANGE": "#D87E00", "RED": "#C62406", "TEAL": "#3D9080", "BLUE": "#2F68B5", "PURPLE": "#5A3DB0", "BROWN": "#7F4A2C",
}
DPS = 24  # 초당 그림 수. 24fps와 같아 움직임이 끊기지 않는다. 선 끓음 속도는 boil이 따로 정한다
BOILS = {0, 4, 6}  # DPS의 약수만. 0이면 끓지 않는다
VARIANTS = 3
GRAIN = 0.02
MAX_LABELS = 3
MAX_CHARS = 16
COLOR_KEYS = ("fill", "stroke", "stop-color", "color")
BANNED_ATTRS = ("filter", "style", "opacity", "fill-opacity", "stroke-opacity", "width", "height")
BANNED = ("defs", "filter", "image", "linearGradient", "radialGradient", "pattern", "mask", "clipPath", "style")


def defs(seed, unit):
  """unit = 짧은 변 / 1080. 주파수는 길이의 역수라 unit으로 나누고, 변위는 unit을 곱한다."""
  f = lambda v: f"{v / unit:.5g}"
  s = lambda v: f"{v * unit:.3g}"
  return f"""<defs xmlns="{SVG_NS}">
<filter id="wax" filterUnits="userSpaceOnUse" x="-5%" y="-5%" width="110%" height="110%">
<feTurbulence type="fractalNoise" baseFrequency="{f(0.02)}" numOctaves="2" seed="{seed}" result="wob"/>
<feDisplacementMap in="SourceGraphic" in2="wob" scale="{s(5)}" xChannelSelector="R" yChannelSelector="G" result="edge"/>
<feTurbulence type="fractalNoise" baseFrequency="{f(0.4)} {f(0.06)}" numOctaves="2" seed="{seed + 10}" result="streak"/>
<feColorMatrix in="streak" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -1.6 1.55" result="streakMask"/>
<feComposite in="edge" in2="streakMask" operator="in" result="waxed"/>
<feTurbulence type="fractalNoise" baseFrequency="{f(0.3)}" numOctaves="1" seed="{seed + 20}" result="speck"/>
<feColorMatrix in="speck" type="matrix" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 -4 3.1" result="speckMask"/>
<feComposite in="waxed" in2="speckMask" operator="in"/>
</filter>
<filter id="hand" x="-10%" y="-30%" width="120%" height="160%">
<feTurbulence type="fractalNoise" baseFrequency="{f(0.02)}" numOctaves="1" seed="{seed + 30}" result="wob"/>
<feDisplacementMap in="SourceGraphic" in2="wob" scale="{s(5)}" xChannelSelector="R" yChannelSelector="G"/>
</filter>
</defs>"""


def check(root, name, size):
  """모델이 쓴 SVG가 이 스타일의 계약을 지키는지 본다. 어긋난 곳 목록을 돌려준다."""
  allowed = {v.upper() for v in PALETTE.values()}
  errors = []
  try:
    box = [float(v) for v in root.get("viewBox", "").replace(",", " ").split()]
  except ValueError:
    box = []
  if box != [0, 0, *map(float, size)]:
    errors.append(f"{name}: viewBox는 '0 0 {size[0]} {size[1]}'(plan size)여야 함 ({root.get('viewBox')})")
  labels = [el for el in root if el.tag == TEXT]
  if len(labels) > MAX_LABELS:
    errors.append(f"{name}: 글자 라벨 {len(labels)}개, {MAX_LABELS}개까지")
  for el in labels:
    text = "".join(el.itertext())
    if len(text) > MAX_CHARS:
      errors.append(f"{name}: 라벨 '{text}' {len(text)}자, {MAX_CHARS}자까지(공백 포함)")
  for parent in root.iter():
    for el in parent:
      if el.tag == TEXT and parent is not root:
        errors.append(f"{name}: <text>는 <svg> 바로 아래에만(그룹 안 글자는 크레용 필터에 뭉개짐)")
  for el in root.iter():
    tag = el.tag.split("}")[-1]
    if tag in BANNED:
      errors.append(f"{name}: <{tag}> 금지(필터는 스크립트가 넣고, 그라데이션·이미지·마스크는 쓰지 않음)")
    for key in BANNED_ATTRS:
      if el.get(key) is not None and not (tag != "svg" and key in ("width", "height")):
        errors.append(f"{name}: <{tag}>의 {key} 속성 금지(필터는 스크립트가 넣고, 색은 속성으로만, 투명도는 쓰지 않음)")
    for key in COLOR_KEYS:
      value = el.get(key)
      if value is not None and value.strip().upper() not in allowed | {"NONE"}:
        errors.append(f"{name}: 팔레트 밖 색 {key}={value}")
  return errors


def waxed(root, seed, unit):
  out = ET.Element(root.tag, root.attrib)
  out.append(ET.fromstring(defs(seed, unit)))
  group = ET.SubElement(out, f"{{{SVG_NS}}}g", {"filter": "url(#wax)"})
  labels = []
  for el in root:
    (labels if el.tag == TEXT else group).append(el)
  for el in labels:
    el.set("filter", "url(#hand)")
    out.append(el)
  return out


def build(plan_path):
  plan_path = Path(plan_path)
  plan = json.loads(plan_path.read_text())
  base = plan_path.parent
  size = plan.get("size", [1920, 1080])
  fps = plan.get("fps", 24)
  if fps % DPS:
    raise ValueError(f"fps({fps})는 {DPS}의 배수여야 함")
  unit = min(size) / 1080
  scenes, errors = [], []
  for scene in plan["scenes"]:
    boil = scene.get("boil", 0)
    root = ET.parse(base / scene["svg"]).getroot()
    errors += check(root, scene["svg"], size)
    if boil not in BOILS:
      errors.append(f"{scene['id']}: boil은 {sorted(BOILS)} 중 하나")
      continue
    files = []
    for k in range(VARIANTS if boil else 1):
      name = f"{scene['id']}_b{k + 1}.svg"
      (base / name).write_text(ET.tostring(waxed(ET.fromstring(ET.tostring(root)), 1 + k * 7, unit), encoding="unicode"))
      files.append(name)
    count = math.ceil(scene["duration"] * boil - 1e-9) if boil else 1
    poses = [{"svg": files[i % len(files)], "at": round(i / boil, 4) if boil else 0} for i in range(count)]
    out = {"id": scene["id"], "duration": scene["duration"], "poses": poses}
    if scene.get("camera"):
      out["camera"] = scene["camera"]
    scenes.append(out)
  if errors:
    raise ValueError("\n".join(errors))
  spec = {"size": size, "fps": fps, "drawings_per_second": DPS, "background": PALETTE["PAPER"], "grain": GRAIN, "scenes": scenes}
  (base / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1))
  return spec


def selftest():
  ok_svg = (f'<svg xmlns="{SVG_NS}" viewBox="0 0 1080 1920"><rect width="10" height="10" fill="#D87E00"/>'
            '<text x="5" y="50" fill="#332B2C">캐시 8ms</text><path d="M0 0 L9 9" stroke="#214544"/></svg>')
  with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    (d / "a.svg").write_text(ok_svg)
    (d / "plan.json").write_text(json.dumps({"size": [1080, 1920], "scenes": [
      {"id": "a", "svg": "a.svg", "duration": 2.0, "boil": 6}, {"id": "b", "svg": "a.svg", "duration": 1.5}]}))
    spec = build(d / "plan.json")
    a, b = spec["scenes"]
    assert len(a["poses"]) == 12 and a["poses"][1] == {"svg": "a_b2.svg", "at": 0.1667}, a["poses"][:2]
    assert a["poses"][3]["svg"] == "a_b1.svg"
    assert b["poses"] == [{"svg": "b_b1.svg", "at": 0}]
    seeds = {re.search(r'seed="(\d+)"', (d / f"a_b{k}.svg").read_text()).group(1) for k in (1, 2, 3)}
    assert len(seeds) == 3, seeds
    out = ET.parse(d / "a_b1.svg").getroot()
    kids = [el.tag.split("}")[-1] for el in out]
    assert kids == ["defs", "g", "text"], kids  # 글자는 크레용 그룹 밖, 맨 위
    assert [el.tag.split("}")[-1] for el in out[1]] == ["rect", "path"]  # 나머지 순서 유지
    assert out[2].get("filter") == "url(#hand)" and 'scale="5"' in (d / "a_b1.svg").read_text()

    bad = ok_svg.replace("#D87E00", "#00FF00").replace('<rect ', '<circle r="3" fill="white" opacity="0.5"/><line style="fill:#D87E00"/><rect ').replace('<rect ', '<rect filter="url(#blur)" ').replace(
      '<path d', '<g><text>안쪽</text></g><text> 앞뒤 공백까지 세면 열일곱자 </text><path d')
    (d / "bad.svg").write_text(bad.replace('viewBox="0 0 1080 1920"', 'viewBox="0 0 1080 1920" width="1080"'))
    (d / "plan.json").write_text(json.dumps({"scenes": [{"id": "x", "svg": "bad.svg", "duration": 1, "boil": 5},
                                                         {"id": "y", "svg": "bad.svg", "duration": 1}]}))
    try:
      build(d / "plan.json")
      raise AssertionError("틀린 plan이 통과함")
    except ValueError as e:
      msg = str(e)
      for part in ("boil", "#00FF00", "filter 속성", "그룹 안", "자까지", "viewBox", "width 속성", "fill=white", "opacity 속성", "style 속성"):
        assert part in msg, (part, msg)
  print("selftest ok")


if __name__ == "__main__":
  if sys.argv[1:] == ["--selftest"]:
    selftest()
  elif len(sys.argv) == 2:
    spec = build(sys.argv[1])
    print(json.dumps({"scenes": len(spec["scenes"]), "poses": sum(len(s["poses"]) for s in spec["scenes"])}))
  else:
    sys.exit(__doc__)
