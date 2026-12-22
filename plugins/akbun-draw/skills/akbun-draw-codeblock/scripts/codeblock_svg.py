# /// script
# requires-python = ">=3.12"
# dependencies = ["pygments"]
# ///
"""spec.json 하나로 '어두운 코드블럭 + 오른쪽 아키텍처 패널 + 핵심 코드에서 패널 노드로 가는 화살표' SVG를 만든다.

코드 줄(문법 색·좌표)은 akbun-draw-code-window-lilac의 code_svg.py(night 테마)가 만든다. 이 스크립트는 창 틀, 강조 블록,
아키텍처 패널(노드·묶음·연결선), 포인터 화살표를 그리고 spec을 검사한다. 좌표는 모두 code_svg.py가 낸 줄 좌표로 계산한다.

  uv run --no-project --python 3.12 codeblock_svg.py spec.json out.svg
  uv run --no-project --python 3.12 codeblock_svg.py spec.json out.svg --png out.png   # chromium이 있으면 PNG도
  uv run --no-project --python 3.12 codeblock_svg.py --selftest
"""
import argparse
import importlib.util
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

_CODE_SVG = Path(__file__).resolve().parents[2] / "akbun-draw-code-window-lilac" / "scripts" / "code_svg.py"
_spec = importlib.util.spec_from_file_location("code_svg", _CODE_SVG)
code_svg = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(code_svg)

STYLE = {
  "canvas": "#0E1013",
  "window": "#17191D",
  "window_bar": "#1F2227",
  "dots": ("#FF5F57", "#FEBC2E", "#28C840"),
  "title": "#F2F2EE",
  "highlight": "#474A3B",
  "panel": "#FFFFFF",
  "panel_inner": "#F5F5F3",
  "ink": "#232323",
  "group": "#E4E5E8",
  "pointer": "#79C267",
  "fills": {"blue": "#B7DAF7", "sand": "#E8DDD4", "yellow": "#F9E59A", "orange": "#EFA752",
            "purple": "#E2C5F4", "green": "#CBEEC2", "gray": "#E4E5E8"},
}
MONO = "'D2Coding', monospace"
SANS = "'Pretendard', 'Noto Sans KR', sans-serif"
PAD = 56          # 캔버스 가장자리 여백(패널 있음)
PAD_SOLO = 40     # 코드 창만 그릴 때 가장자리 여백
TITLE = 56        # 제목 글자 px(패널 있음)
TITLE_SOLO = 44   # 코드 창만 그릴 때 제목 글자 px
BAR = 56          # 창 제목줄 높이
CODE_PAD = 44     # 창 안쪽 좌우 여백
GAP = 48          # 코드 창과 패널 사이
PANEL_INSET = 12  # 흰 바깥 판과 안쪽 테두리 사이
LABEL = 24        # 노드 글자 크기
EDGE_LABEL = 20


def text_width(text, size):
  return sum(1.0 if unicodedata.east_asian_width(c) in "WF" else 0.5 for c in text) * size


def title_width(text, size):
  """Pretendard Bold 폭 추정(렌더 결과로 맞춘 값, 실제보다 조금 넓다): 한글 0.92em, 공백 0.25em, 그 밖 0.52em."""
  return sum(0.92 if unicodedata.east_asian_width(c) in "WF" else 0.25 if c == " " else 0.52 for c in text) * size


def side_point(node, toward):
  """node 사각형 테두리에서 toward 점을 향한 변의 가운데."""
  x, y, w, h = node["x"], node["y"], node["w"], node["h"]
  cx, cy = x + w / 2, y + h / 2
  dx, dy = toward[0] - cx, toward[1] - cy
  if abs(dx) * h >= abs(dy) * w:
    return (x + w, cy) if dx > 0 else (x, cy)
  return (cx, y + h) if dy > 0 else (cx, y)


