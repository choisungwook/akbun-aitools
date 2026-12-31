# /// script
# requires-python = ">=3.12"
# dependencies = ["pygments"]
# ///
"""spec.json 하나로 막대 인물·말풍선·큰 제목 그림(SVG)을 만든다. 좌표·글자 크기·겹침은 스크립트가 정하고 검사한다.

  uv run --no-project --python 3.12 stickman_svg.py spec.json out.svg --png out.png
  uv run --no-project --python 3.12 stickman_svg.py --selftest
"""
import argparse
import base64
import importlib.util
import json
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("codeblock_svg", HERE.parents[1] / "akbun-draw-codeblock" / "scripts" / "codeblock_svg.py")
cb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cb)  # 글자 폭 추정(title_width)과 PNG(to_png)를 가져다 쓴다

INK, CREAM, ORANGE, RED = "#1D1F23", "#F3ECDF", "#F2A065", "#C8430F"
YELLOW, WHITE, GROUND = "#FFD84A", "#FFFFFF", "#77736B"
SANS = "'Pretendard', 'Noto Sans KR', sans-serif"
# 캔버스: 크기, 가장자리 여백(좌우, 위, 아래), 가장 큰 글자(제목, 말풍선), 인물 키
CANVAS = {
  "16:9": {"size": (1280, 720), "pad": (44, 36, 36), "title": 112, "bubble": 100, "person": 380},
  "9:16": {"size": (1080, 1920), "pad": (64, 190, 230), "title": 160, "bubble": 104, "person": 860},
  "1:1": {"size": (1080, 1080), "pad": (56, 56, 56), "title": 132, "bubble": 96, "person": 560},
}
BADGE = (190, 80)  # 16:9 오른쪽 아래 재생 시간 표시 자리
# 인물 단위: 발이 y=0, 머리 위 끝이 y=-303, 앞(+x)을 본다. 팔은 어깨(0,-168)에서 팔꿈치, 손 순서
LOW, MID = ((44, -130), (66, -128)), ((46, -130), (84, -150))
DOWN = ((30, -128), (28, -88))
POSES = {  # (앞팔, 뒤팔, 발 벌림)
  "stand": (DOWN, DOWN, 31),
  "walk": (((34, -130), (58, -112)), ((34, -130), (46, -98)), 46),
  "wave": (((46, -150), (84, -186)), DOWN, 31),
  "thumb": (((44, -142), (80, -172)), DOWN, 31),
  "point": (((48, -160), (100, -164)), DOWN, 31),
  "think": (((48, -126), (24, -178)), DOWN, 31),
  "shrug": (((46, -132), (80, -164)), ((46, -132), (80, -164)), 31),
  "cheer": (((58, -196), (86, -262)), ((58, -196), (86, -262)), 40),
}
BUSY = {"wave": "front", "thumb": "front", "point": "front", "think": "front", "shrug": "both", "cheer": "both"}
THUMB = "M80 -172 L102 -172 L102 -198 L76 -198 Z M88 -198 L88 -222"
MOODS = {
  "smile": "M2 -228 Q16 -214 32 -228",
  "sad": "M4 -218 Q17 -232 30 -218",
  "flat": "M4 -224 L30 -224",
  "surprised": "M15 -230 C24 -230 24 -214 15 -214 C6 -214 6 -230 15 -230 Z",
  "laugh": "M0 -232 L32 -232 C30 -204 2 -204 0 -232 Z",
  "angry": "M4 -218 Q17 -230 30 -218 M-14 -277 L4 -269 M34 -277 L20 -269",
}
# 소품: 손이 (0,0). hold=low는 내린 손(바닥까지 128), mid는 가슴 앞 손
PROPS = {
  "suitcase": ("low", "back", "M0 4 L0 44 M-31 44 L31 44 L31 116 L-31 116 Z M-19 126 L-19 126.1 M19 126 L19 126.1"),
  "bag": ("low", "back", "M-16 26 L0 0 L16 26 M-30 26 L30 26 L30 84 L-30 84 Z"),
  "phone": ("mid", "front", "M-14 -38 L14 -38 L14 14 L-14 14 Z M0 0 L0 0.1"),
  "cup": ("mid", "front", "M-17 -30 L-13 16 L13 16 L17 -30 Z M16 -20 C36 -20 32 6 14 4"),
  "box": ("mid", "front", "M-8 -46 L62 -46 L62 18 L-8 18 Z M27 -46 L27 -22"),
  "laptop": ("mid", "front", "M-10 4 L48 4 L62 -40"),
  "flag": ("mid", "front", "M0 24 L0 -120 L66 -96 L0 -72"),
  "umbrella": ("mid", "front", "M8 24 L-42 -168 M-112 -162 C-100 -228 8 -240 26 -178 Z"),
}
KEYS = {
  "": {"canvas", "photo", "title", "people"},
  "photo": {"file", "focus", "dim"},
  "title": {"lines", "place"},
  "person": {"x", "face", "pose", "mood", "prop", "say"},
  "prop": {"path", "hold", "side"},
  "say": {"lines", "tone"},
}


