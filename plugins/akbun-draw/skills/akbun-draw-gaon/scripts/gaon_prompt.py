"""gaon 스타일 이미지 생성 프롬프트를 spec(JSON)에서 조립하고 채점한다.

  build <spec.json> [-o prompt.txt]   채점 후 100점이면 프롬프트를 쓴다(없으면 stdout)
  check <spec.json>                   채점표만 출력
  --selftest                          자체 검사
"""
import json
import re
import sys
from pathlib import Path

REF = Path(__file__).resolve().parent.parent / "references"

B, E = r"(?<![\w-])", r"(?![\w-])"  # 낱말 단위: 하이픈으로 이은 말은 한 낱말
BANNED_FACE = B + r"((?<!clock )faces?|eyes?|nose|mouths?|smil\w*|grin\w*|frown\w*|expressions?|lips)" + E
BANNED_STYLE = B + r"(3d|photo\w*|realistic|anime|cartoon\w*|gradients?|neon|shad(ing|ed|ow|ows)|glossy|watercolou?r|bold|thick|crosshatch\w*|hatch\w*|perspective|isometric|vanishing)" + E
BANNED_TEXT = B + r"(texts?|letter(s|ing)?|words?|written|logos?|says|numbers?|digits?|captions?|labels?)" + E + r"|\"|(?<!\w)'|'(?!\w)"
BANNED_LAYOUT = (B + r"(foreground|background|(on|at|to|from|in|near|along) the (far |upper |lower )?(left|right|cent(er|re)|middle|corner|top|bottom)"
                 r"|(left|right)[- ]hand|(left|right|upper|lower) (side|half|third|edge|corner))" + E)
NO_TEXT = "No written words, letters or numbers anywhere; signboards, posters and labels stay blank."


def load(name):
    return {r["id"]: r for r in (json.loads(l) for l in (REF / name).read_text().splitlines() if l.strip())}


def words(s):
    return len(str(s).split())


def lst(spec, key):
    v = spec.get(key, [])
    return v if isinstance(v, list) else []


def named(spec):
    """강조색을 칠할 수 있는 이름들: 구조물·세부·사람의 머리·옷·든 물건(doing)·동물·소품."""
    out = []
    for s in lst(spec, "structures"):
        out += [s.get("what", "")] + list(s.get("details", []))
    for f in lst(spec, "figures"):
        out += [f.get("head", ""), f.get("garment", ""), f.get("doing", "")]
    out += [a.get("what", "") for a in lst(spec, "animals")] + lst(spec, "props")
    return [str(n).lower() for n in out]


def free_text(spec):
    """모델이 직접 쓴 글만 모은다."""
    parts = [spec.get("scene", "")] + lst(spec, "lights") + named(spec)
    parts += [f.get("who", "") for f in lst(spec, "figures")]
    parts += [a.get("doing", "") for a in lst(spec, "animals")] + [a.get("on", "") for a in lst(spec, "accents")]
    return " ".join(map(str, parts))


def shape_ok(spec):
    """키마다 형식(문자열·문자열 목록·객체 목록)이 맞는지. 틀리면 나머지 채점을 하지 않는다."""
    def strs(v):
        return isinstance(v, list) and all(isinstance(x, str) for x in v)

    def objs(key, fields, listfield=None):
        v = spec.get(key, [])
        return isinstance(v, list) and all(isinstance(o, dict) and all(isinstance(o.get(k, ""), str) for k in fields)
                                           and (listfield is None or strs(o.get(listfield, []))) for o in v)
    return (isinstance(spec, dict) and all(isinstance(spec.get(k, ""), str) for k in ("time", "weather", "canvas", "pen", "scene"))
            and strs(spec.get("props", [])) and strs(spec.get("lights", []))
            and objs("structures", ("what",), "details") and objs("figures", ("who", "head", "garment", "doing"))
            and objs("animals", ("what", "doing")) and objs("accents", ("color", "on")))


