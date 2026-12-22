"""akbun-edit-deck-motion: 렌더 폴더(디자인 원천이 export한 폴더)에 움직임·타이밍을 입힌다.

  plan  RENDER -o edit.json       deck의 페이지 순서와 자막으로 시간표 초안을 만든다(hold·in 자동).
  check RENDER edit.json          페이지가 deck에 있는지, 시간이 맞는지, 자막을 읽을 시간이 되는지 본다.
  build RENDER edit.json -o OUT   OUT = 렌더 폴더 + edit.json/edit.js(시작·끝 확정) + motion.js + video.html.
                                  영상 도구는 OUT만 읽는다. video.html?t=초 로 한 프레임, ?play=1 로 재생.
  srt   RENDER edit.json -o FILE  같은 시간표로 SRT 자막을 쓴다.
  sheet RENDER edit.json -o PNG   전환 중간·머무는 시작 시각의 프레임을 모은 콘택트 시트(눈으로 확인용).
  --selftest [RENDER]             시간표·자막·검사를 시험하고, RENDER를 주면 보간 값·실제 프레임·sheet까지 확인한다.

타이밍 계산은 이 파일에만 있고, 보간(움직임)은 motion.js에만 있다.
실행: uv run --no-project --python 3.12 --with pillow python -I <skill>/scripts/motion.py ...
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULTS = {"fps": 30, "cps": 7.0, "minHold": 2.0, "tail": 1.0, "stepIn": 0.8, "slideIn": 0.5, "ease": "inOut"}
CHROME = [os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
          "/Applications/Chromium.app/Contents/MacOS/Chromium",
          r"C:\Program Files\Google\Chrome\Application\chrome.exe", "google-chrome", "chromium"]


def deck_pages(render):
    deck = json.loads((Path(render) / "deck.json").read_text(encoding="utf-8"))
    pages = []
    for si, s in enumerate(deck["slides"]):
        steps = s.get("steps") or []
        caption = s.get("caption", "")
        for k in range(max(1, len(steps))):
            if steps and steps[k].get("caption"):
                caption = steps[k]["caption"]
            pages.append({"slide": si, "step": k, "caption": caption})
    return pages


def read_time(caption, cps):
    """자막을 읽는 데 필요한 초: 공백을 뺀 글자 수 / 초당 글자 수."""
    return len(re.sub(r"\s", "", caption)) / cps


def plan(render):
    o = dict(DEFAULTS)
    pages = []
    for i, p in enumerate(deck_pages(render)):
        prev = pages[-1] if pages else None
        tin = 0 if prev is None else (o["slideIn"] if prev["slide"] != p["slide"] else o["stepIn"])
        hold = max(o["minHold"], round(read_time(p["caption"], o["cps"]) + o["tail"], 1))
        pages.append({"slide": p["slide"], "step": p["step"], "in": tin, "hold": hold, "ease": o["ease"]})
    return {"fps": o["fps"], "cps": o["cps"], "pages": pages}


def resolve(render, edit):
    """시작·끝 시각을 확정하고 자막을 붙인다. 페이지 i는 [start, start+in+hold) 동안 보이고, 앞 in초가 전환이다."""
    caps = {(p["slide"], p["step"]): p["caption"] for p in deck_pages(render)}
    t, out = 0.0, []
    for p in edit["pages"]:
        q = dict(p)
        q["start"] = round(t, 3)
        t += p.get("in", 0) + p["hold"]
        q["end"] = round(t, 3)
        q["caption"] = caps.get((p["slide"], p["step"]), "")
        out.append(q)
    return {"fps": edit.get("fps", 30), "duration": round(t, 3), "pages": out}


def check(render, edit):
    errors, warnings = [], []
    caps = {(p["slide"], p["step"]): p["caption"] for p in deck_pages(render)}
    for i, p in enumerate(edit["pages"], 1):
        key = (p.get("slide"), p.get("step"))
        if key not in caps:
            errors.append(f"페이지 {i}: deck에 없는 slide {key[0]} step {key[1]}")
            continue
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
        if not num(p.get("hold")) or p["hold"] <= 0 or not num(p.get("in", 0)) or p.get("in", 0) < 0:
            errors.append(f"페이지 {i}: hold는 0보다 큰 숫자, in은 0 이상 숫자여야 함")
            continue
        if i == 1 and p.get("in", 0):
            errors.append("페이지 1: 앞 장면이 없으므로 in은 0")
        need = read_time(caps[key], edit.get("cps", DEFAULTS["cps"]))
        if p.get("hold", 0) < need:
            warnings.append(f"페이지 {i}: hold {p.get('hold')}초 < 자막 읽는 시간 {need:.1f}초")
        if p.get("ease", "inOut") not in ("inOut", "out", "linear"):
            errors.append(f"페이지 {i}: ease는 inOut·out·linear 중 하나")
    return errors, warnings


def build(render, edit, out):
    render, out = Path(render).resolve(), Path(out).resolve()
    if out != render and render in out.parents:
        sys.exit("편집 폴더를 렌더 폴더 안에 만들 수 없습니다(복사가 중첩됨). 다른 경로를 주세요.")
    html = (render / "render.html").read_text(encoding="utf-8")
    if "</body>" not in html:
        sys.exit("render.html에 </body>가 없어 motion.js를 붙일 수 없습니다(렌더 폴더 계약 확인).")
    if out != render:
        shutil.copytree(render, out, dirs_exist_ok=True)
    timeline = resolve(render, edit)
    (out / "edit.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "edit.js").write_text("window.EDIT=" + json.dumps(timeline, ensure_ascii=False) + ";\n", encoding="utf-8")
    shutil.copy(HERE / "motion.js", out / "motion.js")
    tags = '<script src="edit.js"></script><script src="motion.js"></script>\n'
    (out / "video.html").write_text(html.replace("</body>", tags + "</body>", 1), encoding="utf-8")
    return timeline


def srt(timeline):
    """자막 줄. 이어지는 페이지가 같은 자막이면 한 줄로 합친다(전환 중에 꺼졌다 켜지지 않게, motion.js captionAt과 같은 규칙)."""
    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    cues = []
    for p in timeline["pages"]:
        if not p["caption"]:
            continue
        if cues and cues[-1]["text"] == p["caption"] and abs(cues[-1]["end"] - p["start"]) < 1e-6:
            cues[-1]["end"] = p["end"]
        else:
            cues.append({"start": p["start"] + p.get("in", 0), "end": p["end"], "text": p["caption"]})
    lines = []
    for n, c in enumerate(cues, 1):
        lines += [str(n), f"{ts(c['start'])} --> {ts(c['end'])}", c["text"], ""]
    return "\n".join(lines)


def chrome():
    for c in CHROME:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    sys.exit("Chrome/Chromium을 찾지 못했습니다. CHROME 환경 변수로 경로를 지정하세요.")


def sample_times(timeline):
    """페이지마다 전환 30% 지점(있으면)과 머무는 구간 시작 직후. 슬라이드 전환의 50% 지점은 빈 배경이라 피한다."""
    ts = []
    for p in timeline["pages"]:
        if p.get("in"):
            ts.append(round(p["start"] + p["in"] * 0.3, 3))
        ts.append(round(p["start"] + p.get("in", 0) + min(0.2, p["hold"] / 2), 3))
    return ts


def sheet(render, edit, png):
    from PIL import Image, ImageDraw
    with tempfile.TemporaryDirectory() as d:
        timeline = build(render, edit, d)
        times = sample_times(timeline)
        frames = []
        for i, t in enumerate(times):
            f = Path(d) / f"f{i:03d}.png"
            subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1920,1080",
                            "--virtual-time-budget=20000", f"--screenshot={f}", (Path(d) / "video.html").as_uri() + f"?t={t}&caption=1"],
                           capture_output=True, timeout=120)
            if not f.exists():
                sys.exit(f"t={t} 프레임 캡처 실패")
            frames.append((t, f))
        cols = 3
        rows = math.ceil(len(frames) / cols)
        img = Image.new("RGB", (640 * cols, 360 * rows), "white")
        for i, (t, f) in enumerate(frames):
            im = Image.open(f).convert("RGB").resize((640, 360))
            ImageDraw.Draw(im).text((10, 10), f"t={t:.2f}s", fill="yellow")
            img.paste(im, (640 * (i % cols), 360 * (i // cols)))
        img.save(png)
    return times


def _chrome_run(url, *extra):
    r = subprocess.run([chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1920,1080",
                        "--virtual-time-budget=20000", *extra, url], capture_output=True, text=True, timeout=120)
    return r.stdout


def moving_probe(render):
    """같은 id 상자가 x 100 → 300으로 옮겨 가는 덱으로 보간과 실제 그리기를 확인한다.
    - probe: 전환 25% 지점 x = 100 + 200 × inOut(0.25) = 112.5 (이징 종류까지 구분)
    - 픽셀: 전환 중간 프레임이 앞·뒤 정지 프레임과 모두 다르다(그리기·섞기가 실제로 일어남)"""
    from PIL import Image, ImageChops
    with tempfile.TemporaryDirectory() as d:
        r = Path(d) / "r"
        shutil.copytree(render, r)
        deck = {"slides": [{"id": "m", "type": "content", "header": "이동 시험",
                            "elements": [{"id": "b", "type": "box", "x": 100, "y": 400, "w": 200, "h": 100, "label": "B"}],
                            "steps": [{"caption": "앞"}, {"set": {"b": {"x": 300}}, "caption": "뒤"}]}]}
        (r / "deck.json").write_text(json.dumps(deck, ensure_ascii=False), encoding="utf-8")
        (r / "deck.js").write_text("window.DECK=" + json.dumps(deck, ensure_ascii=False) + ";\n", encoding="utf-8")
        e = {"fps": 30, "cps": 7, "pages": [{"slide": 0, "step": 0, "in": 0, "hold": 1}, {"slide": 0, "step": 1, "in": 1, "hold": 1}]}
        build(r, e, r)
        dom = _chrome_run((r / "video.html").as_uri() + "?probe=1.25", "--dump-dom")
        m = re.search(r'<pre id="report">(.*?)</pre>', dom, re.S)
        assert m, "probe 결과 없음"
        x = next(el for el in json.loads(m.group(1).replace("&quot;", '"')) if el["id"] == "b")["x"]
        assert abs(x - 112.5) < 0.5, f"전환 25% x={x}, 기대 112.5"
        shots = {}
        for name, t in (("a", 0.5), ("mid", 1.5), ("b", 2.5)):
            f = Path(d) / f"{name}.png"
            _chrome_run((r / "video.html").as_uri() + f"?t={t}", f"--screenshot={f}")
            assert f.exists(), f"t={t} 캡처 실패"
            shots[name] = Image.open(f).convert("RGB")
        for other in ("a", "b"):
            assert ImageChops.difference(shots["mid"], shots[other]).getbbox(), f"전환 중간 프레임이 {other} 정지 프레임과 같음"


def selftest(render=None):
    with tempfile.TemporaryDirectory() as d:
        r = Path(d) / "render"
        r.mkdir()
        deck = {"slides": [{"type": "question", "caption": "질문"},
                           {"type": "content", "elements": [], "steps": [{"caption": "가나다라마바사아자차카타파하"}, {}]}]}
        (r / "deck.json").write_text(json.dumps(deck, ensure_ascii=False), encoding="utf-8")
        e = plan(r)
        assert [(p["slide"], p["step"], p["in"]) for p in e["pages"]] == [(0, 0, 0), (1, 0, 0.5), (1, 1, 0.8)], e
        assert e["pages"][1]["hold"] == 3.0, e          # 14자 / 7cps + 1 = 3.0
        tl = resolve(r, e)
        assert tl["pages"][2]["caption"] == "가나다라마바사아자차카타파하"   # 캡션 없는 단계는 앞 자막을 잇는다
        assert tl["pages"][1]["start"] == tl["pages"][0]["end"] and tl["duration"] == tl["pages"][-1]["end"]
        out = srt(tl)
        assert "00:00:02,500 --> " in out, out
        assert out.count("가나다라마바사아자차카타파하") == 1, out    # 같은 자막이 이어지면 한 줄
        errs, warns = check(r, {"cps": 7, "pages": [{"slide": 5, "step": 0, "in": 0, "hold": 1},
                                                    {"slide": 1, "step": 0, "in": 0.5, "hold": 0.5},
                                                    {"slide": 1, "step": 1, "in": 0.5},
                                                    {"slide": 1, "step": 1, "in": 0.5, "hold": "3"}]})
        assert any("deck에 없는" in x for x in errs) and any("읽는 시간" in x for x in warns), (errs, warns)
        assert sum("숫자" in x for x in errs) == 2, errs                 # hold 없음, hold 문자열
    if render:
        moving_probe(render)
        e = plan(render)
        errs, _ = check(render, e)
        assert not errs, errs
        with tempfile.TemporaryDirectory() as d:
            png = Path(d) / "s.png"
            sheet(render, e, png)
            assert png.exists()
    print("selftest ok")


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", nargs="?", const="", metavar="RENDER")
    ap.add_argument("cmd", nargs="?", choices=["plan", "check", "build", "srt", "sheet"])
    ap.add_argument("render", nargs="?")
    ap.add_argument("edit", nargs="?")
    ap.add_argument("-o", dest="out")
    a = ap.parse_args(argv)
    if a.selftest is not None:
        return selftest(a.selftest or None)
    if not a.cmd or not a.render:
        ap.error("명령과 렌더 폴더가 필요합니다")
    if a.cmd != "check" and not a.out:
        ap.error(f"{a.cmd}에는 -o <출력 경로>가 필요합니다")
    if a.cmd == "plan":
        Path(a.out).write_text(json.dumps(plan(a.render), ensure_ascii=False, indent=1), encoding="utf-8")
        print(a.out)
        return
    if not a.edit:
        ap.error(f"{a.cmd}에는 edit.json 경로가 필요합니다")
    edit = json.loads(Path(a.edit).read_text(encoding="utf-8"))
    errs, warns = check(a.render, edit)
    if a.cmd == "check":
        for w in warns:
            print("경고:", w)
        for x in errs:
            print("오류:", x)
        print("ok" if not errs else "fail")
        sys.exit(1 if errs else 0)
    if errs:
        sys.exit("\n".join(errs))
    if a.cmd == "build":
        tl = build(a.render, edit, a.out)
        print(f"{a.out} ({tl['duration']}초, {len(tl['pages'])}페이지)")
    elif a.cmd == "srt":
        Path(a.out).write_text(srt(resolve(a.render, edit)), encoding="utf-8")
        print(a.out)
    elif a.cmd == "sheet":
        sheet(a.render, edit, a.out)
        print(a.out)


if __name__ == "__main__":
    main(sys.argv[1:])
