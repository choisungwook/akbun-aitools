# /// script
# requires-python = ">=3.12"
# dependencies = ["pygments"]
# ///
"""spec.json 하나로 '어두운 코드블럭 + 오른쪽 아키텍처 패널 + 핵심 코드에서 패널 노드로 가는 화살표' SVG를 만든다.

코드 줄(문법 색·좌표)은 akbun-draw-code-window-lilac의 code_svg.py(night 테마)가 만든다. 이 스크립트는 창 틀, 강조 블록,
아키텍처 패널(노드·묶음·연결선), 포인터 화살표를 그리고 spec을 검사한다. 좌표는 모두 code_svg.py가 낸 줄 좌표로 계산한다.

  uv run --python 3.12 codeblock_svg.py spec.json out.svg
  uv run --python 3.12 codeblock_svg.py spec.json out.svg --png out.png   # chromium이 있으면 PNG도
  uv run --python 3.12 codeblock_svg.py --selftest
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
import random
import unicodedata
import zlib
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
  "highlight": "#252A32",
  "accent": "#E9A23B",      # 강조 막대·포인터·대상 테두리. 이 그림의 유일한 강조색(주황)
  "panel": "#F6F1E6",       # 미색 종이
  "ink": "#3B3328",         # 갈색 연필: 도형 선·글자·연결선
  "group_edge": "#8C7B63",
  "muted": "#6E6253",
  # 색 이름 → (item 채움, box 채움). 둘 다 종이 위 옅은 물감 톤, 선은 늘 ink
  "fills": {"blue": ("#9FBFDC", "#DCE8F2"), "teal": ("#94C9B9", "#D7ECE6"), "violet": ("#B9A7D6", "#E5DDF0"),
            "rose": ("#E1A39A", "#F3DCD8"), "sand": ("#D6BF8E", "#EFE6D2"), "gray": ("#B9B1A3", "#E7E2D8")},
}
JITTER = 3.0  # 연필 선 흔들림(px). 같은 id는 늘 같은 모양(crc32 시드)
MONO = "'D2Coding', monospace"
SANS = "'Pretendard', 'Noto Sans KR', sans-serif"
PAD = 56          # 캔버스 가장자리 여백(패널 있음)
PAD_SOLO = 40     # 코드 창만 그릴 때 가장자리 여백
TITLE = 56        # 제목 글자 px(패널 있음)
TITLE_SOLO = 44   # 코드 창만 그릴 때 제목 글자 px
BAR = 56          # 창 제목줄 높이
CODE_PAD = 44     # 창 안쪽 좌우 여백
GAP = 48          # 코드 창과 패널 사이
LABEL = 22        # box 글자(Pretendard 600)
SMALL = 17        # 묶음 이름·item 라벨·연결선 라벨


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


def wobble(x1, y1, x2, y2, rnd, j=JITTER):
  """연필로 그은 듯 가운데가 살짝 휜 선분(절대 좌표 M Q)."""
  mx, my = (x1 + x2) / 2 + rnd.uniform(-j, j), (y1 + y2) / 2 + rnd.uniform(-j, j)
  return f"M{x1 + rnd.uniform(-j, j) / 2:.1f} {y1 + rnd.uniform(-j, j) / 2:.1f} Q{mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}"


def sketch_rect(x, y, w, h, seed, stroke, fill="none", width=2.2, dash=""):
  """채움 사각형 + 흔들린 연필 선 두 겹(두 번째는 가늘고 옅게)."""
  rnd = random.Random(zlib.crc32(seed.encode()))
  out = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}"/>'] if fill != "none" else []
  pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
  for k in range(2):
    d = " ".join(wobble(*pts[i], *pts[i + 1], rnd) for i in range(4))
    out.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width - k * 0.8:.1f}" stroke-linecap="round" '
               f'opacity="{1 - k * 0.45:.2f}"{dash}/>')
  return "\n".join(out)


def arrow_head(tip, angle, size=13, filled=False, color=STYLE["ink"], width=2.0):
  a1, a2 = angle + math.radians(152), angle - math.radians(152)
  p1 = (tip[0] + size * math.cos(a1), tip[1] + size * math.sin(a1))
  p2 = (tip[0] + size * math.cos(a2), tip[1] + size * math.sin(a2))
  if filled:
    return f'<path d="M{tip[0]:.1f} {tip[1]:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z" fill="{color}"/>'
  return (f'<path d="M{p1[0]:.1f} {p1[1]:.1f} L{tip[0]:.1f} {tip[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f}" fill="none" '
          f'stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')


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
  d = spec.get("diagram")
  if not d:
    if any("to" in f for f in focus):
      errs.append("focus to는 diagram이 있을 때만 쓴다(코드만 그릴 때는 lines만)")
    return errs
  W, H = d["width"], d["height"]
  ids = [n["id"] for n in d["nodes"]]
  if len(ids) != len(set(ids)):
    errs.append("node id가 겹친다")
  byid = {n["id"]: n for n in d["nodes"]}
  for n in d["nodes"]:
    kind = n.get("kind", "box")
    if kind not in ("box", "item", "group", "text"):
      errs.append(f"{n['id']}: kind는 box·item·group·text 중 하나")
    if n.get("fill", "gray") not in STYLE["fills"]:
      errs.append(f"{n['id']}: fill {n.get('fill')}은 팔레트 {list(STYLE['fills'])}에 없다")
    h = n["w"] + (28 if n.get("label") else 0) if kind == "item" else n["h"]
    if n["x"] < 16 or n["y"] < 16 or n["x"] + n["w"] > W - 16 or n["y"] + h > H - 16:
      errs.append(f"{n['id']}: 패널 안쪽 16px 여백 밖으로 나간다")
    label = n.get("label", "")
    if kind == "box" and label and title_width(label, LABEL) > n["w"] - 24:
      errs.append(f"{n['id']}: 글자 '{label}' 폭 {title_width(label, LABEL):.0f}px > 상자 폭-24 {n['w'] - 24}px")
    if kind == "item" and label and title_width(label, SMALL) > n["w"] + 24:
      errs.append(f"{n['id']}: item 라벨 '{label}' 폭 {title_width(label, SMALL):.0f}px > item 폭+24 {n['w'] + 24}px")
  boxes = [n for n in d["nodes"] if n.get("kind", "box") in ("box", "item")]
  for i, a in enumerate(boxes):
    for b in boxes[i + 1:]:
      ah = a["w"] if a.get("kind") == "item" else a["h"]
      bh = b["w"] if b.get("kind") == "item" else b["h"]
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
  return n["y"] + (n["w"] + (28 if n.get("label") else 0) if n.get("kind") == "item" else n["h"])


def render(spec, code):
  size = spec["code"].get("size") or (24 if len(code.rstrip("\n").split("\n")) > 18 else 28)
  d = spec.get("diagram")
  if d:
    d.setdefault("height", max(bottom(n) for n in d["nodes"]) + 40)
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
    pw, ph = d["width"], d["height"]
    px = win_x + win_w + GAP
    py = win_y + (win_h - ph) / 2 if ph < win_h else win_y
    ox, oy = px, py
    W = max(px + pw, pad + title_width(title, tsize)) + pad
    H = max(win_y + win_h, py + ph) + pad
    nodes = {n["id"]: {**n, "x": n["x"] + ox, "y": n["y"] + oy, "h": n["w"] if n.get("kind") == "item" else n.get("h", 0)}
             for n in d["nodes"]}
  else:
    px = py = pw = ph = 0
    W, H = win_x + win_w + pad, win_y + win_h + pad
    nodes = {}
  out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}">',
         f'<rect class="bg" width="{W:.0f}" height="{H:.0f}" fill="{STYLE["canvas"]}"/>']
  if title:
    out.append(f'<text x="{pad}" y="{pad + tsize * 0.93:.0f}" font-family="{SANS}" font-size="{tsize}" font-weight="700" fill="{STYLE["title"]}">{escape(title)}</text>')

  # 3) 코드 창
  out += [f'<g class="code-window">',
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
    out.append(f'<rect class="focus" x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="10" fill="{STYLE["highlight"]}"/>')
    out.append(f'<rect x="{bx:.1f}" y="{by + 6:.1f}" width="4" height="{bh - 12:.1f}" rx="2" fill="{STYLE["accent"]}"/>')
  out += [code_g, "</g>"]

  out.append("</svg>")
  if not d:
    return "\n".join(out) + "\n", {"size": [round(W), round(H)], "window": [win_x, win_y, win_w, win_h],
                                    "panel": None, "notes": []}
  out.pop()

  # 4) 패널과 다이어그램: 미색 종이 위 갈색 연필 스케치
  targets = {f["to"] for f in focus if "to" in f}
  ink = STYLE["ink"]
  out += [f'<g class="diagram">',
          f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw}" height="{ph}" rx="14" fill="{STYLE["panel"]}"/>']
  for n in nodes.values():
    if n.get("kind") == "group":
      out.append(sketch_rect(n["x"], n["y"], n["w"], n["h"], n["id"], STYLE["group_edge"], width=1.8, dash=' stroke-dasharray="10 8"'))
      if n.get("label"):
        out.append(f'<text x="{n["x"] + 16:.1f}" y="{n["y"] + 28:.1f}" font-family="{SANS}" font-size="{SMALL}" font-weight="600" '
                   f'fill="{STYLE["muted"]}">{escape(n["label"])}</text>')
  for e in d.get("edges", []):
    a, b = nodes[e["from"]], nodes[e["to"]]
    bcx, bcy = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
    end = side_point(b, (a["x"] + a["w"] / 2, a["y"] + a["h"] / 2))
    start = side_point(a, (bcx, bcy))
    if start[1] in (a["y"], a["y"] + a["h"]):  # 위·아래 변에서 나가면 대상 쪽으로 x를 옮겨 갈래가 나뉘게
      start = (min(max(bcx, a["x"] + a["w"] * 0.25), a["x"] + a["w"] * 0.75), start[1])
    ang = math.atan2(end[1] - start[1], end[0] - start[0])
    gap = 11 if e["to"] in targets else 5  # 대상 테두리(바깥 6px) 밖에서 멈춘다
    tip = (end[0] - gap * math.cos(ang), end[1] - gap * math.sin(ang))
    rnd = random.Random(zlib.crc32(f'{e["from"]}>{e["to"]}'.encode()))
    out.append(f'<path d="{wobble(*start, *tip, rnd, 2.0)}" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round"/>')
    out.append(arrow_head(tip, ang))
    if e.get("label"):
      mx, my = (start[0] + tip[0]) / 2, (start[1] + tip[1]) / 2
      nx = -math.sin(ang) * 16 * (1 if math.cos(ang) >= 0 else -1)
      anchor = "end" if nx < -4 else "start" if nx > 4 else "middle"
      out.append(f'<text x="{mx + nx:.1f}" y="{my + 6:.1f}" text-anchor="{anchor}" font-family="{SANS}" font-size="{SMALL}" '
                 f'fill="{STYLE["muted"]}" stroke="{STYLE["panel"]}" stroke-width="6" paint-order="stroke">{escape(e["label"])}</text>')
  for n in nodes.values():
    kind = n.get("kind", "box")
    solid, tint = STYLE["fills"][n.get("fill", "gray")]
    label = escape(n.get("label", ""))
    if n["id"] in targets:  # 포인터 대상: 바깥 6px에 주황 연필 테두리
      out.append(sketch_rect(n["x"] - 6, n["y"] - 6, n["w"] + 12, n["h"] + 12, n["id"] + "*", STYLE["accent"], width=2.6))
    if kind == "box":
      out.append(sketch_rect(n["x"], n["y"], n["w"], n["h"], n["id"], ink, tint))
      out.append(f'<text x="{n["x"] + n["w"] / 2:.1f}" y="{n["y"] + n["h"] / 2 + 8:.1f}" text-anchor="middle" font-family="{SANS}" '
                 f'font-size="{LABEL}" font-weight="600" fill="{ink}">{label}</text>')
    elif kind == "item":
      out.append(sketch_rect(n["x"], n["y"], n["w"], n["w"], n["id"], ink, solid, width=2.0))
      if label:
        out.append(f'<text x="{n["x"] + n["w"] / 2:.1f}" y="{n["y"] + n["w"] + 22:.1f}" text-anchor="middle" font-family="{SANS}" '
                   f'font-size="{SMALL}" fill="{STYLE["muted"]}">{label}</text>')
    elif kind == "text":
      out.append(f'<text x="{n["x"] + n["w"] / 2:.1f}" y="{n["y"] + n["h"] / 2 + 7:.1f}" text-anchor="middle" font-family="{SANS}" '
                 f'font-size="20" font-weight="600" fill="{STYLE["muted"]}">{label}</text>')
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
    tip = (e[0] - 16 * math.cos(ang_in), e[1] - 16 * math.sin(ang_in))
    dx = max(80.0, abs(tip[0] - s[0]) * 0.5)
    c1 = (s[0] + dx, s[1] + 18)
    c2 = (tip[0] - dx * math.cos(ang_in), tip[1] - dx * math.sin(ang_in))
    out.append(f'<path class="pointer" d="M{s[0]:.1f} {s[1]:.1f} C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {tip[0]:.1f} {tip[1]:.1f}" '
               f'fill="none" stroke="{STYLE["accent"]}" stroke-width="3.5" stroke-linecap="round"/>')
    out.append(arrow_head(tip, ang_in, size=16, color=STYLE["accent"], width=3.5))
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
  top_gap = min(n["y"] for n in d["nodes"])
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
                                                         shutil.which("google-chrome"), shutil.which("chromium-browser")) if p and Path(p).exists()), None)
  if not chrome:
    print("PNG 건너뜀: chromium을 못 찾음(CHROME 환경변수로 경로 지정)")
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
            {"id": "g", "kind": "group", "label": "v1", "fill": "violet", "x": 40, "y": 260, "w": 200, "h": 110},
            {"id": "p", "kind": "item", "fill": "teal", "x": 80, "y": 300, "w": 56}],
            "edges": [{"from": "c", "to": "a"}, {"from": "a", "to": "g", "label": "90%"}]}}
  svg, info = render(spec, code)
  assert svg.count('class="focus"') == 1 and svg.count('class="pointer"') == 1
  assert svg.count("stroke-dasharray") == 2 and "<image" not in svg and "filter" not in svg and svg.count(STYLE["accent"]) == 5, "강조색은 막대·포인터 선·머리·대상 테두리(두 겹)"
  assert render(spec, code)[0] == svg, "연필 흔들림은 id 시드라 다시 그려도 같다"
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
  assert info2["panel"][3] == 370 + 40, "height를 빼면 가장 아래 노드 + 40"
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
  code = (spec_path.parent / spec["code"]["file"]).read_text()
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