def check(spec):
    """(항목, 통과 여부, 이유) 목록. 항목 하나 = 1점, 점수 = 통과 수 / 항목 수 × 100(내림)."""
    if not shape_ok(spec):
        return [("types", False, "time·weather·canvas·pen·scene은 문자열, props·lights·details는 문자열 목록, "
                                 "structures·figures·animals·accents는 객체 목록이고 그 안의 값은 문자열")]
    tim, can, pen, acc = load("times.jsonl"), load("canvases.jsonl"), load("pens.jsonl"), load("accents.jsonl")
    wea = load("weathers.jsonl")
    sts, figs, ans, props = lst(spec, "structures"), lst(spec, "figures"), lst(spec, "animals"), lst(spec, "props")
    lights, accents = lst(spec, "lights"), lst(spec, "accents")
    text, names = free_text(spec), named(spec)
    night = spec.get("time") == "night"

    def has(term):
        """on은 강조색을 칠할 항목 정확히 하나에만 낱말 단위로 들어 있어야 한다."""
        t = str(term).lower().strip()
        return t not in ("", "a", "an", "the") and sum(bool(re.search(B + re.escape(t) + E, n)) for n in names) == 1
    return [
        ("time", spec.get("time") in tim, f"times.jsonl id: {sorted(tim)}"),
        ("canvas", spec.get("canvas") in can, f"canvases.jsonl id: {sorted(can)}"),
        ("pen", spec.get("pen") in pen, f"pens.jsonl id: {sorted(pen)}"),
        ("weather", spec.get("weather") in wea, f"weathers.jsonl id: {sorted(wea)}"),
        ("scene length", 6 <= words(spec.get("scene", "")) <= 30, f"scene {words(spec.get('scene', ''))}단어, 6~30단어"),
        ("structures", 1 <= len(sts) <= 4 and all(words(s.get("what", "")) >= 2 and 2 <= len(s.get("details", [])) <= 6 for s in sts),
         f"구조물 {len(sts)}개, 1~4개. 각 what 2단어 이상, details 2~6개"),
        ("figures", len(figs) <= 5 and all(words(f.get("who", "")) >= 2 and words(f.get("head", "")) >= 2
                                           and words(f.get("garment", "")) >= 2 and words(f.get("doing", "")) >= 2 for f in figs),
         f"사람 {len(figs)}명, 0~5명. 각 who(관사 포함)·head·garment·doing 2단어 이상"),
        ("animals", len(ans) <= 3 and all(words(a.get("what", "")) >= 2 and words(a.get("doing", "")) >= 2 for a in ans),
         f"동물 {len(ans)}마리, 0~3마리. 각 what·doing 2단어 이상"),
        ("props", len(props) <= 6 and len({str(p).lower() for p in props}) == len(props), f"소품 {len(props)}개(중복 없이), 0~6개"),
        ("lights", (2 <= len(lights) <= 5) if night else not lights, f"빛 {len(lights)}개. night면 2~5개, day면 0개"),
        ("accents", 1 <= len(accents) <= 2 and len({a.get("color") for a in accents}) == len(accents)
         and all(a.get("color") in acc and has(a.get("on", "")) for a in accents)
         and not (night and any(a.get("color") == "indigo" for a in accents)),
         f"강조색 1~2개(색 중복 없이, night면 indigo 제외), color는 accents.jsonl id {sorted(acc)}, on은 structures·figures head/garment/doing·animals·props 중 정확히 한 항목에 낱말 단위로 든 말"),
        ("english", text.isascii(), "모델이 쓴 글은 영어(ASCII)만"),
        ("no faces", not (bad := re.search(BANNED_FACE, text, re.I)), f"걸린 말 {bad[0] if bad else '없음'}. face·eyes·nose·mouth·smile·expression 금지"),
        ("no banned style", not (bad := re.search(BANNED_STYLE, text, re.I)),
         f"걸린 말 {bad[0] if bad else '없음'}. 3d·photo·realistic·anime·cartoon·gradient·neon·shading·shadow·glossy·watercolor·bold·thick·hatch·perspective·isometric 금지"),
        ("no layout", not (bad := re.search(BANNED_LAYOUT, text, re.I)), f"걸린 말 {bad[0] if bad else '없음'}. foreground·background, on the left·in the corner·at the top 같은 배치 구절 금지(top hat·corner shop은 됨)"),
        ("no lettering", not (bad := re.search(BANNED_TEXT, text, re.I)), f"걸린 말 {bad[0] if bad else '없음'}. text·letters·words·logo·number·label·caption·따옴표 금지"),
    ]


