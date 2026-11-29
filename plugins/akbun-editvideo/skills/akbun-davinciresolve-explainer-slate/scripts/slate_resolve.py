# /// script
# requires-python = ">=3.12"
# dependencies = ["resvg-py", "numpy", "pillow", "svgpathtools"]
# ///
"""akbun-draw-study-slate 장면(spec.json + 포즈 SVG)을 Resolve Fusion comp로 바꾼다.

  uv run slate_resolve.py build spec.json out/ [--fps 30]   # out/<장면 id>.comp, out/<장면 id>_layers/
  uv run slate_resolve.py ref spec.json <장면 id> <초> ref.png  # 같은 시각의 렌더러 기준 프레임
  uv run slate_resolve.py diff resolve.png ref.png            # 평균 픽셀 차이(0~255), 2 넘으면 종료 코드 1
  uv run slate_resolve.py --selftest

- 포즈 SVG의 맨 바깥 요소 하나 = 단위 하나. 이어지는 포즈에서 글자 그대로 같은 요소는 같은 단위다.
- 단위의 <text>는 Text+ 노드(Inspector에서 글자를 고친다), 나머지 그림은 투명 레이어 PNG다.
- data-fade·data-show는 MultiMerge Blend 표현식, data-draw는 그려지는 PNG 시퀀스 + TimeStretcher,
  data-move는 Transform 표현식이다. 시각은 모두 Timing 노드의 At{n}(초)을 본다.
"""
import argparse, copy, importlib.util, json, math, sys, tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

SKILL = Path(__file__).resolve().parents[1]
RENDER = SKILL.parents[2] / "akbun-draw/skills/akbun-draw-motion-doodle/scripts/render_doodle.py"
NS = "{http://www.w3.org/2000/svg}"
W, H = 1920, 1080
TEXT_SIZE = 1 / 1280         # Text+ Size = px × TEXT_SIZE. 21.1.1 실측: 1/1920이면 SVG보다 1.5배 작게 나옴
BASELINE = 0.0               # 기준선 → Text+ 아래 정렬 Center.y 보정(글자 크기 배수, 실측)
STYLE = {700: "Bold", 600: "SemiBold", 500: "Medium"}
ANCHOR = {"start": -1, "middle": 0, "end": 1}
TIMED = ("data-show", "data-fade", "data-draw", "data-move")
ET.register_namespace("", "http://www.w3.org/2000/svg")


def renderer():
  spec = importlib.util.spec_from_file_location("render_doodle", RENDER)
  mod = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(mod)
  return mod


def esc(text):
  return text.replace("\\", "\\\\").replace('"', '\\"')


def rgb(hexcolor):
  h = hexcolor.lstrip("#")
  h = "".join(c * 2 for c in h) if len(h) == 3 else h
  return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def inherited(el, parent, name, default=None):
  while el is not None:
    if el.get(name):
      return el.get(name)
    el = parent.get(el)
  return default


def units(scene, base):
  """포즈를 훑어 단위 목록을 만든다. 단위 = (요소, 첫 포즈 시각, 끝 시각)."""
  poses = sorted(scene["poses"], key=lambda p: p["at"])
  ends = [p["at"] for p in poses[1:]] + [scene["duration"]]
  found = []
  for i, pose in enumerate(poses):
    root = ET.parse(base / pose["svg"]).getroot()
    for child in root:
      sig = ET.tostring(child)
      prev = next((u for u in found if u["sig"] == sig and u["last"] == i - 1), None)
      if prev:
        prev["last"], prev["end"] = i, ends[i]
      else:
        found.append({"sig": sig, "el": child, "root": root, "last": i, "start": pose["at"], "end": ends[i]})
  return found


def timing(el):
  inner = [e for e in el.iter() if e is not el and any(e.get(a) for a in TIMED)]
  if inner:
    sys.exit(f"error: 시간 속성은 SVG 맨 바깥 요소에만 둔다: <{inner[0].tag.replace(NS, '')}>")
  for name in TIMED:
    if el.get(name):
      return name, [float(v) for v in el.get(name).split()]
  return None, []


def wrap(root, el):
  svg = ET.Element(root.tag, {k: v for k, v in root.attrib.items()})
  svg.append(el)
  return svg


