"""terminal-typing: 명령을 터미널 창에 한 글자씩 타이핑하는 1920x1080 mp4를 만든다. 명령은 실행하지 않는다.

uv run --no-project --python 3.12 --with pillow python scripts/terminal.py check  spec.json
uv run --no-project --python 3.12 --with pillow python scripts/terminal.py still  spec.json out.png   # 마지막 화면 한 장
uv run --no-project --python 3.12 --with pillow python scripts/terminal.py render spec.json out.mp4
uv run --no-project --python 3.12 --with pillow python scripts/terminal.py selftest

spec 형식은 SKILL.md. 색·크기·속도 값은 references/style.json 하나에서 읽는다.
글꼴은 D2Coding(SIL OFL)을 공식 배포처에서 받아 ~/.cache/akbun-terminal-typing/fonts에 둔다. TERMINAL_FONT로 경로를 바꿀 수 있다.
"""
import io, json, os, subprocess, sys, tempfile, unicodedata, urllib.request, zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
STYLE = json.loads((HERE.parent / "references" / "style.json").read_text())
W, H, FPS = STYLE["canvas"]["width"], STYLE["canvas"]["height"], STYLE["canvas"]["fps"]
C, WIN, FT, TM = STYLE["colors"], STYLE["window"], STYLE["font"], STYLE["timing"]
PROMPT, CURSOR = STYLE["prompt"], STYLE["cursor"]
ROWS = (WIN["h"] - WIN["first_line_y"] - 20) // FT["line_height"]
CACHE = Path.home() / ".cache" / "akbun-terminal-typing" / "fonts"
OFFLINE = False  # selftest가 네트워크 없이 돌도록 Pillow 기본 글꼴을 쓴다
KINDS = {"cmd", "out", "note", "pause"}
SPEC_KEYS = {"title", "lines", "cps", "hold"}


# ---------- 글꼴 ----------
def font_path():
  if os.environ.get("TERMINAL_FONT"):
    return Path(os.environ["TERMINAL_FONT"])
  path = CACHE / FT["member_suffix"]
  if not path.exists():
    CACHE.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(FT["zip_url"], timeout=120) as r, zipfile.ZipFile(io.BytesIO(r.read())) as z:
      member = next((n for n in z.namelist() if n.endswith(FT["member_suffix"])), None)
      if member is None:
        sys.exit(f"글꼴 zip에 {FT['member_suffix']}가 없다. style.json font 값을 확인한다")
      tmp = path.with_suffix(".tmp")
      tmp.write_bytes(z.read(member))
      tmp.replace(path)  # 받다가 끊겨도 깨진 글꼴이 캐시에 남지 않게
  return path


def load_font(size):
  return ImageFont.load_default(size) if OFFLINE else ImageFont.truetype(str(font_path()), size)


# ---------- 줄 나누기와 화면 상태 ----------
def cells(s):
  """화면 칸 수. 한글·전각 문자는 2칸"""
  return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in s)


def chunks(s, n):
  """n칸을 넘지 않게 줄을 자른다"""
  out, cur, w = [], "", 0
  for ch in s:
    cw = cells(ch)
    if w + cw > n:
      out.append(cur)
      cur, w = "", 0
    cur += ch
    w += cw
  out.append(cur)
  return out[:1] + [c.lstrip(" ") for c in out[1:]]  # 이어지는 줄은 공백으로 시작하지 않는다


def states(spec, cols):
  """[(rows, cursor, 초)]. rows는 [(글자, 색 이름)] 목록의 목록, cursor는 "on"(타이핑 중) 또는 "blink"(기다림)"""
  cps, step = float(spec.get("cps", TM["cps"])), TM["chars_per_step"]
  out, rows = [], []

  def snap(cursor, sec):
    out.append(([r[:] for r in rows], cursor, sec))

  for ln in spec["lines"]:
    if "cmd" in ln:
      cmd, base = ln["cmd"], len(rows)
      rows.append([(PROMPT, "accent")])
      snap("blink", TM["before_type"])
      for i in range(step, len(cmd) + step, step):
        parts = chunks(cmd[:i], cols - cells(PROMPT))  # 이어지는 줄은 프롬프트 폭만큼 들여 쓴다
        rows[base:] = [[(PROMPT if j == 0 else " " * cells(PROMPT), "accent"), (p, "text")] for j, p in enumerate(parts)]
        snap("on", min(step, len(cmd) - i + step) / cps)
      snap("blink", TM["after_type"])
    elif "out" in ln or "note" in ln:
      for text in str(ln.get("out", ln.get("note"))).split("\n"):
        rows.extend([(c, "dim")] for c in chunks(text, cols))
        snap("none", TM["out_line"])
    elif "pause" in ln:
      snap("blink", float(ln["pause"]))
  rows.append([(PROMPT, "accent")])
  snap("blink", float(spec.get("hold", TM["hold"])))
  return out