def score(rows):
    return sum(ok for _, ok, _ in rows) * 100 // len(rows)


def build(spec):
    style, tim, can = load("style.jsonl"), load("times.jsonl"), load("canvases.jsonl")
    pen, acc, wea = load("pens.jsonl"), load("accents.jsonl"), load("weathers.jsonl")
    t = tim[spec["time"]]
    fill = dict(t["colors"], canvas=can[spec["canvas"]]["prompt"])
    sts = " ".join(f"{i}. {s['what']} (details: {'; '.join(s['details'])})." for i, s in enumerate(spec["structures"], 1))
    figs = " ".join(f"{i}. {f['who']} (head: {f['head']}; clothes: {f['garment']}) who {f['doing']}."
                    for i, f in enumerate(spec.get("figures", []), 1)) or "none."
    ans = " ".join(f"{i}. {a['what']} that {a['doing']}." for i, a in enumerate(spec.get("animals", []), 1)) or "none."
    props = ", ".join(spec.get("props", [])) or "none beyond the structures"
    accents = "; ".join(f"{acc[a['color']]['hex']} only on {a['on']}" for a in spec["accents"])
    colors = ", ".join(f"{k} {v}" for k, v in t["colors"].items())
    rules = " ".join(style[k]["prompt"].format(**fill) for k in style if k != "medium")
    parts = [
        style["medium"]["prompt"].format(**fill),
        t["prompt"].format(**fill),
        wea[spec["weather"]]["prompt"].format(stars=", a pale thin crescent moon and a few small stars" if spec["time"] == "night" else "",
                                               night_snow=" On this dark paper the snow caps and dots are filled with the pale line color instead." if spec["time"] == "night" else ""),
        f"SCENE: {spec['scene']}",
        f"STRUCTURES ({len(spec['structures'])}): {sts}",
        f"PEOPLE ({len(spec.get('figures', []))}): {figs}",
        f"ANIMALS ({len(spec.get('animals', []))}): {ans}",
        f"PROPS: {props}.",
    ]
    if spec.get("lights"):
        parts.append(f"LIGHT SOURCES (the only things that glow): {', '.join(spec['lights'])}.")
    parts += [
        f"ACCENT COLORS: {accents}. No other color anywhere" + (" except the warm glow of LIGHT SOURCES." if spec.get("lights") else "."),
        f"BASE COLORS: {colors}.",
        f"STYLE: {rules} {pen[spec['pen']]['prompt']}",
        f"TEXT: {NO_TEXT}",
        "DO NOT: no faces or facial features, no thick or bold outlines, no hatching or cast shadows, no perspective "
        "or isometric views, no gradients on objects, no extra accent colors, no busy sky, no photorealism, no 3D, "
        "no anime, no existing characters or brands, no frame or border, no watermark, no captions.",
    ]
    return "\n\n".join(parts)


def report(rows):
    for name, ok, why in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {name:16} {why}")
    print(f"score {score(rows)}")


