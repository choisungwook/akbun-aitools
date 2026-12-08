# /// script
# requires-python = ">=3.12"
# dependencies = ["pygments"]
# ///
"""haru spec(JSON)을 haru 그림체 SVG로 직접 그린다. 이미지 생성 모델 없이 쓰는 기본 출력이다.

spec 채점은 haru_prompt.py의 check를 그대로 쓰고(100점이 아니면 그리지 않음), 그림체 값(잉크·배경·칩 색)은
references/palettes.jsonl이 정한다. 좌표는 배치(layout)별 규칙으로 스크립트가 정하고, 그림 덩어리에 맞춘
16:9 viewBox로 가운데 정렬한다. PNG와 글자 폭 추정은 akbun-draw-codeblock의 codeblock_svg.py를 쓴다.

  uv run --python 3.12 haru_svg.py <spec.json> <out.svg> [--png out.png]
  uv run --python 3.12 haru_svg.py --selftest
"""
import importlib.util
import json
import math
import sys
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent


def _load(name, path):
  spec = importlib.util.spec_from_file_location(name, path)
  mod = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(mod)
  return mod


hp = _load("haru_prompt", HERE / "haru_prompt.py")
cb = _load("codeblock_svg", HERE.parents[1] / "akbun-draw-codeblock" / "scripts" / "codeblock_svg.py")

SANS = "'Pretendard', 'Noto Sans KR', sans-serif"
LINE = 2.5        # 도형·화살표 선 굵기(px, 1920 폭 기준)
NAME = 30         # 도형 이름
SMALL = 22        # 화살표 이름·경계 이름
NOTE = 20         # 메모
TITLE = 32        # 판 제목
HG, VG = 150, 120  # 도형 사이 가로·세로 빈 거리(테두리 사이)
GPAD, GTOP = 36, 64  # 경계 안쪽 여백, 위쪽(이름 자리)


def tw(text, size):
  return cb.title_width(text, size)


def dims(n):
  lines = n["label"]
  w = max(tw(l, NAME) for l in lines)
  shape = n["shape"]
  if shape == "circle":
    d = max(124, w + 48, 110 + 34 * (len(lines) - 1))
    return d, d
  if shape == "cylinder":
    return max(170, w + 60), 150 + 30 * (len(lines) - 1)
  return max(190, w + 64), 96 if len(lines) == 1 else 132


# ---------- 배치: 도형 가운데 좌표를 정한다 ----------

def place_row(nodes, pos, cx=0.0, cy=0.0, gap=150):
  total = sum(n["_w"] for n in nodes) + gap * (len(nodes) - 1)
  x = cx - total / 2
  for n in nodes:
    pos[n["id"]] = (x + n["_w"] / 2, cy)
    x += n["_w"] + gap


def place_col(nodes, pos, cx=0.0, cy=0.0, gap=VG):
  total = sum(n["_h"] for n in nodes) + gap * (len(nodes) - 1)
  y = cy - total / 2
  for n in nodes:
    pos[n["id"]] = (cx, y + n["_h"] / 2)
    y += n["_h"] + gap


def by_key(nodes, key):
  out = {}
  for n in nodes:
    out.setdefault(n[key], []).append(n)
  return [out[k] for k in sorted(out, key=lambda v: [1, 2, 3, 4, "left", "right", "top", "bottom"].index(v))]


def step_cycle(spec):
  """step 순서대로 지나는 도형 목록(loop 배치)."""
  order = []
  for e in sorted((e for e in spec["edges"] if "step" in e), key=lambda e: e["step"]):
    for k in ("from", "to"):
      if e[k] not in order:
        order.append(e[k])
  return order


