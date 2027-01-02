"""crumb 스타일 이미지 생성 프롬프트를 spec(JSON)에서 조립하고 채점한다.

  build <spec.json> [-o prompt.txt]   채점 후 100점이면 프롬프트를 쓴다(없으면 stdout)
  check <spec.json>                   채점표만 출력
  --selftest                          자체 검사
"""
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
REF = Path(__file__).resolve().parent.parent / "references"
for name in ("akbun-draw-template-cartoon-maru", "akbun-draw-camera"):
    sys.path.insert(0, str(REF.parent.parent / name / "scripts"))
from camera_prompt import PLAIN_GROUND, bad_camera, framing  # noqa: E402
from prompt_parts import LETTERING  # noqa: E402

CHAR_KEYS = {"what", "doing", "expression", "look_at"}
KEYS = {"canvas", "moment", "characters", "props", "caption", "camera"}
BANNED = (r"\b(3d|photos?|photographs?|photorealistic|realistic|anime|gradients?|neon|glossy|watercolou?r|vector|font|typeface|"
          r"cheerfully|joyfully|smil(e[sd]?|ing)|grin(s|ned|ning)?|laugh(s|ed|ing)?|cry(ing)?|crie[sd]|blush(es|ed|ing)?|tears?|teardrops?|"
          r"sparkles?|sweat(s|ed|ing)?|happily|sadly|angrily)\b")
# 풍경을 부르는 말. 배경이 종이 그대로라는 규칙을 프롬프트만으로는 못 막는다.
# ponytail: 자주 쓰는 낱말만 막는다. 다른 말로 풍경이 새면 여기에 더한다.
SCENERY = (r"\b(sunrises?|sunsets?|dawn|dusk|sky|skies|clouds?|horizon|sea(?! (turtles?|otters?|lions?|horses?|urchins?))|ocean|beach(es)?|pier|harbou?r|river|lake|forests?|"
           r"mountains?(?! goats?)|fields?(?! (mouse|mice))|streets?|city|skyline|rooms?|rain|rainy|snow(?! (leopards?|goose|geese))|snowy|wind|windy|wet|night(?! guards?)|evening|morning|gym|landscapes?)\b")
DONT = ("DO NOT: no photographic or realistic faces, no 3D, no smooth vector look, no gradients, no scenery even if the moment names a place, time or weather, no white eyeballs, "
        "no cheek blush, no existing mascots or known cartoon characters, no signature, no watermark.")


def load(name):
    return {r["id"]: r for r in (json.loads(ln) for ln in (REF / name).read_text().splitlines() if ln.strip())}


def bad_types(spec):
    """형식이 틀린 자리 목록. 하나라도 있으면 다른 항목은 채점하지 않는다."""
    if not isinstance(spec, dict):
        return ["spec은 객체"]
    chars, props = spec.get("characters", []), spec.get("props", [])
    out = [k for k in ("canvas", "moment", "caption", "camera") if k in spec and not isinstance(spec[k], str)]
    if not isinstance(props, list) or not all(isinstance(p, str) for p in props):
        out.append("props는 글자 목록")
    if not isinstance(chars, list) or not all(isinstance(c, dict) and all(isinstance(v, str) for v in c.values()) for c in chars):
        out.append("characters는 글자 값만 든 객체 목록")
    return out