PATH_NUMS = {"M": 2, "L": 2, "C": 6, "Q": 4}  # path 명령 하나가 먹는 숫자 수
NUM = r"-?\d+(?:\.\d+)?"  # "10-20"처럼 빼기 부호로 붙여 쓴 좌표도 두 개로 센다


def plain(line):
  return line.replace("*", "")


def width(line, size):
  """글자 폭. title_width는 영문·숫자를 0.52em으로 보므로 그보다 넓은 글자만 더한다(Pretendard ExtraBold 실측에서 올림)."""
  extra = {c: 0.52 for c in "WMmw%@…"} | {c: 0.0 for c in "Iijlftr"}
  return cb.title_width(line, size) + sum(extra.get(c, 0.25 if c.isascii() and c.isupper() else 0.17 if c.isascii() and c.isalnum() else 0.0) for c in line) * size


def image_type(file):
  """브라우저가 여는 사진 형식을 앞 바이트로 확인한다."""
  head = file.read_bytes()[:12] if file.is_file() else b""
  if head.startswith(b"\x89PNG"):
    return "image/png"
  if head.startswith(b"\xff\xd8\xff"):
    return "image/jpeg"
  return "image/webp" if head[:4] == b"RIFF" and head[8:] == b"WEBP" else None


def is_number(value):
  return isinstance(value, (int, float)) and not isinstance(value, bool)


def path_ok(path):
  """대문자 M L C Q Z 절대 좌표이고 명령마다 숫자 수가 맞는가."""
  if not isinstance(path, str) or not re.fullmatch(r"M(?:[MLCQZ\s]|-?\d+(?:\.\d+)?)+", path):
    return False
  for cmd, args in re.findall(r"([MLCQZ])([^MLCQZ]*)", path):
    count = len(re.findall(NUM, args))
    if (cmd == "Z" and count) or (cmd != "Z" and (not count or count % PATH_NUMS[cmd])):
      return False
  return True


def coords(path):
  nums = [float(n) for n in re.findall(NUM, path)]
  return list(zip(nums[::2], nums[1::2]))


def check_lines(where, lines, most, chars, errs):
  if not isinstance(lines, list) or not 1 <= len(lines) <= most or not all(isinstance(t, str) and plain(t).strip() for t in lines):
    errs.append(f"{where}: 빈 줄 없는 글자 목록 1~{most}줄이어야 함")
    return
  for t in lines:
    if any(unicodedata.category(c) == "Cc" for c in t):
      errs.append(f"{where}: 줄바꿈·제어 문자를 뺀다. 줄은 lines를 나눠 적는다: {t!r}")
    if "?" in unicodedata.normalize("NFKC", t):
      errs.append(f"{where}: 물음표를 뺀다: {t}")
    if t.count("*") % 2:
      errs.append(f"{where}: 강조 표시 *는 짝이 맞아야 함: {t}")
    if "**" in t:
      errs.append(f"{where}: 강조는 별표 하나로 감싼다: {t}")
    if len(plain(t)) > chars:
      errs.append(f"{where}: 한 줄 {chars}자 초과({len(plain(t))}자): {t}")
  if sum(t.count("*") for t in lines) > 2:
    errs.append(f"{where}: 강조는 하나까지만 쓴다")