def layout(spec, nodes):
  pos, panels, titles = {}, [], []
  lay, extra = spec["layout"], (90 if spec.get("groups") else 0)
  # 가로 간격은 가장 긴 화살표 이름이 선 위에 들어갈 만큼 넓힌다
  HG = max(globals()["HG"], max((tw(e["label"], SMALL) for e in spec["edges"] if e.get("label")), default=0) + 90)
  byid = {n["id"]: n for n in nodes}
  if lay == "row":
    place_row(nodes, pos, gap=HG + extra)
  elif lay == "column":
    place_col(nodes, pos, gap=VG + extra * 0.6)
  elif lay in ("columns", "layers"):
    groups = by_key(nodes, "col" if lay == "columns" else "tier")
    if lay == "columns":
      widths = [max(n["_w"] for n in g) for g in groups]
      x = -(sum(widths) + (HG + extra) * (len(groups) - 1)) / 2
      for g, w in zip(groups, widths):
        place_col(g, pos, cx=x + w / 2, gap=VG + extra * 0.4)
        x += w + HG + extra
    else:
      heights = [max(n["_h"] for n in g) for g in groups]
      y = -(sum(heights) + (VG + extra) * (len(groups) - 1)) / 2
      for g, h in zip(groups, heights):
        place_row(g, pos, cy=y + h / 2, gap=HG + extra * 0.4)
        y += h + VG + extra
  elif lay in ("split", "stack"):
    key = "half" if lay == "split" else "panel"
    halves = by_key(nodes, key)
    rows = []
    for g in halves:
      sub = {}
      if len(g) <= 3 or lay == "stack":
        place_row(g, sub, gap=HG + extra)
      else:  # 판 하나에 4개 이상이면 두 줄
        k = math.ceil(len(g) / 2)
        hh = max(n["_h"] for n in g)
        place_row(g[:k], sub, cy=-(hh + VG) / 2, gap=HG + extra)
        place_row(g[k:], sub, cy=(hh + VG) / 2, gap=HG + extra)
      rows.append((g, sub))
    boxes = []
    for g, sub in rows:
      x0 = min(sub[n["id"]][0] - n["_w"] / 2 for n in g)
      x1 = max(sub[n["id"]][0] + n["_w"] / 2 for n in g)
      y0 = min(sub[n["id"]][1] - n["_h"] / 2 for n in g)
      y1 = max(sub[n["id"]][1] + n["_h"] / 2 for n in g)
      boxes.append((x0, y0, x1, y1))
    if lay == "split":
      gap = 260
      wl = boxes[0][2] - boxes[0][0]
      shifts = [(-gap / 2 - boxes[0][2], 0), (gap / 2 - boxes[1][0], 0)]
    else:
      gap = 200
      wmax = max(b[2] - b[0] for b in boxes)
      shifts = [(-wmax / 2 - boxes[0][0], -gap / 2 - boxes[0][3]), (-wmax / 2 - boxes[1][0], gap / 2 - boxes[1][1])]
    for (g, sub), (dx, dy), b, title_key in zip(rows, shifts, boxes, ["left", "right"] if lay == "split" else ["top", "bottom"]):
      for n in g:
        pos[n["id"]] = (sub[n["id"]][0] + dx, sub[n["id"]][1] + dy)
      x0, y0, x1, y1 = b[0] + dx, b[1] + dy, b[2] + dx, b[3] + dy
      if lay == "stack":
        wmax = max(bb[2] - bb[0] for bb in boxes)
        panels.append((x0 - 50, y0 - 96, wmax + 100, y1 - y0 + 146))
        titles.append((x0 - 26, y0 - 52, spec["titles"][title_key]))
      else:
        titles.append((x0, y0 - 70 - (extra if spec.get("groups") else 0), spec["titles"][title_key]))
  elif lay == "hub":
    deg = {n["id"]: 0 for n in nodes}
    for e in spec["edges"]:
      for k in ("from", "to"):
        if e[k] in deg:
          deg[e[k]] += 1
    hub = max(nodes, key=lambda n: deg[n["id"]])
    pos[hub["id"]] = (0, 0)
    rest = [n for n in nodes if n is not hub]
    for i, n in enumerate(rest):
      a = -math.pi / 2 + 2 * math.pi * i / len(rest)
      pos[n["id"]] = (560 * math.cos(a), 320 * math.sin(a))
  elif lay == "loop":
    ring = [i for i in step_cycle(spec) if i in byid] or [n["id"] for n in nodes]
    for i, nid in enumerate(ring):
      a = math.pi + 2 * math.pi * i / len(ring)
      pos[nid] = (480 * math.cos(a), 270 * math.sin(a))
    outside = []
    for n in nodes:
      if n["id"] in pos:
        continue
      nb = next((e["to"] if e["from"] == n["id"] else e["from"] for e in spec["edges"]
                 if n["id"] in (e["from"], e["to"]) and (e["to"] if e["from"] == n["id"] else e["from"]) in pos), ring[0])
      px, py = pos[nb]
      r = math.hypot(px, py) or 1
      k = sum(1 for m in outside if m == nb)
      outside.append(nb)
      a = math.atan2(py, px) + (k + 1) // 2 * (1 if k % 2 else -1) * 0.9
      pos[n["id"]] = (px + math.cos(a) * 360, py + math.sin(a) * 240)
  return pos, panels, titles