def strip(el):
  el = copy.deepcopy(el)
  for name in TIMED:
    el.attrib.pop(name, None)
  for parent in list(el.iter()):
    for child in list(parent):
      if child.tag == NS + "text":
        parent.remove(child)
  return None if el.tag == NS + "text" else el


def has_paint(el):
  return el is not None and any(e.tag != NS + "g" for e in el.iter())


def png(rd, svg, path, t=1e9):
  data = rd.rasterize(rd.at_time(svg, t), (W, H), None)
  Image.fromarray(data.astype("uint8"), "RGBA").save(path)


def textplus(name, el, parent, root):
  pmap = {**parent, **{c: p for p in root.iter() for c in p}}
  size = float(inherited(el, pmap, "font-size", "24"))
  weight = int(inherited(el, pmap, "font-weight", "500"))
  fill = inherited(el, pmap, "fill", "#FFFFFF")
  anchor = ANCHOR[inherited(el, pmap, "text-anchor", "start")]
  font = inherited(el, pmap, "font-family", "Pretendard").split(",")[0].strip().strip("'\"")
  font = "Pretendard" if font in ("sans-serif", "monospace", "serif") else font
  style = STYLE.get(weight, "Regular") if font == "Pretendard" else ("Bold" if weight >= 700 else "Regular")
  text = esc("".join(el.itertext()))
  x, y = float(el.get("x", 0)), float(el.get("y", 0)) + BASELINE * size
  r, g, b = rgb(fill)
  return (f'["{name}"] = TextPlus {{ Inputs = {{ Width = Input {{ Value = {W}, }}, Height = Input {{ Value = {H}, }}, '
          f'UseFrameFormatSettings = Input {{ Value = 1, }}, StyledText = Input {{ Value = "{text}", }}, '
          f'Font = Input {{ Value = "{font}", }}, Style = Input {{ Value = "{style}", }}, '
          f'Size = Input {{ Value = {size * TEXT_SIZE:.6f}, }}, Center = Input {{ Value = {{ {x / W:.6f}, {1 - y / H:.6f} }}, }}, '
          f'HorizontalJustificationNew = Input {{ Value = 3, }}, HorizontalLeftCenterRight = Input {{ Value = {anchor}, }}, '
          f'VerticalJustificationNew = Input {{ Value = 3, }}, VerticalTopCenterBottom = Input {{ Value = 1, }}, '
          f'Red1 = Input {{ Value = {r:.4f}, }}, Green1 = Input {{ Value = {g:.4f}, }}, Blue1 = Input {{ Value = {b:.4f}, }}, }}, }},')


def loader(name, file, frames, length=1):
  return (f'["{name}"] = Loader {{ Clips = {{ Clip {{ ID = "Clip1", Filename = "{file}", FormatID = "PNGFormat", StartFrame = {0 if length > 1 else -1}, '
          f'Length = {length}, Multiframe = {"true" if length > 1 else "false"}, LengthSetManually = true, TrimIn = 0, TrimOut = {length - 1}, ExtendFirst = 0, ExtendLast = {frames}, Loop = 0, '
          f'AspectMode = 0, Depth = 0, TimeCode = 0, GlobalStart = 0, GlobalEnd = {length - 1} }} }}, '
          f'Inputs = {{ ["Clip1.PNGFormat.PostMultiply"] = Input {{ Value = 1, }}, }}, }},')