def check(spec):
    """(항목, 통과 여부, 이유) 목록. 항목 하나 = 1점, 점수 = 통과 수 / 항목 수 × 100(내림)."""
    if bad_types(spec):
        return [("types", False, f"형식 오류: {bad_types(spec)}")]
    chars, props, cap = spec.get("characters", []), spec.get("props", []), spec.get("caption", "")
    words = len(spec.get("moment", "").split())
    text = " ".join([spec.get("moment", "")] + [f"{c.get('what', '')} {c.get('doing', '')} {c.get('look_at', '')}" for c in chars] + props)
    extra = (set(spec) - KEYS) | {k for c in chars for k in set(c) - CHAR_KEYS}
    faces = load("expressions.jsonl")
    seen = [c.get("what", "") for c in chars] + props
    lost = [c["look_at"] for c in chars if c.get("look_at") and not any(
        re.search(rf"\b{re.escape(w)}\b", s, re.I) for s in seen if s != c.get("what") for w in re.findall(r"\w+", c["look_at"]) if w.lower() not in ("a", "an", "the", "of", "in", "on"))]
    cam = bad_camera(spec["camera"], len(chars), PLAIN_GROUND) if "camera" in spec else None
    place = re.search(SCENERY, text, re.I)
    found = re.search(BANNED, text, re.I)
    return [
        ("keys", not extra, f"모르는 키: {sorted(extra)}"),
        ("canvas", spec.get("canvas") in load("canvases.jsonl"), f"canvases.jsonl id: {sorted(load('canvases.jsonl'))}"),
        ("moment length", 6 <= words <= 30, f"moment {words}단어, 6~30단어(경계 포함)"),
        ("character count", 1 <= len(chars) <= 3, f"캐릭터 {len(chars)}명, 1~3명(경계 포함)"),
        ("character fields", bool(chars) and all(len(c.get(k, "").split()) >= 2 for c in chars for k in ("what", "doing")),
         "캐릭터마다 what·doing 각 영어 2단어 이상"),
        ("expression", bool(chars) and all(c.get("expression") in faces for c in chars), f"캐릭터마다 expressions.jsonl id: {sorted(faces)}"),
        ("look_at", all("look_at" not in c or (1 <= len(c["look_at"].split()) <= 6 and faces.get(c.get("expression"), {}).get("look")) for c in chars),
         "look_at은 영어 1~6단어(경계 포함), look이 false인 표정에는 쓰지 않음"),
        ("look_at target", not lost, f"look_at은 props나 다른 캐릭터의 what에 있는 것만: {lost}"),
        ("props", len(props) <= 3 and len(set(props)) == len(props) and all(p.strip() for p in props), f"소품 {len(props)}개, 0~3개(경계 포함), 중복·빈 값 없이"),
        ("caption", bool(re.fullmatch(r"[^\n\"{}]{0,12}", cap)) and (not cap or bool(cap.strip())), f"caption {len(cap)}자, 0~12자(공백 포함), 줄바꿈·큰따옴표·중괄호 없이, 공백만은 안 됨"),
        ("camera", not cam, str(cam)),
        ("english", text.isascii(), "caption 밖의 글은 영어(ASCII)만"),
        ("no scenery words", not place, f"풍경 낱말: {place[0] if place else '없음'}"),
        ("no banned words", not found, f"금지 낱말(표정은 expression으로): {found[0] if found else '없음'}"),
    ]


def score(rows):
    return sum(ok for _, ok, _ in rows) * 100 // len(rows)


def build(spec):
    style, colors = load("style.jsonl"), load("palettes.jsonl")["white"]["colors"]
    cap = spec.get("caption")
    faces = load("expressions.jsonl")

    def person(i, c):
        look = f" Looking at {c['look_at']}." if c.get("look_at") else ""
        return f"{i}. {c['what']}, {c['doing']}. EXPRESSION {faces[c['expression']]['prompt']}.{look}"

    return "\n\n".join([
        *framing(spec.get("camera")),
        f"{style['medium']['prompt']} {load('canvases.jsonl')[spec['canvas']]['prompt']}.",
        f"MOMENT: {spec['moment']}",
        f"CHARACTERS ({len(spec['characters'])}): " + " ".join(person(i, c) for i, c in enumerate(spec["characters"], 1)),
        f"PROPS (nothing else): {', '.join(spec['props']) if spec.get('props') else 'none'}.",
        "COLORS: " + "; ".join(f"{k} {v}" for k, v in colors.items()) + ". Any other color is faded to the same softness.",
        "STYLE: " + " ".join(r["prompt"].format(**colors) for k, r in style.items() if k != "medium"),
        f'TEXT: write exactly "{cap}" once in {colors["ink"]}. {LETTERING}' if cap else "TEXT: no words, letters or numbers anywhere.",
        DONT,
    ])