# ---------- 기하 ----------

def overlap(r, q):
  return r[0] < q[0] + q[2] and q[0] < r[0] + r[2] and r[1] < q[1] + q[3] and q[1] < r[1] + r[3]


def rect_of(n, pos):
  x, y = pos[n["id"]]
  return (x - n["_w"] / 2, y - n["_h"] / 2, n["_w"], n["_h"])


def boundary(r, shape, toward):
  """사각형 r(x, y, w, h) 테두리에서 toward를 향한 점. 원은 원 위의 점."""
  x, y, w, h = r
  cx, cy = x + w / 2, y + h / 2
  dx, dy = toward[0] - cx, toward[1] - cy
  if shape == "circle":
    d = math.hypot(dx, dy) or 1
    return (cx + dx / d * w / 2, cy + dy / d * h / 2)
  sx = (w / 2) / abs(dx) if dx else math.inf
  sy = (h / 2) / abs(dy) if dy else math.inf
  s = min(sx, sy)
  return (cx + dx * s, cy + dy * s)


def side_name(r, p):
  x, y, w, h = r
  d = {"left": abs(p[0] - x), "right": abs(p[0] - x - w), "top": abs(p[1] - y), "bottom": abs(p[1] - y - h)}
  return min(d, key=d.get)


def hits(r, a, b, pad=6):
  """선분 a-b가 사각형 r 안쪽을 지나는지(양 끝 12% 제외 표본 검사)."""
  x, y, w, h = r
  for k in range(12, 89, 4):
    t = k / 100
    px, py = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    if x + pad < px < x + w - pad and y + pad < py < y + h - pad:
      return True
  return False


# ---------- 그리기 ----------

class Canvas:
  def __init__(self, ink, bg):
    self.ink, self.bg, self.out, self.box = ink, bg, [], [math.inf, math.inf, -math.inf, -math.inf]

  def grow(self, x0, y0, x1, y1):
    b = self.box
    self.box = [min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)]

  def text(self, x, y, s, size, weight=400, anchor="start", halo=False, fill=None):
    w = tw(s, size)
    x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
    self.grow(x0, y - size * 0.85, x0 + w, y + size * 0.2)
    h = f' stroke="{self.bg}" stroke-width="8" paint-order="stroke"' if halo else ""
    self.out.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="{SANS}" font-size="{size}" '
                    f'font-weight="{weight}" fill="{fill or self.ink}"{h}>{escape(s)}</text>')
    return w


def head(c, tip, ang):
  a1, a2 = ang + math.radians(152), ang - math.radians(152)
  s = 20
  p1 = (tip[0] + s * math.cos(a1), tip[1] + s * math.sin(a1))
  p2 = (tip[0] + s * math.cos(a2), tip[1] + s * math.sin(a2))
  c.out.append(f'<path d="M{tip[0]:.1f} {tip[1]:.1f} L{p1[0]:.1f} {p1[1]:.1f} L{p2[0]:.1f} {p2[1]:.1f} Z" fill="{c.bg}" '
               f'stroke="{c.ink}" stroke-width="{LINE}" stroke-linejoin="round"/>')