def build(spec_path, out, fps):
  rd, spec_path, out = renderer(), Path(spec_path), Path(out)
  spec = json.loads(spec_path.read_text())
  for scene in spec["scenes"]:
    sid, frames = scene["id"], round(scene["duration"] * fps)
    d = (out / f"{sid}_layers").resolve()
    d.mkdir(parents=True, exist_ok=True)
    rs = "comp.RenderStart"
    tools, layers, uc, vals, inst = [], [], [], [], []
    for n, u in enumerate(units(scene, spec_path.parent), 1):
      el, root = u["el"], u["root"]
      parent = {c: p for p in root.iter() for c in p}
      kind, win = timing(el)
      at = win[0] if win else u["start"]
      start = f"({rs} + Timing.At{n} * {fps})"
      vis = f"iif(time >= {rs} + {u['start']} * {fps} and time < {rs} + {u['end']} * {fps}, 1, 0)"
      grow = "1"
      if kind == "data-fade":
        grow = f"min(1, max(0, (time - {start}) / ({win[1] - win[0]} * {fps})))"
      elif kind in ("data-show", "data-draw"):
        grow = f"iif(time >= {start}, 1, 0)"
      blend = f"Timing.On{n} * {vis} * {grow}"
      outs = []
      body = strip(el)
      if has_paint(body):
        if kind == "data-draw":  # 그려지는 과정을 프레임마다 뽑아 TimeStretcher로 시작 시각에 붙인다
          length = max(2, round((win[1] - win[0]) * fps) + 1)
          seq = d / f"u{n:02d}"
          seq.mkdir(exist_ok=True)
          drawn = copy.deepcopy(el)
          for f in range(length):
            png(rd, wrap(root, drawn), seq / f"draw_{f:04d}.png", win[0] + (win[1] - win[0]) * f / (length - 1))
          tools.append(loader(f"그림_{n:02d}", seq / "draw_0000.png", frames, length))
          tools.append(f'["그리기_{n:02d}"] = TimeStretcher {{ Inputs = {{ SourceTime = Input {{ Expression = "max(0, min({length - 1}, time - {start}))", }}, '
                       f'Input = Input {{ SourceOp = "그림_{n:02d}", Source = "Output", }}, }}, }},')
          outs.append(f"그리기_{n:02d}")
        else:
          png(rd, wrap(root, body), d / f"u{n:02d}.png")
          tools.append(loader(f"그림_{n:02d}", d / f"u{n:02d}.png", frames))
          outs.append(f"그림_{n:02d}")
      for k, t in enumerate([e for e in el.iter() if e.tag == NS + "text"], 1):
        tools.append(textplus(f"글자_{n:02d}_{k}", t, parent, root))
        outs.append(f"글자_{n:02d}_{k}")
      if kind == "data-move":  # Pivot (cx, cy) 기준 s배, Center는 0.5가 제자리라 0.5 + 이동량, smoothstep
        t0, t1, dx, dy, s, cx, cy = win
        q = f"min(1, max(0, (time - {start}) / ({t1 - t0} * {fps})))"
        e = f"({q})*({q})*(3 - 2*({q}))"
        for i, src in enumerate(outs):
          tools.append(f'["이동_{n:02d}_{i}"] = Transform {{ Inputs = {{ Pivot = Input {{ Value = {{ {cx / W:.6f}, {1 - cy / H:.6f} }}, }}, '
                       f'Center = Input {{ Expression = "Point(0.5 + {dx / W:.6f} * {e}, 0.5 - {dy / H:.6f} * {e})", }}, '
                       f'Size = Input {{ Expression = "1 + ({s} - 1) * {e}", }}, Input = Input {{ SourceOp = "{src}", Source = "Output", }}, }}, }},')
          outs[i] = f"이동_{n:02d}_{i}"
      label = esc(el.get("id") or "".join(el.itertext()).strip()[:12] or f"그림 {n}")
      for src in outs:
        layers.append((src, blend, f"{n:02d} {label}"))
      uc += [f'On{n} = {{ LINKS_Name = "보이기 · {n:02d} {label}", LINKID_DataType = "Number", INPID_InputControl = "CheckboxControl", INP_Default = 1, INP_Integer = true, CBC_TriState = false, ICS_ControlPage = "Controls", }},',
             f'At{n} = {{ LINKS_Name = "등장 시점(초) · {n:02d} {label}", LINKID_DataType = "Number", INPID_InputControl = "SliderControl", INP_Default = {at}, INP_MinScale = 0, INP_MaxScale = {scene["duration"]}, INP_MinAllowed = -1, INP_MaxAllowed = 100, ICS_ControlPage = "Controls", }},']
      vals += [f"On{n} = Input {{ Value = 1, }},", f"At{n} = Input {{ Value = {at}, }},"]
      inst += [(f"On{n}", f"보이기 · {n:02d} {label}", 1), (f"At{n}", f"등장 시점(초) · {n:02d} {label}", at)]
    bg = rgb(spec["background"])
    tools.append(f'["배경"] = Background {{ Inputs = {{ Width = Input {{ Value = {W}, }}, Height = Input {{ Value = {H}, }}, '
                 f'TopLeftRed = Input {{ Value = {bg[0]:.4f}, }}, TopLeftGreen = Input {{ Value = {bg[1]:.4f}, }}, TopLeftBlue = Input {{ Value = {bg[2]:.4f}, }}, TopLeftAlpha = Input {{ Value = 1, }}, }}, }},')
    mm = ['Background = Input { SourceOp = "배경", Source = "Output", },']
    for i, (src, blend, name) in enumerate(layers, 1):
      mm += [f'["Layer{i}.Foreground"] = Input {{ SourceOp = "{src}", Source = "Output", }},',
             f'["Layer{i}.Blend"] = Input {{ Expression = "{blend}", }},', f'LayerName{i} = Input {{ Value = "{name}", }},']
    order = ", ".join(str(i) for i in range(1, len(layers) + 1))
    tools.append(f'["레이어_목록"] = MultiMerge {{ Inputs = {{ LayerOrder = Input {{ Value = ScriptVal {{ {{ [0] = {order} }} }}, }}, {" ".join(mm)} }}, }},')
    tools.append(f'Timing = Background {{ CtrlWZoom = false, Inputs = {{ Width = Input {{ Value = {W}, }}, Height = Input {{ Value = {H}, }}, {" ".join(vals)} }}, UserControls = ordered() {{ {" ".join(uc)} }}, }},')
    tools = [t[:-2] + f" ViewInfo = OperatorInfo {{ Pos = {{ {110 * (i // 30)}, {33 * (i % 30)} }} }}, }}," for i, t in enumerate(tools)]  # API로 만든 노드는 위치가 없어 격자에 놓는다
    ii = " ".join(f'Input{i} = InstanceInput {{ SourceOp = "Timing", Source = "{k}", Name = "{nm}", Default = {dv}, }},' for i, (k, nm, dv) in enumerate(inst, 1))
    macro = (f'Template = MacroOperator {{ CtrlWZoom = false, Inputs = ordered() {{ {ii} }}, Outputs = {{ MainOutput1 = InstanceOutput {{ SourceOp = "레이어_목록", Source = "Output", }}, }}, '
             f'ViewInfo = GroupInfo {{ Pos = {{ 0, 0 }} }}, Tools = ordered() {{ {chr(10).join(tools)} }}, }},\n'
             '\t\tMediaOut1 = Saver { Inputs = { Index = Input { Value = "0", }, Input = Input { SourceOp = "레이어_목록", Source = "Output", }, }, ViewInfo = OperatorInfo { Pos = { 550, 0 } }, }')
    (out / f"{sid}.comp").write_text(COMP.format(last=frames - 1, tools=macro, fps=fps))
    print(f"comp {out / f'{sid}.comp'} frames {frames} units {len(inst) // 2} layers {len(layers)}")