def selftest():
    for f in sorted((REF / "example").glob("*.json")):
        spec = json.loads(f.read_text())
        assert score(check(spec)) == 100, (f.name, check(spec))
        assert f.with_suffix(".txt").read_text().strip() == build(spec), f"{f.name}: 예시 txt를 다시 build 하세요"
    good = {"canvas": "square", "moment": "A heron waits for a slow elevator with groceries.",
            "characters": [{"what": "a grey heron", "doing": "holds a bag", "expression": "tired", "look_at": "the elevator door"}], "props": ["an elevator door"], "caption": "또 만원"}
    out = build(good)
    assert score(check(good)) == 100 and '"또 만원"' in out and "#3A2C24" in out and "{" not in out
    assert "EXPRESSION tired:" in out and "Looking at the elevator door." in out
    for e in load("expressions.jsonl"):
        assert f"EXPRESSION {load('expressions.jsonl')[e]['prompt']}" in build(dict(good, characters=[dict(good["characters"][0], expression=e)]))
    assert "no words" in build(dict(good, caption="")) and "PROPS (nothing else): an elevator door" in out
    assert build(dict(good, camera="close")).startswith("FRAMING")
    bad = dict(good, canvas="x", moment="Smiling heron at sunset.", characters=[{"what": "heron", "doing": "x", "expression": "nope", "look_at": "a flying pizza"}], props=list("abcd"),
               caption="열세 글자를 넘는 긴 문구", camera="tilt", palette="white")
    failed = {n for n, ok, _ in check(bad) if not ok}
    assert failed == {n for n, _, _ in check(bad)} - {"character count", "english"}, failed
    assert not dict((n, ok) for n, ok, _ in check(dict(good, moment="엘리베이터를 기다리는 왜가리 한 마리와 봉투")))["english"]
    assert not dict((n, ok) for n, ok, _ in check(dict(good, characters=[])))["character count"]
    for wrong in (dict(good, props="laptop"), dict(good, caption=None), dict(good, characters=["x"]), []):
        assert [n for n, _, _ in check(wrong)] == ["types"], wrong
    one = good["characters"][0]
    for wrong in (dict(good, props=[""]), dict(good, caption="   "), dict(good, camera="wide"), dict(good, props=["the sky"]),
                  dict(good, characters=[dict(one, expression="happy")]), dict(good, characters=[dict(one, look_at="the sunset")]),
                  dict(good, moment="A heron laughed and cried at everyone nearby.")):
        assert score(check(wrong)) < 100, wrong
    assert score(check(dict(good, characters=[dict(one, what="a sea turtle in a vest")]))) == 100
    assert score(check(dict(good, characters=[dict(one, what="an office worker", doing="carefully holds a kitchen knife")]))) == 100
    print("selftest ok")


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    if len(argv) not in (2, 4) or argv[0] not in ("build", "check") or (len(argv) == 4 and argv[2] != "-o"):
        sys.exit(__doc__)
    spec = json.loads(Path(argv[1]).read_text())
    rows = check(spec)
    for name, ok, why in rows:
        print(f"{'PASS' if ok else 'FAIL'}  {name:16} {why}", file=sys.stderr)
    print(f"score {score(rows)}", file=sys.stderr)
    if score(rows) < 100:
        sys.exit("FAIL 항목을 고친 뒤 다시 돌리세요")
    if argv[0] == "check":
        return
    if len(argv) == 4:
        Path(argv[3]).write_text(build(spec) + "\n")
    else:
        print(build(spec))


if __name__ == "__main__":
    main(sys.argv[1:])