def arrow_head(tip, angle, size=14, filled=True, color=STYLE["ink"], width=2.0):
  a1, a2 = angle + math.radians(152), angle - math.radians(152)
  p1 = (tip[0] + size * math.cos(a1), tip[1] + size * math.sin(a1))
  p2 = (tip[0] + size * math.cos(a2), tip[1] + size * math.sin(a2))
  if filled:
    return f'<path d="M{tip[0]:.1f} {tip[1]:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z" fill="{color}"/>'
  return (f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{tip[0]:.1f} {tip[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f}" fill="none" '
          f'stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')


def cube(x, y, s, fill):
  """정면 사각형 + 윗면·옆면 평행사변형. (x, y)는 정면 왼쪽 위, s는 정면 한 변."""
  d = s * 0.32
  ink = STYLE["ink"]
  return "\n".join([
    f'<path d="M{x:.1f} {y:.1f} L{x + d:.1f} {y - d:.1f} L{x + s + d:.1f} {y - d:.1f} L{x + s:.1f} {y:.1f} Z" fill="{fill}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>',
    f'<path d="M{x + s:.1f} {y:.1f} L{x + s + d:.1f} {y - d:.1f} L{x + s + d:.1f} {y + s - d:.1f} L{x + s:.1f} {y + s:.1f} Z" fill="{fill}" stroke="{ink}" stroke-width="1.5" stroke-linejoin="round"/>',
    f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" fill="{fill}" stroke="{ink}" stroke-width="1.5"/>',
  ])


def check(spec, lines):
  """그리기 전에 spec을 검사한다. 문제 목록을 돌려준다."""
  errs = []
  focus = spec.get("focus", [])
  if len(focus) > 2:
    errs.append("focus는 0~2개")
  nlines = len(lines)
  for f in focus:
    a, b = f["lines"]
    if not (1 <= a <= b <= nlines):
      errs.append(f"focus lines {f['lines']}: 코드는 1~{nlines}줄")
    elif not any(lines[i - 1]["text"].strip() for i in range(a, b + 1)):
      errs.append(f"focus lines {f['lines']}: 빈 줄만 있다")
  d = spec.get("diagram")
  if not d:
    if any("to" in f for f in focus):
      errs.append("focus to는 diagram이 있을 때만 쓴다(코드만 그릴 때는 lines만)")
    return errs
  for i, n in enumerate(d["nodes"], 1):
    need = ("id", "x", "y", "w") + (() if n.get("kind") == "cube" else ("h",))
    if lost := [k for k in need if k not in n]:
      errs.append(f"{i}번째 노드 {n.get('id', '')}: {', '.join(lost)}가 없다")
  if errs:
    return errs
  W, H = d["width"], d["height"]
  ids = [n["id"] for n in d["nodes"]]
  if len(ids) != len(set(ids)):
    errs.append("node id가 겹친다")
  byid = {n["id"]: n for n in d["nodes"]}
  for n in d["nodes"]:
    kind = n.get("kind", "box")
    if kind not in ("box", "cube", "group", "text"):
      errs.append(f"{n['id']}: kind는 box·cube·group·text 중 하나")
    if n.get("fill", "gray") not in STYLE["fills"]:
      errs.append(f"{n['id']}: fill {n.get('fill')}은 팔레트 {list(STYLE['fills'])}에 없다")
    h = n["w"] if kind == "cube" else n["h"]
    if n["x"] < 16 or n["y"] < 16 or n["x"] + n["w"] > W - 16 or n["y"] + h > H - 16:
      errs.append(f"{n['id']}: 패널 안쪽 16px 여백 밖으로 나간다")
    label = n.get("label", "")
    if kind == "box" and label and text_width(label, LABEL) > n["w"] - 24:
      errs.append(f"{n['id']}: 글자 '{label}' 폭 {text_width(label, LABEL):.0f}px > 상자 폭-24 {n['w'] - 24}px")
    if kind == "cube" and label and text_width(label, LABEL) > n["w"] + 32:
      errs.append(f"{n['id']}: 큐브 라벨 '{label}' 폭 {text_width(label, LABEL):.0f}px > 큐브 폭+32 {n['w'] + 32}px")
  boxes = [n for n in d["nodes"] if n.get("kind", "box") in ("box", "cube")]
  for i, a in enumerate(boxes):
    for b in boxes[i + 1:]:
      ah = a["w"] if a.get("kind") == "cube" else a["h"]
      bh = b["w"] if b.get("kind") == "cube" else b["h"]
      if a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and a["y"] < b["y"] + bh and b["y"] < a["y"] + ah:
        errs.append(f"{a['id']}와 {b['id']}가 겹친다")
  for e in d.get("edges", []):
    for k in ("from", "to"):
      if e[k] not in byid:
        errs.append(f"edge {e['from']}->{e['to']}: {e[k]}가 nodes에 없다")
  targets = [f["to"] for f in focus if "to" in f]
  if len(set(targets)) != len(targets):
    errs.append("focus 두 개가 같은 노드를 가리킨다(화살표 끝이 겹침). lines 범위를 하나로 합친다")
  for f in focus:
    a, b = f["lines"]
    if not (1 <= a <= b <= nlines) or "to" not in f:
      pass
    elif not (a <= f.get("from_line", a) <= b):
      errs.append(f"focus from_line {f.get('from_line')}은 lines 범위 안")
    elif not lines[f.get("from_line", a) - 1]["text"].strip():
      errs.append(f"focus from_line {f.get('from_line', a)}은 빈 줄")
    if "to" in f and f["to"] not in byid:
      errs.append(f"focus to {f['to']}가 nodes에 없다")
  return errs


def bottom(n):
  return n["y"] + (n["w"] if n.get("kind") == "cube" else n["h"])


def render(spec, code):
  size = spec["code"].get("size") or (24 if len(code.rstrip("\n").split("\n")) > 18 else 28)
  d = spec.get("diagram")
  if d:
    d.setdefault("height", max(n.get("y", 0) + n.get("w" if n.get("kind") == "cube" else "h", 0) for n in d["nodes"]) + 40)
  focus = spec.get("focus", [])
  # 패널이 없으면 여백·제목을 줄여 코드 창이 그림의 주인공이 되게 한다
  pad, tsize = (PAD, TITLE) if d else (PAD_SOLO, TITLE_SOLO)
  title = spec.get("title", "")
  top = pad + (round(tsize * 1.72) if title else 0)

  # 1) 코드 줄 좌표를 먼저 얻어 창 크기를 정한다
  _, probe = code_svg.build(code, spec["code"]["lang"], 0, 0, size, 1.6, 0, 0, False, "night", [])
  lines = probe["lines"]
  errs = check(spec, lines)
  if errs:
    raise ValueError("\n".join(errs))
  step = probe["line_step"]
  code_w = max(l["x"] + l["width"] for l in lines)
  win_x, win_y = pad, top
  name_w = 136 + text_width(spec["code"].get("filename", ""), 19) + CODE_PAD
  win_w = max(640 if d else 360, code_w + CODE_PAD * 2, name_w, title_width(title, tsize) if not d else 0)
  win_h = BAR + 36 + len(lines) * step + 20
  cx, cy = win_x + CODE_PAD, win_y + BAR + 36 + size * 0.85 + (step - size) / 2
  code_g, data = code_svg.build(code, spec["code"]["lang"], cx, cy, size, 1.6, 0, 0, False, "night", [])
  lines = data["lines"]

  # 2) 패널 위치: 코드 창 오른쪽 GAP, 세로는 코드 창과 가운데를 맞춘다(패널이 더 길면 위 끝을 맞춘다)
  if d:
    pw, ph = d["width"] + PANEL_INSET * 2, d["height"] + PANEL_INSET * 2
    px = win_x + win_w + GAP
    py = win_y + (win_h - ph) / 2 if ph < win_h else win_y
    ox, oy = px + PANEL_INSET, py + PANEL_INSET
    W = max(px + pw, pad + title_width(title, tsize)) + pad
    H = max(win_y + win_h, py + ph) + pad
    nodes = {n["id"]: {**n, "x": n["x"] + ox, "y": n["y"] + oy, "h": n["w"] if n.get("kind") == "cube" else n.get("h", 0)}
             for n in d["nodes"]}
  else:
    px = py = pw = ph = 0
    W, H = win_x + win_w + pad, win_y + win_h + pad
    nodes = {}
  ink = STYLE["ink"]
  out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}">',
         f'<rect class="bg" width="{W:.0f}" height="{H:.0f}" fill="{STYLE["canvas"]}"/>']
  if title:
    out.append(f'<text x="{pad}" y="{pad + tsize * 0.93:.0f}" font-family="{SANS}" font-size="{tsize}" font-weight="700" fill="{STYLE["title"]}">{escape(title)}</text>')

  # 3) 코드 창
  out += ['<g class="code-window">',
          f'<rect x="{win_x}" y="{win_y}" width="{win_w:.0f}" height="{win_h:.0f}" rx="16" fill="{STYLE["window"]}"/>',
          f'<path d="M{win_x} {win_y + 16} Q{win_x} {win_y} {win_x + 16} {win_y} L{win_x + win_w - 16:.0f} {win_y} '
          f'Q{win_x + win_w:.0f} {win_y} {win_x + win_w:.0f} {win_y + 16} L{win_x + win_w:.0f} {win_y + BAR} L{win_x} {win_y + BAR} Z" fill="{STYLE["window_bar"]}"/>']
  out += [f'<circle cx="{win_x + 32 + i * 30}" cy="{win_y + BAR / 2}" r="9" fill="{c}"/>' for i, c in enumerate(STYLE["dots"])]
  if spec["code"].get("filename"):
    out.append(f'<text x="{win_x + 136}" y="{win_y + BAR / 2 + 7}" font-family="{SANS}" font-size="19" font-weight="600" fill="#8B929B">{escape(spec["code"]["filename"])}</text>')
  for f in focus:
    sel = lines[f["lines"][0] - 1:f["lines"][1]]
    body = [l for l in sel if l["text"].strip()]
    bx = min(l["x"] for l in body) - 18
    bw = max(l["x"] + l["width"] for l in body) + 26 - bx
    by = sel[0]["top"] - 6
    bh = sel[-1]["top"] + step + 6 - by
    out.append(f'<rect class="focus" x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="14" fill="{STYLE["highlight"]}"/>')
  out += [code_g, "</g>"]

  out.append("</svg>")
  if not d:
    return "\n".join(out) + "\n", {"size": [round(W), round(H)], "window": [win_x, win_y, win_w, win_h],
                                    "panel": None, "notes": []}
  out.pop()

  # 4) 패널과 다이어그램
  out += ['<g class="diagram">',
          f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw}" height="{ph}" rx="14" fill="{STYLE["panel"]}"/>',
          f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{d["width"]}" height="{d["height"]}" rx="4" fill="{STYLE["panel_inner"]}" stroke="{ink}" stroke-width="2"/>']
  for n in nodes.values():
    if n.get("kind") == "group":
      out.append(f'<rect x="{n["x"]:.1f}" y="{n["y"]:.1f}" width="{n["w"]}" height="{n["h"]}" fill="{STYLE["group"]}" stroke="{ink}" stroke-width="1.5"/>')
      if n.get("label"):
        tw = text_width(n["label"], EDGE_LABEL) + 24
        fill = STYLE["fills"][n.get("fill", "gray")]
        out.append(f'<rect x="{n["x"] - 16:.1f}" y="{n["y"] - 18:.1f}" width="{tw:.1f}" height="40" fill="{fill}" stroke="{ink}" stroke-width="1.5"/>')
        out.append(f'<text x="{n["x"] - 4:.1f}" y="{n["y"] + 9:.1f}" font-family="{MONO}" font-size="{EDGE_LABEL}" fill="{ink}">{escape(n["label"])}</text>')
  for e in d.get("edges", []):
    a, b = nodes[e["from"]], nodes[e["to"]]
    bcx, bcy = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
    end = side_point(b, (a["x"] + a["w"] / 2, a["y"] + a["h"] / 2))
    start = side_point(a, (bcx, bcy))
    if start[1] in (a["y"], a["y"] + a["h"]):  # 위·아래 변에서 나가면 대상 쪽으로 x를 옮겨 갈래가 나뉘게
      start = (min(max(bcx, a["x"] + a["w"] * 0.25), a["x"] + a["w"] * 0.75), start[1])
    if b.get("kind") == "group" and b.get("label") and end[1] == b["y"]:  # 위 변으로 들어가면 색 태그 오른쪽으로
      tag_right = b["x"] - 16 + text_width(b["label"], EDGE_LABEL) + 24
      end = (min(max(end[0], tag_right + 20), b["x"] + b["w"] - 16), end[1])
    ang = math.atan2(end[1] - start[1], end[0] - start[0])
    tip = (end[0] - 4 * math.cos(ang), end[1] - 4 * math.sin(ang))
    line_end = (tip[0] - 10 * math.cos(ang), tip[1] - 10 * math.sin(ang))
    out.append(f'<path d="M{start[0]:.1f} {start[1]:.1f} L{line_end[0]:.1f} {line_end[1]:.1f}" stroke="{ink}" stroke-width="2"/>')
    out.append(arrow_head(tip, ang))
    if e.get("label"):
      mx, my = (start[0] + tip[0]) / 2, (start[1] + tip[1]) / 2
      nx = -math.sin(ang) * 18 * (1 if math.cos(ang) >= 0 else -1)
      anchor = "end" if nx < -4 else "start" if nx > 4 else "middle"
      out.append(f'<text x="{mx + nx:.1f}" y="{my + 7:.1f}" text-anchor="{anchor}" font-family="{MONO}" font-size="{EDGE_LABEL}" '
                 f'fill="{ink}" stroke="{STYLE["panel_inner"]}" stroke-width="6" paint-order="stroke">{escape(e["label"])}</text>')
  for n in nodes.values():
    kind = n.get("kind", "box")
    fill = STYLE["fills"][n.get("fill", "gray")]
    label = escape(n.get("label", ""))
    if kind == "box":
      out.append(f'<rect x="{n["x"]:.1f}" y="{n["y"]:.1f}" width="{n["w"]}" height="{n["h"]}" fill="{fill}" stroke="{ink}" stroke-width="1.5"/>')
      out.append(f'<text x="{n["x"] + n["w"] / 2:.1f}" y="{n["y"] + n["h"] / 2 + 8:.1f}" text-anchor="middle" font-family="{MONO}" font-size="{LABEL}" fill="{ink}">{label}</text>')
    elif kind == "cube":
      s = n["w"] / 1.32
      out.append(cube(n["x"], n["y"] + n["w"] - s, s, fill))
      if label:
        out.append(f'<text x="{n["x"] + n["w"] / 2:.1f}" y="{n["y"] - 14:.1f}" text-anchor="middle" font-family="{MONO}" font-size="{LABEL}" fill="{ink}">{label}</text>')
    elif kind == "text":
      out.append(f'<text x="{n["x"] + n["w"] / 2:.1f}" y="{n["y"] + n["h"] / 2 + 8:.1f}" text-anchor="middle" font-family="{MONO}" font-size="{LABEL}" fill="{ink}">{label}</text>')
  out.append("</g>")

  # 5) 포인터 화살표: focus의 from_line 글자 끝 → 대상 노드의 가까운 변
  crossings = []
  for f in (f for f in focus if "to" in f):
    l = lines[f.get("from_line", f["lines"][0]) - 1]
    s = (l["x"] + l["width"] + 12, l["baseline"] - size * 0.32)
    t = nodes[f["to"]]
    # 왼쪽에서 오면 늘 왼쪽 변 가운데로 들어간다(아래·위 변은 노드끼리 연결선이 쓴다)
    e = (t["x"], t["y"] + t["h"] / 2) if s[0] < t["x"] else side_point(t, s)
    ang_in = 0.0 if e[0] == t["x"] else math.pi if e[0] == t["x"] + t["w"] else (math.pi / 2 if e[1] == t["y"] else -math.pi / 2)
    tip = (e[0] - 12 * math.cos(ang_in), e[1] - 12 * math.sin(ang_in))
    dx = max(80.0, abs(tip[0] - s[0]) * 0.5)
    c1 = (s[0] + dx, s[1] + 18)
    c2 = (tip[0] - dx * math.cos(ang_in), tip[1] - dx * math.sin(ang_in))
    out.append(f'<path class="pointer" d="M{s[0]:.1f} {s[1]:.1f} C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {tip[0]:.1f} {tip[1]:.1f}" '
               f'fill="none" stroke="{STYLE["pointer"]}" stroke-width="4" stroke-linecap="round"/>')
    out.append(arrow_head(tip, ang_in, size=18, filled=False, color=STYLE["pointer"], width=4))
    for k in range(1, 40):  # 곡선이 대상 말고 다른 노드(대상을 담은 묶음 제외)를 지나가는지
      u = k / 40
      bx = (1 - u) ** 3 * s[0] + 3 * (1 - u) ** 2 * u * c1[0] + 3 * (1 - u) * u ** 2 * c2[0] + u ** 3 * tip[0]
      by = (1 - u) ** 3 * s[1] + 3 * (1 - u) ** 2 * u * c1[1] + 3 * (1 - u) * u ** 2 * c2[1] + u ** 3 * tip[1]
      hit = next((n["id"] for n in nodes.values() if n["id"] != f["to"] and n.get("kind") != "text"
                  and n["x"] <= bx <= n["x"] + n["w"] and n["y"] <= by <= n["y"] + n["h"]
                  and not (n.get("kind") == "group" and n["x"] <= t["x"] and t["x"] + t["w"] <= n["x"] + n["w"]
                           and n["y"] <= t["y"] and t["y"] + t["h"] <= n["y"] + n["h"])), None)
      if hit:
        crossings.append(f"포인터 {f.get('from_line', f['lines'][0])}줄 → {f['to']}가 {hit}를 지나간다: 대상을 패널 왼쪽으로 옮기거나 from_line을 바꾼다")
        break
  out.append("</svg>")
  notes = crossings
  top_gap = min(n["y"] - (40 if n.get("kind") == "cube" and n.get("label") else 0) for n in d["nodes"])
  low_gap = d["height"] - max(bottom(n) for n in d["nodes"])
  for name, gap in (("위", top_gap), ("아래", low_gap)):
    if gap > d["height"] * 0.25:
      notes.append(f"패널 {name} 빈 띠 {gap:.0f}px > 높이의 25%: diagram.height를 줄이거나 노드를 옮긴다")
  if not 0.8 <= ph / win_h <= 1.2:
    notes.append(f"패널 높이 {ph:.0f}px가 코드 창 높이 {win_h:.0f}px의 ±20% 밖")
  return "\n".join(out) + "\n", {"size": [round(W), round(H)], "window": [win_x, win_y, win_w, win_h],
                                  "panel": [px, py, pw, ph], "notes": notes}