def check_keys(where, kind, obj, errs):
  if not isinstance(obj, dict):
    errs.append(f"{where}: 객체여야 함")
    return False
  errs += [f"{where}: 모르는 키 {k}" for k in sorted(set(obj) - KEYS[kind])]
  return True


def pick(where, value, allowed, errs):
  if not isinstance(value, str) or value not in allowed:
    errs.append(f"{where}: {value}는 없음. {', '.join(allowed)} 중 하나")


def validate(spec, base):
  errs = []
  if not check_keys("spec", "", spec, errs):
    return errs
  pick("canvas", spec.get("canvas", "16:9"), CANVAS, errs)
  people = spec.get("people")
  if not isinstance(people, list) or not 1 <= len(people) <= 3:
    return [*errs, "people: 1~3명이어야 함"]
  if "photo" in spec and check_keys("photo", "photo", spec["photo"], errs):
    photo = spec["photo"]
    if not image_type(base / str(photo.get("file", ""))):
      errs.append(f"photo.file: PNG·JPEG·WebP 이미지 파일이 없음: {photo.get('file')}")
    pick("photo.focus", photo.get("focus", "center"), ("left", "center", "right"), errs)
    dim = photo.get("dim", 0.25)
    if not is_number(dim) or not 0 <= dim <= 0.7:
      errs.append("photo.dim: 0~0.7이어야 함")
  if "title" in spec and check_keys("title", "title", spec["title"], errs):
    check_lines("title", spec["title"].get("lines"), 2, 14, errs)
    pick("title.place", spec["title"].get("place", "bottom"), ("top", "bottom", "between"), errs)
    if spec["title"].get("place") == "between" and len(people) != 2:
      errs.append("title.place between은 인물이 두 명일 때만 쓴다")
  for i, p in enumerate(people):
    where = f"people[{i}]"
    if not check_keys(where, "person", p, errs):
      continue
    if not is_number(p.get("x")) or not 0 < p["x"] < 1:
      errs.append(f"{where}.x: 0과 1 사이 비율이어야 함")
    pose = p.get("pose", "stand")
    pick(f"{where}.pose", pose, POSES, errs)
    pick(f"{where}.mood", p.get("mood", "smile"), MOODS, errs)
    pick(f"{where}.face", p.get("face", "right"), ("left", "right"), errs)
    prop = p.get("prop")
    if isinstance(prop, dict):
      check_keys(f"{where}.prop", "prop", prop, errs)
      pick(f"{where}.prop.hold", prop.get("hold", "mid"), ("low", "mid"), errs)
      pick(f"{where}.prop.side", prop.get("side", "front"), ("front", "back"), errs)
      if not path_ok(prop.get("path")):
        errs.append(f"{where}.prop.path: M으로 시작하는 대문자 M L C Q Z 절대 좌표만 쓰고 숫자 수를 맞춘다(M·L 2, Q 4, C 6의 배수)")
      elif any(abs(x) > 130 or not -230 <= y <= 128 for x, y in coords(prop["path"])):
        errs.append(f"{where}.prop.path: 손 기준 x -130~130, y -230~128 안이어야 함")
    elif prop is not None:
      pick(f"{where}.prop", prop, PROPS, errs)
    if prop is not None and not errs and BUSY.get(pose) in ("both", hold(prop)[1]):
      errs.append(f"{where}: {pose} 자세가 {hold(prop)[1]} 손을 쓴다. 자세를 바꾸거나 소품을 다른 손(prop.side)으로 옮긴다")
    if "say" in p and check_keys(f"{where}.say", "say", p["say"], errs):
      check_lines(f"{where}.say", p["say"].get("lines"), 2, 10, errs)
      tone = p["say"].get("tone", "cream")
      pick(f"{where}.say.tone", tone, ("cream", "orange"), errs)
      if tone == "orange" and "*" in str(p["say"].get("lines")):
        errs.append(f"{where}.say: 강조 *는 cream 말풍선에서만 쓴다")
  return errs