def arrow(c, a, b, kind):
  """a→b 직선 화살표. 머리 길이만큼 선을 줄인다."""
  ang = math.atan2(b[1] - a[1], b[0] - a[0])
  end = (b[0] - 18 * math.cos(ang), b[1] - 18 * math.sin(ang))
  dash = ' stroke-dasharray="12 9"' if kind in ("sync", "sync-pair", "blocked") else ""
  c.out.append(f'<path d="M{a[0]:.1f} {a[1]:.1f} L{end[0]:.1f} {end[1]:.1f}" stroke="{c.ink}" stroke-width="{LINE}" '
               f'stroke-linecap="round"{dash}/>')
  head(c, b, ang)
  c.grow(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]))
  if kind == "blocked":
    mx, my = a[0] + (b[0] - a[0]) * 0.62, a[1] + (b[1] - a[1]) * 0.62
    c.out.append(f'<path d="M{mx - 13:.1f} {my - 13:.1f} L{mx + 13:.1f} {my + 13:.1f} M{mx + 13:.1f} {my - 13:.1f} L{mx - 13:.1f} {my + 13:.1f}" '
                 f'stroke="{c.ink}" stroke-width="{LINE + 1}" stroke-linecap="round"/>')


def edge_label(c, a, b, text, chip, chips, side=1):
  mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
  ang = math.atan2(b[1] - a[1], b[0] - a[0])
  horiz = abs(math.cos(ang)) >= 0.5
  if horiz:
    x, y, anchor = mx, my - 18 * side + (SMALL * 0.7 if side < 0 else 0), "middle"
  else:
    x, y, anchor = mx + 20 * side, my + 8, "start" if side > 0 else "end"
  if chip:
    w = tw(text, SMALL) + 20
    x0 = x - w / 2 if anchor == "middle" else x - 10 if anchor == "start" else x - w + 10
    c.out.append(f'<rect x="{x0:.1f}" y="{y - SMALL * 0.95:.1f}" width="{w:.1f}" height="{SMALL * 1.35:.1f}" rx="6" fill="{chips[chip]}"/>')
  c.text(x, y, text, SMALL, anchor=anchor, halo=not chip)


def step_badge(c, a, b, n, side=-1, t=0.5):
  mx, my = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
  ang = math.atan2(b[1] - a[1], b[0] - a[0])
  if abs(math.cos(ang)) >= 0.5:
    x, y = mx, my + 30 * -side
  else:
    x, y = mx + 30 * side, my
  c.out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="{c.bg}" stroke="{c.ink}" stroke-width="2"/>')
  c.out.append(f'<text x="{x:.1f}" y="{y + 7:.1f}" text-anchor="middle" font-family="{SANS}" font-size="19" font-weight="700" fill="{c.ink}">{n}</text>')
  c.grow(x - 17, y - 17, x + 17, y + 17)