def selftest():
    snow = {k: v["prompt"] for k, v in load("weathers.jsonl").items()}["snow"]
    assert "{night_snow}" in snow and "{stars}" in load("weathers.jsonl")["clear"]["prompt"]
    good = {
        "time": "day", "canvas": "wide", "pen": "steady", "weather": "clear",
        "scene": "A quiet ferry landing on a bright morning as the first passengers arrive.",
        "structures": [{"what": "a wooden ticket office", "details": ["a corrugated roof", "slatted shutters", "a wall clock"]}],
        "figures": [{"who": "a woman", "head": "a low bun", "garment": "a long belted coat", "doing": "waits with a basket"}],
        "animals": [{"what": "a small terrier", "doing": "sniffs a rope"}],
        "props": ["coiled ropes", "a red buoy"], "lights": [],
        "accents": [{"color": "vermilion", "on": "red buoy"}],
    }
    assert score(check(good)) == 100, check(good)
    out = build(good)
    assert "#C8402E only on red buoy" in out and "#FDFCF8" in out and "landscape 16:9" in out and "{" not in out
    assert "LIGHT SOURCES" not in out and "steady and smooth" in out and "a woman (head: a low bun" in out
    assert "slanting" in build(dict(good, weather="rain")) and "small round dots" in build(dict(good, weather="snow"))
    night = dict(good, time="night", lights=["the office window", "a lamp post"])
    assert score(check(night)) == 100 and "#1D2340" in build(night) and "INVERTED" in build(night)
    assert "LIGHT SOURCES" in build(night)
    assert not dict((n, ok) for n, ok, _ in check(dict(good, time="night")))["lights"]
    assert not dict((n, ok) for n, ok, _ in check(dict(good, lights=["a lamp"])))["lights"]
    assert "wobble" in build(dict(good, pen="wobble")) and "2:1" in build(dict(good, canvas="panorama"))
    two = dict(good, accents=[{"color": "vermilion", "on": "buoy"}, {"color": "indigo", "on": "coat"}])
    assert score(check(two)) == 100
    assert score(check(dict(good, accents=[{"color": "teal", "on": "a"}]))) < 100
    assert score(check(dict(good, accents=[{"color": "teal", "on": "bus"}]))) < 100
    assert score(check(dict(good, accents=[{"color": "teal", "on": "buoy"}, {"color": "teal", "on": "coat"}]))) < 100
    assert score(check(dict(good, props=["a red buoy", "a buoy rack"], accents=[{"color": "teal", "on": "buoy"}]))) < 100  # on이 두 항목에 걸림
    assert score(check(dict(night, accents=[{"color": "indigo", "on": "coat"}]))) < 100
    assert score(check(dict(good, accents=[{"color": "brick", "on": "basket"}]))) == 100  # 든 물건(doing)도 강조 대상
    assert score(check(dict(good, accents=[{"color": "indigo", "on": "coat"}]))) == 100
    assert score(check(dict(good, props=["a Red buoy", "a red buoy"]))) < 100
    assert score(check(dict(good, scene="A ferry landing with a kiosk on the left side of the pier."))) < 100
    assert score(check(dict(good, weather="fog"))) < 100
    for broken in (dict(good, structures=["a shop"]), dict(good, time=["day"]), dict(good, props="coiled ropes"),
                   dict(good, figures="abc"), dict(good, structures=[{"what": "a shop", "details": [1, 2]}]), ["x"]):
        assert score(check(broken)) == 0
    assert score(check(dict(good, props=["a baker's cart", "a top-down crate"], accents=[{"color": "brick", "on": "cart"}]))) == 100
    assert score(check(dict(good, props=["a sign with 'OPEN'"]))) < 100
    assert score(check(dict(good, scene="An old man reading a paper by the ferry office at dawn."))) == 100
    bad = dict(good, canvas="x", figures=[{"who": "woman", "head": "a bun", "garment": "a coat", "doing": "waits here"}], scene="A smiling bold face.", props=["a", "a"],
               structures=[{"what": "shop", "details": ["a sign that says OPEN"]}])
    failed = {n for n, ok, _ in check(bad) if not ok}
    assert {"canvas", "figures", "scene length", "structures", "props", "no faces", "no banned style", "no lettering"} <= failed, failed
    assert not dict((n, ok) for n, ok, _ in check(dict(good, scene="조용한 아침 나루터에 첫 손님이 도착한다")))["english"]
    print("selftest ok")


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    if len(argv) < 2 or argv[0] not in ("build", "check"):
        sys.exit(__doc__)
    spec = json.loads(Path(argv[1]).read_text())
    rows = check(spec)
    report(rows)
    if argv[0] == "check":
        sys.exit(0 if score(rows) == 100 else 1)
    if score(rows) < 100:
        sys.exit("FAIL 항목을 고친 뒤 다시 build 하세요")
    out = build(spec)
    if "-o" in argv:
        Path(argv[argv.index("-o") + 1]).write_text(out + "\n")
    else:
        print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