def hold(prop):
  """(손 높이, 어느 손, path)"""
  if isinstance(prop, dict):
    return prop.get("hold", "mid"), prop.get("side", "front"), prop["path"]
  return PROPS[prop]


def figure(p):
  """인물 단위 그림: 선 path, 표정, 소품(path, 이동), 부분별 점 목록(겹침 검사용)."""
  pose = p.get("pose", "stand")
  front, back, gait = POSES[pose]
  prop = p.get("prop")
  shift = path = None
  if prop is not None:
    height, side, path = hold(prop)
    arm = LOW if height == "low" else MID
    front, back = (arm, back) if side == "front" else (front, arm)
    shift = (arm[1][0] * (1 if side == "front" else -1), arm[1][1])
  back = [(-x, y) for x, y in back]
  body = f"M0 -193 L0 -88 M0 -88 L{-gait} -5 L{16 - gait} -5 M0 -88 L{gait} -5 L{gait + 16} -5"
  for arm in (front, back):
    body += " M0 -168 " + " ".join(f"L{x} {y}" for x, y in arm)
  parts = [[(-52, -297), (52, -193)], [(0, -193), (-gait, -5), (gait + 16, -5)], [(0, -168), *front], [(0, -168), *back]]
  if pose == "thumb":
    body += " " + THUMB
    parts.append(coords(THUMB))
  if shift:
    parts.append([(x + shift[0], y + shift[1]) for x, y in coords(path)])
  return {"body": body, "mood": MOODS[p.get("mood", "smile")], "prop": (path, shift), "parts": parts}


def box_of(points, x, y, s, f):
  xs, ys = [x + px * s * f for px, _ in points], [y + py * s for _, py in points]
  r = 6 * s
  return (min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r)


def hit(a, b, gap=0.0):
  return a[0] < b[2] + gap and b[0] < a[2] + gap and a[1] < b[3] + gap and b[1] < a[3] + gap