COMP = """Composition {{
\tCurrentTime = 0,
\tRenderRange = {{ 0, {last} }},
\tGlobalRange = {{ 0, {last} }},
\tCurrentID = 2,
\tHiQ = true,
\tPlaybackUpdateMode = 0,
\tVersion = "DaVinci Resolve Studio 21.1.1.0010",
\tSavedOutputs = 0,
\tHeldTools = 0,
\tDisabledTools = 0,
\tLockedTools = 0,
\tAudioOffset = 0,
\tResumable = true,
\tOutputClips = {{
\t}},
\tCustomData = {{
\t\tTEMPLATE_ID = "Fusion Generator"
\t}},
\tTools = {{
\t\t{tools}
\t}},
\tFrames = {{
\t}},
\tPrefs = {{
\t\tComp = {{
\t\t\tFrameFormat = {{ Rate = {fps}, GuideRatio = 1.77777777777778, DepthFull = 3, DepthPreview = 3, DepthInteractive = 3, }},
\t\t\tUnsorted = {{ GlobalEnd = {last} }},
\t\t}}
\t}},
}}
"""


def ref(spec_path, sid, t, out):
  rd, spec_path = renderer(), Path(spec_path)
  spec = json.loads(spec_path.read_text())
  scene = next(s for s in spec["scenes"] if s["id"] == sid)
  pose = max((p for p in scene["poses"] if p["at"] <= t + 1e-6), key=lambda p: p["at"])
  rgba = rd.flatten(rd.rasterize(rd.at_time(ET.parse(spec_path.parent / pose["svg"]).getroot(), t), (W, H), None), spec["background"])
  Image.fromarray(rgba.clip(0, 255).astype("uint8")).convert("RGB").save(out)