def to_png(svg_path, png_path, size):
  chrome = os.environ.get("CHROME") or next((p for p in ("/opt/pw-browsers/chromium/chrome-linux/chrome", shutil.which("chromium"),
                                                         shutil.which("google-chrome"), shutil.which("chromium-browser"),
                                                         "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome") if p and Path(p).exists()), None)
  if not chrome:
    print("PNG 건너뜀: Chrome·Chromium을 못 찾음(CHROME 환경변수로 경로 지정)")
    return
  with tempfile.TemporaryDirectory() as tmp:
    html = Path(tmp) / "page.html"
    html.write_text(f'<html><body style="margin:0">{Path(svg_path).read_text()}</body></html>')
    subprocess.run([chrome, "--headless", "--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"--window-size={size[0]},{size[1]}", f"--screenshot={Path(png_path).resolve()}", html.as_uri()],
                   check=True, capture_output=True)
  print(f"-> {png_path}")


def selftest():
  code = "kind: Thing\nspec:\n  target:\n    name: a\n    port: 80\n  extra: true\n"
  spec = {"title": "t", "code": {"lang": "yaml", "filename": "a.yaml"},
          "focus": [{"lines": [3, 5], "from_line": 4, "to": "a"}],
          "diagram": {"width": 500, "height": 400, "nodes": [
            {"id": "c", "kind": "text", "label": "client", "x": 150, "y": 30, "w": 200, "h": 40},
            {"id": "a", "kind": "box", "label": "a-svc", "fill": "blue", "x": 150, "y": 140, "w": 200, "h": 60},
            {"id": "g", "kind": "group", "label": "v1", "fill": "purple", "x": 40, "y": 260, "w": 200, "h": 110},
            {"id": "p", "kind": "cube", "fill": "yellow", "x": 80, "y": 290, "w": 56}],
            "edges": [{"from": "c", "to": "a"}, {"from": "a", "to": "g", "label": "90%"}]}}
  svg, info = render(spec, code)
  assert svg.count('class="focus"') == 1 and svg.count('class="pointer"') == 1
  assert 'stroke-dasharray' not in svg and "<image" not in svg and "filter" not in svg
  night = code_svg.THEMES["night"]
  assert night["tag"] in svg and night["value"] in svg, "코드 글자는 night 테마 색"
  for bad, msg in [({"fill": "red"}, "팔레트"), ({"x": 400}, "여백"), ({"label": "very-long-service-name"}, "글자")]:
    s2 = json.loads(json.dumps(spec))
    s2["diagram"]["nodes"][1].update(bad)
    try:
      render(s2, code)
      raise AssertionError(f"{msg} 오류를 못 잡음")
    except ValueError as err:
      assert msg in str(err), err
  s2 = json.loads(json.dumps(spec))
  s2["focus"][0]["lines"] = [3, 9]
  try:
    render(s2, code)
    raise AssertionError("줄 범위 오류를 못 잡음")
  except ValueError as err:
    assert "1~6줄" in str(err)
  assert info["notes"] == [], info["notes"]
  s2 = json.loads(json.dumps(spec))
  s2["diagram"]["nodes"].append({"id": "x", "kind": "box", "label": "x", "fill": "sand", "x": 20, "y": 120, "w": 100, "h": 100})
  assert any("x를 지나간다" in n for n in render(s2, code)[1]["notes"]), "포인터가 다른 노드를 지나면 알린다"
  assert info["panel"][0] == info["window"][0] + info["window"][2] + GAP
  s2 = json.loads(json.dumps(spec))
  del s2["diagram"]["height"]
  _, info2 = render(s2, code)
  assert info2["panel"][3] == 370 + 40 + PANEL_INSET * 2, "height를 빼면 가장 아래 노드 + 40"
  solo = {k: v for k, v in spec.items() if k != "diagram"}
  solo["focus"] = [{"lines": [3, 5]}]
  svg, info4 = render(solo, code)
  assert info4["panel"] is None and 'class="diagram"' not in svg and 'class="pointer"' not in svg and svg.count('class="focus"') == 1
  wx, wy, ww, wh = info4["window"]
  assert wx == PAD_SOLO and info4["size"] == [round(wx + ww + PAD_SOLO), round(wy + wh + PAD_SOLO)], "패널이 없으면 사방 여백이 같다"
  assert ww == 360, "짧은 코드는 창 최소 폭 360"
  solo["title"] = "아주 긴 제목이 코드 창보다 넓을 때 창을 늘린다"
  assert render(solo, code)[1]["window"][2] == title_width(solo["title"], TITLE_SOLO)
  try:
    render({**solo, "focus": [{"lines": [3, 5], "to": "a"}]}, code)
    raise AssertionError("diagram 없는 to를 못 잡음")
  except ValueError as err:
    assert "diagram이 있을 때만" in str(err)
  assert render({k: v for k, v in solo.items() if k != "focus"}, code)[0].count('class="focus"') == 0
  s2["diagram"]["height"] = 900
  assert any("아래 빈 띠" in n for n in render(s2, code)[1]["notes"])
  _, info3 = render(spec, "\n".join(f"k{i}: v" for i in range(19)))
  assert abs(info3["window"][3] - (BAR + 36 + 19 * 24 * 1.6 + 20)) < 0.01, "19줄이면 글자 24px"
  print("selftest ok")


if __name__ == "__main__":
  parser = argparse.ArgumentParser()
  parser.add_argument("spec", nargs="?")
  parser.add_argument("out", nargs="?")
  parser.add_argument("--png")
  parser.add_argument("--code-only", action="store_true", help="spec의 diagram과 포인터(focus to)를 빼고 코드 창만")
  parser.add_argument("--selftest", action="store_true")
  args = parser.parse_args()
  if args.selftest:
    selftest()
    sys.exit()
  if not args.spec or not args.out:
    parser.error("spec.json과 출력 svg 경로가 필요함")
  spec_path = Path(args.spec)
  spec = json.loads(spec_path.read_text())
  code_path = spec_path.parent / spec["code"]["file"]
  if not code_path.is_file():
    sys.exit(f"spec 오류:\ncode.file을 찾을 수 없다: {code_path}")
  code = code_path.read_text()
  if args.code_only:
    spec.pop("diagram", None)
    spec["focus"] = [{k: v for k, v in f.items() if k in ("lines",)} for f in spec.get("focus", [])]
  try:
    svg, info = render(spec, code)
  except ValueError as err:
    sys.exit(f"spec 오류:\n{err}")
  Path(args.out).write_text(svg)
  panel = f", 패널 높이 {info['panel'][3]:.0f}px" if info["panel"] else ", 패널 없음"
  print(f"{info['size'][0]}x{info['size'][1]} -> {args.out} (코드 창 높이 {info['window'][3]:.0f}px{panel})")
  for note in info["notes"]:
    print(f"확인 필요: {note}")
  if args.png:
    to_png(args.out, args.png, info["size"])