def num(v, lo, hi):
  """lo 초과 hi 이하 숫자. bool은 숫자로 보지 않는다"""
  return isinstance(v, int | float) and not isinstance(v, bool) and lo < v <= hi


def check(spec):
  """틀린 spec이면 이유 목록, 맞으면 빈 목록"""
  errs = [f"모르는 key: {k}" for k in spec if k not in SPEC_KEYS]
  if "title" in spec and not isinstance(spec["title"], str):
    errs.append("title은 문자열")
  if "hold" in spec and not num(spec["hold"], 0, 10):
    errs.append("hold는 0초 초과 10초 이하")
  lines = spec.get("lines")
  if not isinstance(lines, list) or not lines:
    return [*errs, "lines가 비었다"]
  if not any("cmd" in ln for ln in lines if isinstance(ln, dict)):
    errs.append("cmd 줄이 하나도 없다")
  for i, ln in enumerate(lines):
    if not isinstance(ln, dict) or len(set(ln) & KINDS) != 1 or set(ln) - KINDS:
      errs.append(f"lines[{i}]: cmd, out, note, pause 중 key 하나만 쓴다")
    elif any(k in ln and not isinstance(ln[k], str) for k in ("cmd", "out", "note")):
      errs.append(f"lines[{i}]: cmd, out, note는 문자열")
    elif "cmd" in ln and (not ln["cmd"].strip() or "\n" in ln["cmd"]):
      errs.append(f"lines[{i}]: cmd는 빈 줄이나 여러 줄일 수 없다. 여러 명령은 cmd 줄을 나눈다")
    elif "pause" in ln and not num(ln["pause"], 0, 10):
      errs.append(f"lines[{i}]: pause는 0초 초과 10초 이하")
  if "cps" in spec and not (num(spec["cps"], 0, 80) and spec["cps"] >= 5):
    errs.append("cps는 5~80")
  return errs