def shape(c, n, r):
  x, y, w, h = r
  ink, bg = c.ink, c.bg
  if n["shape"] == "circle":
    c.out.append(f'<ellipse cx="{x + w / 2:.1f}" cy="{y + h / 2:.1f}" rx="{w / 2:.1f}" ry="{h / 2:.1f}" fill="{bg}" stroke="{ink}" stroke-width="{LINE}"/>')
    cy = y + h / 2
  elif n["shape"] == "cylinder":
    ry = 20
    c.out.append(f'<path d="M{x:.1f} {y + ry:.1f} L{x:.1f} {y + h - ry:.1f} C{x:.1f} {y + h + ry * 0.33:.1f} {x + w:.1f} {y + h + ry * 0.33:.1f} {x + w:.1f} {y + h - ry:.1f} '
                 f'L{x + w:.1f} {y + ry:.1f}" fill="{bg}" stroke="{ink}" stroke-width="{LINE}"/>')
    c.out.append(f'<ellipse cx="{x + w / 2:.1f}" cy="{y + ry:.1f}" rx="{w / 2:.1f}" ry="{ry}" fill="{bg}" stroke="{ink}" stroke-width="{LINE}"/>')
    cy = y + h / 2 + ry * 0.6
  else:
    c.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{bg}" stroke="{ink}" stroke-width="{LINE}"/>')
    cy = y + h / 2
  c.grow(x, y, x + w, y + h)
  lines = n["label"]
  for i, t in enumerate(lines):
    c.text(x + w / 2, cy + (i - (len(lines) - 1) / 2) * NAME * 1.22 + NAME * 0.36, t, NAME, 600, "middle")