def union(boxes):
  return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def place(spec, text_k, person_k):
  """글자 배율과 인물 배율 하나로 배치한다. (배치, 문제 목록)을 돌려준다."""
  conf = CANVAS[spec.get("canvas", "16:9")]
  (W, H), (mx, top, low) = conf["size"], conf["pad"]
  probs = []
  title = spec.get("title")
  where = title.get("place", "bottom") if title else None
  people = spec["people"]
  s = conf["person"] * person_k / 303
  # 제목: 먼저 크기를 정하고, 아래 제목이면 그만큼 바닥선을 올린다
  tsize = 0.0
  if title:
    tsize = min(conf["title"] * text_k, (W - 2 * mx) / max(width(plain(t), 1) for t in title["lines"]))
  th = len(title["lines"]) * tsize * 1.16 if title else 0
  ground = H - low - (th + 24 if where == "bottom" else 0)
  men = []
  for p in people:
    fig, f = figure(p), 1 if p.get("face", "right") == "right" else -1
    men.append({"p": p, "fig": fig, "f": f, "x": p["x"] * W, "y": ground, "boxes": [box_of(q, p["x"] * W, ground, s, f) for q in fig["parts"]]})
  # 말풍선: 화자 머리 위. 옆 말풍선과 겹치면 먼저 말한 쪽을 위로 올린다
  size = conf["bubble"] * text_k
  bubbles = []
  for m in men:
    if "say" not in m["p"]:
      continue
    lines = m["p"]["say"]["lines"]
    w = max(width(plain(t), size) for t in lines) + size * 0.9
    h = (len(lines) * 1.2 + 0.46) * size
    left = min(max(m["x"] - w / 2, mx), W - mx - w)
    bottom = union(m["boxes"])[1] - 14 - size * 0.38
    tip = min(b[1] for b in m["boxes"] if b[0] < m["x"] + 16 and b[2] > m["x"] - 16) - 12
    bubbles.append({"man": m, "box": (left, bottom - h, left + w, bottom), "tip": (m["x"], tip), "size": size, "lines": lines})
  for i in range(len(bubbles) - 2, -1, -1):
    for other in bubbles[i + 1:]:
      a, b = bubbles[i]["box"], other["box"]
      if hit(a, b, 16):
        h = a[3] - a[1]
        bubbles[i]["box"] = (a[0], b[1] - 20 - h, a[2], b[1] - 20)
  for b in bubbles:
    r = b["size"] * 0.42 + b["size"] * 0.24
    base = min(max(b["tip"][0], b["box"][0] + r), b["box"][2] - r)
    b["base"] = base
    b["tail"] = (min(base - b["size"] * 0.24, b["tip"][0]), b["box"][3], max(base + b["size"] * 0.24, b["tip"][0]), b["tip"][1])
  # 제목 자리
  tbox, anchor = None, "start"
  if title:
    tw = max(width(plain(t), tsize) for t in title["lines"])
    if where == "between":
      a, b = sorted((union(m["boxes"]) for m in men), key=lambda q: q[0])
      room = b[0] - a[2] - 48
      if tw > room:
        tsize, th = tsize * room / tw, th * room / tw
        tw = room
      if tsize < conf["title"] * 0.5:
        probs.append(f"두 인물 사이 {max(room, 0):.0f}px에 제목이 작아짐: 인물 x를 벌리거나 제목을 줄이거나 title.place를 bottom으로 바꾼다")
      cx, cy = (a[2] + b[0]) / 2, ground - 100 * s
      tbox, anchor = (cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2), "middle"
    else:
      y = top if where == "top" else H - low - th
      tbox = (mx, y, mx + tw, y + th)
      if (W, H) != (1280, 720):
        tbox, anchor = ((W - tw) / 2, y, (W + tw) / 2, y + th), "middle"
  # 사진이 없으면 남는 위아래 여백을 똑같이 나눈다(위 제목은 그대로 둔다)
  group = [b for m in men for b in m["boxes"]] + [b["box"] for b in bubbles] + ([tbox] if tbox and where != "top" else [])
  ceiling = tbox[3] + 24 if tbox and where == "top" else top
  up = 0.0 if "photo" in spec else max(0.0, (union(group)[1] - ceiling) / 2)

  def lift(b):
    return (b[0], b[1] - up, b[2], b[3] - up)
  for m in men:
    m["y"] -= up
    m["boxes"] = [lift(b) for b in m["boxes"]]
  for b in bubbles:
    b["box"], b["tail"], b["tip"] = lift(b["box"]), lift(b["tail"]), (b["tip"][0], b["tip"][1] - up)
  if tbox and where != "top":
    tbox = lift(tbox)
  # 검사
  for i, m in enumerate(men):
    whole = union(m["boxes"])
    if whole[0] < 16 or whole[2] > W - 16:
      probs.append(f"people[{i}] 가로로 화면 밖(x {whole[0]:.0f}~{whole[2]:.0f}, 폭 {W}): x를 안쪽으로 옮긴다")
    if whole[1] < 16:
      probs.append(f"people[{i}] 위로 화면 밖")
    probs += [f"people[{i}]와 people[{j}] 겹침: x를 벌린다" for j in range(i) if hit(whole, union(men[j]["boxes"]), 12)]
    if tbox and any(hit(b, tbox, 8) for b in m["boxes"]):
      probs.append(f"제목이 people[{i}]와 겹침")
  for i, b in enumerate(bubbles):
    name = plain(" ".join(b["lines"]))
    if b["box"][0] < mx - 1 or b["box"][2] > W - mx + 1:
      probs.append(f"말풍선 '{name}' 화면보다 넓음: 줄을 나누거나 줄인다")
    if b["box"][1] < ceiling - 1:
      probs.append(f"말풍선 '{name}' 위 자리 부족: 글을 줄이거나 제목을 다른 곳에 둔다")
    if tbox and hit(b["box"], tbox, 8):
      probs.append(f"말풍선 '{name}' 제목과 겹침")
    for m in men:
      if any(hit(b["box"], q) for q in m["boxes"]) or (m is not b["man"] and any(hit(b["tail"], q) for q in m["boxes"])):
        probs.append(f"말풍선 '{name}' 인물과 겹침: 말하는 인물의 x를 벌린다")
    for j, other in enumerate(bubbles):
      if j != i and (hit(b["tail"], other["box"]) or (j < i and hit(b["box"], other["box"]))):
        probs.append(f"말풍선 '{name}' 다른 말풍선과 겹침: 글을 줄이거나 인물 x를 벌린다")
  if tbox and (W, H) == (1280, 720) and hit(tbox, (W - BADGE[0], H - BADGE[1], W, H)):
    probs.append("제목이 오른쪽 아래 재생 시간 자리를 덮음: 제목을 줄인다")
  return {"W": W, "H": H, "s": s, "men": men, "bubbles": bubbles, "title": (tbox, tsize, anchor), "text_k": text_k, "person_k": person_k}, probs


