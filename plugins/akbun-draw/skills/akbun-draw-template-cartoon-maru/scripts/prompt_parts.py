"""akbun-draw skill들이 함께 쓰는 프롬프트 문장과 검사 조각. 구도 문장은 references/composition.jsonl에서 고친다.

  --selftest   자체 검사
"""
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
SKILLS = Path(__file__).resolve().parents[2]
BANNED = re.compile(r"(?i)\b(fonts?|typefaces?|typography)\b")  # 글씨체는 폰트 이름이 아니라 획 모양으로 묘사한다
ARTICLE = re.compile(r"(?i)^(an?|the)\s+")
# 팔레트가 색을 정하는 그림체에서 spec이 다른 색을 부르지 못하게 막는 말. 흰색·검정·회색은 종이와 잉크로 그리므로 뺀다.
COLOR_WORDS = re.compile(r"(?i)\b(red|orange|yellow|green|blue|navy|purple|violet|pink|teal|turquoise|brown|beige|golden|crimson|scarlet|maroon|mustard|burgundy|mint|indigo|lavender)\b(?!-)")
# 색이 아니라 사물 이름인 말
COLOR_NOUNS = re.compile(r"(?i)\b(red beans?|green (teas?|onions?|beans?)|brown rice|blue cheese|mint (leaf|leaves|tea)|mustard (jar|seeds?)|orange (juice|slices?|peels?|trees?)|"
                         r"(an|peeled|ripe|sliced|half an) oranges?(?=$|[,.]| (on|with|in|and|that|beside)\b))")


def color_word(text):
    """글에 든 색 이름 하나. 없으면 None. 사물 이름(red bean, a peeled orange)은 세지 않는다."""
    m = COLOR_WORDS.search(COLOR_NOUNS.sub("", text))
    return m and m[0]
ASPECT = re.compile(r"(?i)\s*(single[- ]panel\s*|,?\s*(landscape|portrait|square)\s+\d+:\d+)")
NO_FACE_TICKS = "no short straight tick, motion, surprise or emphasis lines around a face or head, even if the art style allows comic marks; marks drawn on the cheeks stay."
LETTERING = ("LETTERING: every letter is hand-lettered as part of the artwork, drawn with the same pen and medium as the lines "
             "of the illustration: rounded, slightly uneven hand strokes of even weight; the letters themselves have no outline and no shadow. "
             "Write each Korean text exactly as given, character by character, with correct Hangul spelling. "
             "Do not add any other words, letters, captions, signatures or watermarks anywhere.")


def quote(text):
    """그림에 쓸 글자. 줄바꿈을 기호로 넘기면 그 기호까지 그리므로 줄마다 따로 인용한다."""
    rows = text.split("\n")
    return f'"{text}"' if len(rows) == 1 else "two lines, " + ", ".join(f'line {i} "{r}"' for i, r in enumerate(rows, 1))


def composition(*skip):
    """구도 규칙 문장. 말풍선이 없는 그림은 composition("bubble")로 뺀다."""
    rows = [json.loads(ln) for ln in (Path(__file__).resolve().parents[1] / "references" / "composition.jsonl").read_text().splitlines() if ln.strip()]
    return "COMPOSITION: " + " ".join(r["prompt"] for r in rows if r["id"] not in skip)


def style_parts(spec):
    """(그림체 문장, 남은 {자리표시자} 목록)."""
    ref = SKILLS / spec.get("style", "") / "references"
    if not (ref / "style.jsonl").is_file():
        return spec.get("style_text", ""), []
    rows = [json.loads(ln) for ln in (ref / "style.jsonl").read_text().splitlines() if ln.strip()]
    pals = [json.loads(ln) for ln in (ref / "palettes.jsonl").read_text().splitlines() if ln.strip()] if (ref / "palettes.jsonl").is_file() else []
    pal = next((p for p in pals if p["id"] == spec.get("palette")), pals[0] if pals else {})
    fill = {k: v for k, v in pal.items() if isinstance(v, str)} | pal.get("colors", {}) | spec.get("fill", {})
    text = " ".join(r["prompt"] for r in rows)
    missing = sorted(set(re.findall(r"\{(\w+)\}", text)) - set(fill))
    text = ASPECT.sub("", re.sub(r"\{(\w+)\}", lambda m: fill.get(m[1], m[0]), text))
    if pal.get("colors"):
        text += " COLOR PALETTE: " + "; ".join(f"{k} {v}" for k, v in pal["colors"].items()) + "."
    return text, missing


def bad_palette(spec):
    """palette를 적었는데 스타일 skill palettes.jsonl에 그 id가 없으면 True. 빼면 첫 줄을 쓰므로 False."""
    f = SKILLS / spec.get("style", "") / "references" / "palettes.jsonl"
    if not spec.get("palette") or not f.is_file():
        return False
    return spec["palette"] not in {json.loads(ln)["id"] for ln in f.read_text().splitlines() if ln.strip()}


if __name__ == "__main__" and sys.argv[1:] == ["--selftest"]:
    assert quote("버스 왔어?") == '"버스 왔어?"' and quote("아직...\n10분") == 'two lines, line 1 "아직...", line 2 "10분"'
    assert color_word("a red scarf") == "red" and color_word("red bean bun") is None and color_word("a peeled orange") is None
    assert "bubble" in composition() and "bubble" not in composition("bubble").lower()
    agent = (SKILLS.parent / "agents" / "akbun-draw-review-loupe.md").read_text()
    ids = [json.loads(ln)["id"] for ln in (Path(__file__).resolve().parents[1] / "references" / "composition.jsonl").read_text().splitlines() if ln.strip()]
    assert all(f"`{i}`" in agent for i in ids), "리뷰 agent가 구도 규칙을 모두 판정"
    assert style_parts({"style": "akbun-draw-motion-doodle", "style_text": "x"}) == ("x", [])
    assert "season" in style_parts({"style": "akbun-draw-bori"})[1]  # season 같은 값은 spec이 채운다
    assert style_parts({"style": "akbun-draw-bori", "fill": {"season": "autumn", "line": "#5A4636"}})[1] == []
    moss = style_parts({"style": "akbun-draw-moss", "palette": "moss", "fill": {"canvas": "landscape 16:9"}})[0]
    assert "16:9" not in moss, "자리표시자로 들어온 비율도 지운다"
    assert bad_palette({"style": "akbun-draw-wash", "palette": "no-such"}) and not bad_palette({"style": "akbun-draw-wash"})
    print("selftest ok")