def diff(a, b):
  import numpy as np
  x, y = (np.asarray(Image.open(p).convert("RGB").resize((W, H)), dtype=float) for p in (a, b))
  return float(np.abs(x - y).mean())


def selftest():
  with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" font-family="\'Pretendard\', sans-serif">'
    box = '<g data-fade="0.3 0.55"><rect x="200" y="520" width="300" height="140" fill="#FFC000"/><text x="350" y="600" text-anchor="middle" font-size="28" font-weight="700" fill="#000">App "1"</text></g>'
    line = '<path d="M500 560 L790 560" fill="none" stroke="#FFFFFF" stroke-width="3" data-draw="1.0 1.3"/>'
    (d / "a.svg").write_text(head + box + line + "</svg>")
    (d / "b.svg").write_text(head + box + line + '<text x="66" y="112" font-size="56" fill="#EBEBEB" data-move="2 2.6 0 -40 1 66 100">헤더</text><text x="9" y="9" font-family="\'D2Coding\', monospace" font-size="24">$ ls</text></svg>')
    (d / "spec.json").write_text(json.dumps({"size": [W, H], "fps": 30, "drawings_per_second": 30, "background": "#252525",
                                             "scenes": [{"id": "s", "duration": 4, "poses": [{"svg": "a.svg", "at": 0}, {"svg": "b.svg", "at": 1.5}]}]}))
    build(d / "spec.json", d / "out", 30)
    comp = (d / "out" / "s.comp").read_text()
    for want in ('TextPlus', 'StyledText = Input { Value = "App \\"1\\""', 'Style = Input { Value = "Bold"', 'TimeStretcher', 'max(0, min(9, time',
                 'Point(0.5 + 0.000000 * ', '0.5 - -0.037037 * ', 'Pivot = Input { Value = { 0.034375, 0.907407 }', 'Timing.At3', 'Font = Input { Value = "D2Coding", }, Style = Input { Value = "Regular"', 'time < comp.RenderStart + 4 * 30', 'time >= comp.RenderStart + 1.5 * 30', '["Layer4.Blend"]', 'Template = MacroOperator'):
      assert want in comp, want
    assert comp.count("= Loader") == 2 and len(list((d / "out" / "s_layers" / "u02").glob("draw_*.png"))) == 10
    first = Image.open(d / "out" / "s_layers" / "u02" / "draw_0000.png").getchannel("A").getbbox()
    last = Image.open(d / "out" / "s_layers" / "u02" / "draw_0009.png").getchannel("A").getbbox()
    assert first is None and last[2] - last[0] >= 285, (first, last)
    (d / "c.svg").write_text(head + '<g data-fade="0 0.3"><rect x="0" y="0" width="9" height="9" fill="#FFF" data-show="0.1"/></g></svg>')
    (d / "spec2.json").write_text(json.dumps({"background": "#252525", "scenes": [{"id": "x", "duration": 2, "poses": [{"svg": "c.svg", "at": 0}]}]}))
    try:
      build(d / "spec2.json", d / "out2", 30)
      raise AssertionError("중첩 시간 속성이 통과함")
    except SystemExit as e:
      assert "맨 바깥" in str(e)
    ref(d / "spec.json", "s", 3.9, d / "r.png")
    Image.open(d / "r.png").save(d / "r2.png")
    assert diff(d / "r.png", d / "r2.png") == 0 and diff(d / "r.png", d / "out" / "s_layers" / "u01.png") > 2
  print("selftest ok")


if __name__ == "__main__":
  ap = argparse.ArgumentParser()
  ap.add_argument("cmd", nargs="?", choices=["build", "ref", "diff"])
  ap.add_argument("args", nargs="*")
  ap.add_argument("--fps", type=int, default=30, help="타임라인 fps(정수)")
  ap.add_argument("--selftest", action="store_true")
  a = ap.parse_args()
  if a.selftest:
    selftest()
  elif a.cmd == "build":
    build(*a.args, a.fps)
  elif a.cmd == "ref":
    ref(a.args[0], a.args[1], float(a.args[2]), a.args[3])
  else:
    v = diff(*a.args)
    print(f"mean abs diff {v:.3f}")
    sys.exit(1 if v > 2 else 0)