# ---------- 그리기 ----------
class Painter:
  def __init__(self, title):
    self.font = load_font(FT["size"])
    self.cw = self.font.getlength("a")  # 반각 한 칸 폭. 한글은 2칸
    self.cols = int((WIN["w"] - 2 * WIN["pad_x"]) // self.cw)
    self.base = Image.new("RGB", (W, H), C["bg"])
    d = ImageDraw.Draw(self.base)
    x, y, w, h = WIN["x"], WIN["y"], WIN["w"], WIN["h"]
    d.rounded_rectangle([x, y, x + w, y + h], WIN["radius"], fill=C["window"])
    s = WIN["dot_size"]
    for i in range(3):
      dx = x + 28 + i * WIN["dot_gap"]
      d.ellipse([dx, y + 26, dx + s, y + 26 + s], fill=C["dot"])
    if title:
      d.text((x + w / 2, y + WIN["title_y"]), title, fill=C["dim"], font=load_font(WIN["title_size"]), anchor="mm")

  def frame(self, rows, cursor_on):
    im = self.base.copy()
    d = ImageDraw.Draw(im)
    shown = rows[-ROWS:]  # 창에 다 안 들어가면 위 줄부터 밀려 올라간다
    for k, runs in enumerate(shown):
      runs = list(runs)
      if cursor_on and k == len(shown) - 1:
        runs.append((CURSOR, "accent"))
      col, y = 0, WIN["y"] + WIN["first_line_y"] + k * FT["line_height"]
      for text, color in runs:
        d.text((WIN["x"] + WIN["pad_x"] + col * self.cw, y), text, fill=C[color], font=self.font)
        col += cells(text)
    return im


def frames(spec):
  """(Image, 반복 프레임 수)를 차례로 낸다. 프레임 수는 누적 시각을 반올림해 길이가 밀리지 않게 한다"""
  p = Painter(spec.get("title", ""))
  t, done = 0.0, 0
  for rows, cursor, sec in states(spec, p.cols):
    start, t = t, t + sec
    end = round(t * FPS)
    cache = {}
    for f in range(done, end):
      on = cursor == "on" or (cursor == "blink" and int((f / FPS - start) / TM["blink"]) % 2 == 0)
      if on not in cache:
        cache[on] = p.frame(rows, on).tobytes()
      yield cache[on]
    done = end


def load(path):
  spec = json.loads(Path(path).read_text(encoding="utf-8"))
  errs = check(spec)
  if errs:
    sys.exit("spec 오류\n- " + "\n- ".join(errs))
  return spec


def render(spec, out):
  proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", str(out)], stdin=subprocess.PIPE)
  n = 0
  try:
    for buf in frames(spec):
      proc.stdin.write(buf)
      n += 1
    proc.stdin.close()
  except BrokenPipeError:
    pass
  if proc.wait():
    sys.exit(f"ffmpeg 실패: 출력 경로 {out}를 확인한다")
  return n / FPS


def still(spec, out):
  p = Painter(spec.get("title", ""))
  rows, _, _ = states(spec, p.cols)[-1]
  p.frame(rows, True).save(out)


# ---------- 검사 ----------
def selftest():
  global OFFLINE
  OFFLINE = not os.environ.get("TERMINAL_FONT")
  assert WIN["y"] + WIN["h"] <= H * 0.85, "창은 아래 15% 자막 자리 위에 둔다"
  assert chunks("abc de", 3) == ["abc", "de"], "이어지는 줄은 공백으로 시작하지 않는다"
  assert check({"lines": [{"cmd": "a"}], "hold": -1}) and check({"lines": [{"cmd": 1}]}) and check({"lines": [{"cmd": "a"}, {"pause": True}]})
  assert cells("ab") == 2 and cells("가a") == 3
  assert chunks("abcdef", 4) == ["abcd", "ef"] and chunks("가나다", 4) == ["가나", "다"]
  spec = {"title": "demo", "cps": 20, "hold": 1.0,
          "lines": [{"note": "# 설치"}, {"cmd": "pip install foo"}, {"out": "Successfully installed foo"}, {"pause": 0.5}, {"cmd": "foo --help"}]}
  assert check(spec) == []
  assert check({"lines": [{"out": "x"}]}) == ["cmd 줄이 하나도 없다"]
  assert check({"lines": [{"cmd": "a", "out": "b"}]})
  assert check({"lines": [{"cmd": "a\nb"}]})
  assert check({"lines": [{"cmd": "a"}], "speed": 1}) == ["모르는 key: speed"]
  st = states(spec, 60)
  typing = sum(s for _, c, s in st if c == "on")
  assert abs(typing - (len("pip install foo") + len("foo --help")) / 20) < 1e-9, typing
  assert st[-1][0][-1] == [(PROMPT, "accent")] and st[-1][2] == 1.0
  long = states({"lines": [{"cmd": "x" * 130}]}, 60)
  assert len(long[-2][0]) == 3, "60칸 창에서 130자 명령은 3줄로 접힌다"
  with tempfile.TemporaryDirectory() as d:
    out = Path(d) / "t.mp4"
    sec = render(spec, out)
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)], capture_output=True, text=True, check=True)
    assert abs(float(probe.stdout) - sec) < 0.1, (probe.stdout, sec)
    still(spec, Path(d) / "s.png")
  print("selftest ok")


def main():
  cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
  if cmd == "selftest":
    return selftest()
  if cmd == "check" and len(args) == 1:
    load(args[0])
    return print("ok")
  if cmd == "still" and len(args) == 2:
    still(load(args[0]), args[1])
    return print(args[1])
  if cmd == "render" and len(args) == 2:
    sec = render(load(args[0]), args[1])
    return print(f"{args[1]} {sec:.2f}s")
  sys.exit(__doc__)


if __name__ == "__main__":
  main()