def render(spec):
  pal = hp.LIB["palettes"][spec["palette"]]
  c = Canvas(pal["ink"], pal["bg"])
  nodes = [{**n} for n in spec["nodes"]]
  for n in nodes:
    n["_w"], n["_h"] = dims(n)
  notes = [f"도형 {n['id']}의 shape {n['shape']}는 SVG에서 box로 그린다" for n in nodes
           if n["shape"] not in ("box", "cylinder", "circle")]
  byid = {n["id"]: n for n in nodes}
  if spec["layout"] == "sequence":
    draw_sequence(c, spec, nodes)
  else:
    pos, panels, titles = layout(spec, nodes)
    rects = {n["id"]: rect_of(n, pos) for n in nodes}
    for i, a in enumerate(nodes):
      for b in nodes[i + 1:]:
        if overlap(rects[a["id"]], rects[b["id"]]):
          notes.append(f"도형 {a['id']}와 {b['id']}가 겹친다")
    # 경계: 안쪽 묶음부터 멤버 상자 + 여백
    groups = {g["id"]: g for g in spec.get("groups", [])}
    depth = {gid: len(hp.ancestors(spec, gid)) for gid in groups}
    for gid in sorted(groups, key=lambda g: -depth[g]):
      rs = [rects[m] for m in groups[gid]["members"]]
      x0, y0 = min(r[0] for r in rs) - GPAD, min(r[1] for r in rs) - GTOP
      x1, y1 = max(r[0] + r[2] for r in rs) + GPAD, max(r[1] + r[3] for r in rs) + GPAD
      rects[gid] = (x0, y0, x1 - x0, y1 - y0)
    for x, y, w, h in panels:
      c.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="18" fill="none" stroke="{c.ink}" stroke-width="2"/>')
      c.grow(x, y, x + w, y + h)
    for x, y, t in titles:
      c.text(x, y, t, TITLE, 700)
    for gid in sorted(groups, key=lambda g: depth[g]):
      x, y, w, h = rects[gid]
      c.out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="6" fill="none" stroke="{c.ink}" stroke-width="2" stroke-dasharray="10 8"/>')
      c.grow(x, y, x + w, y + h)
      c.text(x + 20, y + 36, groups[gid]["label"][0], SMALL, 600)
      for n in nodes:  # 멤버가 아닌 도형이 경계 안에 들어오면 알린다
        if n["id"] not in groups[gid]["members"] and gid not in hp.ancestors(spec, n["id"]):
          r = rects[n["id"]]
          if r[0] < x + w and x < r[0] + r[2] and r[1] < y + h and y < r[1] + r[3]:
            notes.append(f"경계 {gid}가 멤버 아닌 {n['id']}와 겹친다")
    pairs = {(e["from"], e["to"]) for e in spec["edges"]}
    later = []
    for e in spec["edges"]:
      ra, rb = rects[e["from"]], rects[e["to"]]
      sa = byid[e["from"]]["shape"] if e["from"] in byid else "box"
      sb = byid[e["to"]]["shape"] if e["to"] in byid else "box"
      ca, cbb = (ra[0] + ra[2] / 2, ra[1] + ra[3] / 2), (rb[0] + rb[2] / 2, rb[1] + rb[3] / 2)
      a, b = boundary(ra, sa, cbb), boundary(rb, sb, ca)
      ang = math.atan2(b[1] - a[1], b[0] - a[0])
      off = 12 if (e["to"], e["from"]) in pairs or e["kind"] == "sync-pair" else 0
      nx, ny = -math.sin(ang) * off, math.cos(ang) * off
      a2, b2 = (a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny)
      if e["kind"] == "sync-pair":
        arrow(c, a2, b2, "sync")
        arrow(c, (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny), "sync")
      else:
        arrow(c, a2, b2, e["kind"])
      for oid, r in rects.items():
        if oid not in (e["from"], e["to"]) and oid in byid and hits(r, a2, b2):
          notes.append(f"화살표 {e['from']}->{e['to']}가 {oid}를 가로지른다: 배치(layout·key 값·nodes 순서)를 바꾼다")
      side, paired = 1, bool(off) and e["kind"] != "sync-pair"
      if paired:  # 평행한 두 선: 이름은 각자 바깥쪽에
        side = (-1 if ny > 0 else 1) if abs(math.cos(ang)) >= 0.5 else (1 if nx > 0 else -1)
      later.append((a2, b2, e, side, paired))
    for n in nodes:
      shape(c, n, rects[n["id"]])
    for a2, b2, e, side, paired in later:
      if e.get("label"):
        edge_label(c, a2, b2, e["label"], e.get("chip"), pal["chips"], side)
      if "step" in e:  # 평행선이면 번호도 바깥쪽, 출발점 가까이
        step_badge(c, a2, b2, e["step"], side if paired else -side, 0.1 if paired else 0.5)
    for x in spec.get("notes", []):  # 메모는 화살표가 닿지 않는 쪽(아래 → 위 → 오른쪽)에
      r = rects[x["node"]]
      used = {side_name(r, p) for a2, b2, e, *_ in later for p, end in ((a2, e["from"]), (b2, e["to"])) if end == x["node"]}
      if "bottom" not in used:
        c.text(r[0] + r[2] / 2, r[1] + r[3] + 36, x["text"], NOTE, anchor="middle")
      elif "top" not in used:
        c.text(r[0] + r[2] / 2, r[1] - 18, x["text"], NOTE, anchor="middle")
      else:
        c.text(r[0] + r[2] + 18, r[1] + r[3] / 2 + 7, x["text"], NOTE)
  # 그림 덩어리에 맞춘 16:9 viewBox(가로 1280 이상, 여백 8%)
  x0, y0, x1, y1 = c.box
  w, h = (x1 - x0) * 1.16, (y1 - y0) * 1.16
  w = max(w, h * 16 / 9, 1280)
  h = w * 9 / 16
  cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
  vb = (cx - w / 2, cy - h / 2, w, h)
  svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]:.1f} {vb[1]:.1f} {vb[2]:.1f} {vb[3]:.1f}">',
         f'<rect x="{vb[0]:.1f}" y="{vb[1]:.1f}" width="{vb[2]:.1f}" height="{vb[3]:.1f}" fill="{c.bg}"/>'] + c.out + ["</svg>"]
  return "\n".join(svg) + "\n", {"viewBox": [round(v, 1) for v in vb], "notes": notes}


