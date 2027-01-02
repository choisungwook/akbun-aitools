# /// script
# requires-python = ">=3.12"
# dependencies = []
# ///
"""호롱 디자인 시스템 도구.

  horong.py check                          색 대비, 눈부심 상한, 색약 구분을 검사한다
  horong.py build scene.js out.html        장면 하나를 여는 즉시 재생되는 HTML로 만든다
  horong.py build scene.js out.html --tall 세로 1080x1920
"""

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOKENS = HERE.parent / "references" / "tokens.json"
# Machado 2009, 제2색약
DEUTAN = ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.01182, 0.04294, 0.968881))

Vec = tuple[float, float, float]


def linear(hex_color: str) -> Vec:
  values = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
  r, g, b = (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values)
  return r, g, b


def contrast(a: str, b: str) -> float:
  low, high = sorted(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in (linear(a), linear(b)))
  return (high + 0.05) / (low + 0.05)


def deutan_lab(hex_color: str) -> Vec:
  source = linear(hex_color)
  r, g, b = (max(0.0, sum(m * v for m, v in zip(row, source, strict=True))) for row in DEUTAN)
  xyz = ((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505, 0.2126 * r + 0.7152 * g + 0.0722 * b, (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089)
  x, y, z = (math.cbrt(v) if v > 0.008856 else 7.787 * v + 16 / 116 for v in xyz)
  return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def check(tokens: dict[str, dict]) -> list[str]:
  color = {key: value["hex"] for key, value in tokens["color"].items()}
  rule = tokens["contrast"]
  errors: list[str] = []
  for a, b, limit in rule["min"]:
    if (value := contrast(color[a], color[b])) < limit:
      errors.append(f"{a}/{b} 대비 {value:.1f}, {limit} 이상이어야 함")
  for a, b, limit in rule["max"]:
    if (value := contrast(color[a], color[b])) > limit:
      errors.append(f"{a}/{b} 대비 {value:.1f}, 눈부심 상한 {limit}")
  blind = rule["color_blind_distance"]
  for a, b in blind["pairs"]:
    if (value := math.dist(deutan_lab(color[a]), deutan_lab(color[b]))) < blind["min"]:
      errors.append(f"{a}/{b} 색약에서 차이 {value:.0f}, {blind['min']} 이상이어야 함")
  return errors


def build(scene: str, tall: bool) -> str:
  tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
  width, height = (1080, 1920) if tall else (1920, 1080)
  return (
    f'<!doctype html><meta charset="utf-8"><style>body{{margin:0;overflow:hidden;background:{tokens["color"]["BG"]["hex"]}}}svg{{display:block;width:100vw;height:100vh}}</style>'
    f'<svg id="s" width="{width}" height="{height}" viewBox="0 0 {width} {height}"></svg>\n<script>\n'
    f"const TOKENS = {json.dumps(tokens, ensure_ascii=False)};\n{(HERE / 'parts.js').read_text(encoding='utf-8')}\n{scene}\n"
    "// ?t=초 로 열면 그 순간에 멈추고 자동 재생이 꺼진다. 영상으로 뽑을 때는 ?t=0으로 연다\n"
    "const at = new URLSearchParams(location.search).get('t');\n"
    "const fail = e => { document.body.style.color = C.INK; document.body.textContent = e.message; };\n"
    "const go = ms => show(ms / 1000).then(() => requestAnimationFrame(go), fail);\n"
    "if (at !== null) show(+at).catch(fail); else requestAnimationFrame(go);\n"
    "</script>\n"
  )


def selftest() -> None:
  tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
  assert round(contrast("#000000", "#ffffff")) == 21
  assert check(tokens) == []
  tokens["color"]["INK"]["hex"] = "#ffffff"
  assert any("눈부심" in error for error in check(tokens))
  tokens["color"]["TEAL"]["hex"] = tokens["color"]["GOLD"]["hex"]
  assert any("색약" in error for error in check(tokens))
  example = (HERE.parent / "references" / "example.js").read_text(encoding="utf-8")
  assert "const film" in build(example, tall=False)
  ids = [json.loads(row)["id"] for row in (HERE.parent / "references" / "rules.jsonl").read_text(encoding="utf-8").splitlines()]
  assert len(ids) == len(set(ids))
  print("ok")


def main(args: list[str]) -> int:
  match args:
    case ["--selftest"]:
      selftest()
    case ["check"]:
      errors = check(json.loads(TOKENS.read_text(encoding="utf-8")))
      print("\n".join(errors) or "통과: 대비, 눈부심 상한, 색약 구분")
      return 1 if errors else 0
    case ["build", scene, out, *rest] if rest in ([], ["--tall"]):
      Path(out).write_text(build(Path(scene).read_text(encoding="utf-8"), tall=bool(rest)), encoding="utf-8")
      print(out)
    case _:
      print(__doc__)
      return 2
  return 0


if __name__ == "__main__":
  sys.exit(main(sys.argv[1:]))