def fit(spec):
  """크게 들어가는 배치부터 찾는다. 글자 배율을 인물 배율보다 두 배 무겁게 본다. 없으면 가장 작은 배치의 문제를 돌려준다."""
  probs = []
  for t, p in sorted(((t, p) for t in range(55, 101, 5) for p in range(60, 101, 5)), key=lambda c: (-2 * c[0] - c[1], -c[0])):
    lay, probs = place(spec, t / 100, p / 100)
    if not probs:
      return lay, []
  return None, probs


def text(line, x, y, size, fill, accent, anchor, weight=800, round_px=0.0):
  spans = "".join(f'<tspan fill="{accent}" stroke="{accent}">{escape(t)}</tspan>' if i % 2 else escape(t) for i, t in enumerate(line.split("*")))
  edge = f' stroke="{fill}" stroke-width="{round_px:.1f}" stroke-linejoin="round"'
  return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.1f}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{edge}>{spans}</text>'


def svg(spec, lay, base):
  W, H, s = lay["W"], lay["H"], lay["s"]
  photo = spec.get("photo")
  # 내보내기 크기는 배치 좌표의 2배(1:1과 9:16은 1배)
  k = 2 if (W, H) == (1280, 720) else 1
  out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * k}" height="{H * k}" viewBox="0 0 {W} {H}" font-family="{SANS}">',
         f'<rect width="{W}" height="{H}" fill="{INK}"/>']
  if photo:
    file = base / photo["file"]
    data = base64.b64encode(file.read_bytes()).decode()
    align = {"left": "xMin", "center": "xMid", "right": "xMax"}[photo.get("focus", "center")]
    out += [
      '<defs><filter id="lift" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="0" stdDeviation="7" flood-color="#000" flood-opacity="0.85"/></filter>'
      f'<linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0.45" stop-color="{INK}" stop-opacity="0"/><stop offset="1" stop-color="{INK}" stop-opacity="0.85"/></linearGradient></defs>',
      f'<image href="data:{image_type(file)};base64,{data}" width="{W}" height="{H}" preserveAspectRatio="{align}YMid slice"/>',
      f'<rect width="{W}" height="{H}" fill="{INK}" fill-opacity="{photo.get("dim", 0.25)}"/>',
      f'<rect width="{W}" height="{H}" fill="url(#shade)"/>', '<g filter="url(#lift)">']
  else:
    whole = union([b for m in lay["men"] for b in m["boxes"]])
    out.append(f'<path d="M{whole[0]:.1f} {whole[3]:.1f} L{whole[2]:.1f} {whole[3]:.1f}" stroke="{GROUND}" stroke-width="{6 * s:.1f}" stroke-linecap="round"/>')
  for m in lay["men"]:
    fig = m["fig"]
    path, shift = fig["prop"]
    out += [f'<g transform="translate({m["x"]:.1f} {m["y"]:.1f}) scale({s * m["f"]:.4f} {s:.4f})" fill="none" stroke="{CREAM}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">',
            f'<circle cx="0" cy="-245" r="52" fill="{INK}"/><path d="{fig["body"]}"/>',
            f'<path d="M-4 -256 L-4 -255.9 M27 -256 L27 -255.9" stroke-width="13"/><path d="{fig["mood"]}" stroke-width="7"/>']
    if path:
      out.append(f'<path d="{path}" transform="translate({shift[0]} {shift[1]})" stroke="{ORANGE}"/>')
    out.append("</g>")
  for b in lay["bubbles"]:
    fill = ORANGE if b["man"]["p"]["say"].get("tone") == "orange" else CREAM
    x0, y0, x1, y1 = b["box"]
    z, base_x = b["size"], b["base"]
    out += [f'<path d="M{base_x - z * 0.24:.1f} {y1 - 2:.1f} L{b["tip"][0]:.1f} {b["tip"][1]:.1f} L{base_x + z * 0.24:.1f} {y1 - 2:.1f} Z" fill="{fill}"/>',
            f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" rx="{z * 0.42:.1f}" fill="{fill}"/>']
    out += [text(t, (x0 + x1) / 2, y0 + z * (0.23 + 1.2 * i + 0.95), z, INK, RED, "middle", 700, z * 0.03) for i, t in enumerate(b["lines"])]
  box, size, anchor = lay["title"]
  if box:
    x = box[0] if anchor == "start" else (box[0] + box[2]) / 2
    out += [text(t, x, box[1] + size * (1.16 * i + 0.93), size, WHITE, YELLOW, anchor) for i, t in enumerate(spec["title"]["lines"])]
  return "\n".join([*out, "</g>" if photo else "", "</svg>"]).replace("\n\n", "\n") + "\n", (W * k, H * k)


def build(spec, base):
  errs = validate(spec, base)
  if errs:
    return None, None, errs
  lay, probs = fit(spec)
  if probs:
    return None, None, list(dict.fromkeys(probs))
  body, size = svg(spec, lay, base)
  return body, {"size": size, "lay": lay}, []


def selftest():
  examples = sorted((HERE.parent / "references" / "example").glob("*.json"))
  assert examples, "예시 spec 없음"
  for file in examples:
    body, _, errs = build(json.loads(file.read_text()), file.parent)
    assert not errs, (file.name, errs)
    ET.fromstring(body)
    assert body == file.with_suffix(".svg").read_text(), f"{file.name}: 예시 SVG가 스크립트 출력과 다름. 다시 만든다"

  def one(**kw):
    return {"people": [{"x": 0.25, **kw}]}

  def errs_of(spec):
    return " / ".join(build(spec, HERE)[2])
  # 모든 자세·표정·소품이 양쪽 방향과 모든 캔버스에서 그려진다
  for canvas in CANVAS:
    for face in ("left", "right"):
      for pose in POSES:
        assert not errs_of({"canvas": canvas, "people": [{"x": 0.5, "face": face, "pose": pose, "say": {"lines": ["가나다"]}}]}), (canvas, pose)
      for prop in PROPS:
        assert not errs_of({"canvas": canvas, "people": [{"x": 0.5, "face": face, "prop": prop, "say": {"lines": ["가나다"]}}]}), (canvas, prop)
  # 틀린 입력은 이유와 함께 막는다
  bad = {
    "물음표를 뺀다": one(say={"lines": ["갈까?"]}),
    "한 줄 10자 초과": one(say={"lines": ["가나다라마바사아자차카"]}),
    "짝이 맞아야": one(say={"lines": ["*가나"]}),
    "cream 말풍선에서만": one(say={"lines": ["*가나*"], "tone": "orange"}),
    "모르는 키": one(size=3),
    "는 없음": one(pose="fly"),
    "손을 쓴다": one(pose="wave", prop="cup"),
    "절대 좌표만": one(prop={"path": "m0 0 l3 3"}),
    "숫자 수를 맞춘다": one(prop={"path": "M0 0 L20 -20 40"}),
    "하나까지만": one(say={"lines": ["*가* *나*"]}),
    "별표 하나로": one(say={"lines": ["**가**"]}),
    "제어 문자를 뺀다": one(say={"lines": ["가\n나"]}),
    "글자 목록": one(say={"lines": 5, "tone": "orange"}),
    "0~0.7": {"photo": {"file": "none.jpg", "dim": False}, **one()},
    "안이어야 함": one(prop={"path": "M0 0 L0 300"}),
    "1~3명": {"people": []},
    "두 명일 때만": {"title": {"lines": ["가"], "place": "between"}, **one()},
    "이미지 파일이 없음": {"photo": {"file": "stickman_svg.py"}, **one()},
    "가로로 화면 밖": {"people": [{"x": 0.01}]},
    "겹침: x를 벌린다": {"people": [{"x": 0.5}, {"x": 0.52}]},
  }
  for want, spec in bad.items():
    assert want in errs_of(spec), (want, errs_of(spec))
  # 두 말풍선이 나란히 못 들어가면 먼저 말한 쪽이 위로 간다
  _, info, errs = build({"canvas": "9:16", "people": [{"x": 0.25, "say": {"lines": ["먼저 말해요"]}}, {"x": 0.75, "face": "left", "say": {"lines": ["나중에요"]}}]}, HERE)
  assert not errs, errs
  first, second = (b["box"] for b in info["lay"]["bubbles"])
  assert first[3] < second[1] and not hit(first, second)
  assert "물음표" in errs_of(one(say={"lines": ["가\u2047"]}))
  # 넓은 영문이 말풍선 안에 들어간다(Pretendard ExtraBold 실측 폭 em)
  for word, em in {"KUBERNETES": 6.45, "AWS EKS OK": 6.35, "MWMWMWMWMW": 9.6, "0123456789": 6.28}.items():
    assert width(word, 1) >= em, (word, width(word, 1))
  # 빼기 부호로 붙여 쓴 좌표도 숫자 수를 바로 센다
  assert path_ok("M0 0 L10-20") and not path_ok("M0 0 L10-20 30")
  # XML 특수 문자
  ET.fromstring(build(one(say={"lines": ["A<B&C"]}), HERE)[0])
  print(f"selftest ok: 예시 {len(examples)}개")


def main():
  parser = argparse.ArgumentParser()
  parser.add_argument("spec", nargs="?")
  parser.add_argument("out", nargs="?")
  parser.add_argument("--png")
  parser.add_argument("--selftest", action="store_true")
  args = parser.parse_args()
  if args.selftest:
    selftest()
    return
  if not args.spec or not args.out:
    parser.error("spec.json과 out.svg가 필요함")
  path = Path(args.spec)
  try:
    spec = json.loads(path.read_text())
  except (OSError, ValueError) as e:
    print(f"오류: spec을 읽을 수 없음: {e}")
    sys.exit(1)
  body, info, errs = build(spec, path.parent)
  if errs:
    print("\n".join(f"오류: {e}" for e in errs))
    sys.exit(1)
  Path(args.out).parent.mkdir(parents=True, exist_ok=True)
  Path(args.out).write_text(body)
  lay = info["lay"]
  print(f"-> {args.out} ({info['size'][0]}x{info['size'][1]}, 글자 배율 {lay['text_k']:.2f}, 인물 배율 {lay['person_k']:.2f})")
  if lay["text_k"] < 0.75:
    print("확인 필요: 글자가 많이 작아짐. 말을 줄이거나 두 줄을 한 줄로 바꾸면 커진다")
  if args.png:
    cb.to_png(args.out, args.png, info["size"])


if __name__ == "__main__":
  main()