def draw_sequence(c, spec, nodes):
  gap = max(n["_w"] for n in nodes) + 220
  xs = {n["id"]: (i - (len(nodes) - 1) / 2) * gap for i, n in enumerate(nodes)}
  top = max(n["_h"] for n in nodes)
  y = top + 90
  rows = []
  for e in spec["edges"]:
    if e.get("wait"):
      y += 70
      c.text((xs[e["from"]] + xs[e["to"]]) / 2, y - 62, e["wait"], NOTE, anchor="middle")
    rows.append(y)
    y += 92
  bottom = y
  for n in nodes:
    x = xs[n["id"]]
    c.out.append(f'<path d="M{x:.1f} {top:.1f} L{x:.1f} {bottom:.1f}" stroke="{c.ink}" stroke-width="2" stroke-dasharray="4 8"/>')
    shape(c, n, (x - n["_w"] / 2, 0, n["_w"], n["_h"]))
  c.grow(min(xs.values()), 0, max(xs.values()), bottom)
  for e, ry in zip(spec["edges"], rows):
    a, b = xs[e["from"]], xs[e["to"]]
    d = 1 if b > a else -1
    arrow(c, (a + 6 * d, ry), (b - 6 * d, ry), e["kind"])
    if e.get("label"):
      edge_label(c, (a, ry), (b, ry), e["label"], e.get("chip"), hp.LIB["palettes"][spec["palette"]]["chips"])
  right = max(xs.values()) + 70
  for sp in spec.get("spans", []):
    y0, y1 = rows[sp["first"] - 1] - 22, rows[sp["last"] - 1] + 22
    c.out.append(f'<path d="M{right:.1f} {y0:.1f} L{right + 16:.1f} {y0:.1f} L{right + 16:.1f} {y1:.1f} L{right:.1f} {y1:.1f}" fill="none" stroke="{c.ink}" stroke-width="2"/>')
    for i, t in enumerate(sp["label"]):
      c.text(right + 34, (y0 + y1) / 2 + (i - (len(sp["label"]) - 1) / 2) * NOTE * 1.3 + 7, t, NOTE)
  note_x = right + (34 + max((tw(t, NOTE) for sp in spec.get("spans", []) for t in sp["label"]), default=0) + 30 if spec.get("spans") else 0)
  for x in spec.get("notes", []):
    c.text(note_x, rows[x["edge"] - 1] + 7, x["text"], NOTE)


def selftest():
  ex = HERE.parent / "references" / "example"
  for path in sorted(ex.glob("*.json")):
    spec = json.loads(path.read_text(encoding="utf-8"))
    svg, info = render(spec)
    vb = info["viewBox"]
    assert abs(vb[2] / vb[3] - 16 / 9) < 0.01, "viewBox는 16:9"
    for n in spec["nodes"]:
      for t in n["label"]:
        assert f">{escape(t)}</text>" in svg, f"{path.name}: 도형 이름 {t}"
    assert "<image" not in svg and "filter" not in svg and "linearGradient" not in svg
    assert svg.count('stroke-dasharray="10 8"') == len(spec.get("groups", []))
    assert svg.count("<circle") == sum(1 for e in spec["edges"] if "step" in e), f"{path.name}: step 원 수"
  print("selftest ok")


def main(argv):
  if argv[:1] == ["--selftest"]:
    return selftest()
  if len(argv) < 2:
    sys.exit(__doc__)
  src = Path(argv[0])
  spec = json.loads(src.read_text(encoding="utf-8"))
  hp.extend(src.resolve().parent)
  rows = hp.check(spec)
  if hp.score(rows) < 100:
    hp.report(rows)
    sys.exit("FAIL 항목을 고친 뒤 다시 그리세요")
  svg, info = render(spec)
  Path(argv[1]).write_text(svg, encoding="utf-8")
  vb = info["viewBox"]
  print(f"viewBox {vb[2]:.0f}x{vb[3]:.0f} -> {argv[1]}")
  for n in info["notes"]:
    print(f"확인 필요: {n}")
  if "--png" in argv:
    w = 1920
    html_svg = svg.replace("<svg ", f'<svg width="{w}" height="{w * 9 // 16}" ', 1)
    tmp = Path(argv[1]).with_suffix(".tmp.svg")
    tmp.write_text(html_svg, encoding="utf-8")
    cb.to_png(tmp, argv[argv.index("--png") + 1], (w, w * 9 // 16))
    tmp.unlink()


if __name__ == "__main__":
  main(sys.argv[1:])
