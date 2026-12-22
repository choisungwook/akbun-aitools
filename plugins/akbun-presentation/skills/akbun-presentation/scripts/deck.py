"""akbun-presentation deck.json 도구.

  export deck.json -o OUT     렌더 폴더(render.html, tokens.js, deck.js, deck.json, tokens.json)를 만든다.
                              영상 도구는 이 폴더만 읽는다.
  check  deck.json            render.html 검사 모드로 숫자 규칙을 검사한다. 오류가 있으면 종료 코드 1.
  png    deck.json -o OUT     페이지마다 OUT/slides/sNN-kNN.png와 OUT/contact.png를 만든다.
  pptx   deck.json -o FILE    같은 deck.json으로 편집 가능한 .pptx를 만든다(단계마다 한 장).
         [--preview]          LibreOffice가 있으면 FILE.pdf와 FILE-contact.png를 만들고 글꼴 대체를 검사한다.
  --selftest                  예시 덱 통과, 일부러 틀린 덱 실패, pptx 다시 읽기를 확인한다.

실행: uv run --no-project --python 3.12 --with python-pptx --with pillow python -I <skill>/scripts/deck.py ...
렌더·검사는 Chrome(또는 Chromium)을 헤드리스로 쓴다. 경로는 CHROME 환경 변수로 바꿀 수 있다.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TOKENS = SKILL / "references" / "tokens.json"
RENDER = SKILL / "scripts" / "render.html"
EXAMPLE = SKILL / "examples" / "vllm-batching" / "deck.json"

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "google-chrome", "chromium", "chromium-browser",
]


def chrome():
    for c in [os.environ.get("CHROME")] + CHROME_CANDIDATES:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    sys.exit("Chrome/Chromium을 찾지 못했습니다. CHROME 환경 변수로 경로를 지정하세요.")


def load(deck_path):
    deck = json.loads(Path(deck_path).read_text(encoding="utf-8"))
    tokens = json.loads(TOKENS.read_text(encoding="utf-8"))
    return deck, tokens


def export(deck_path, out):
    deck, tokens = load(deck_path)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy(RENDER, out / "render.html")
    shutil.copy(TOKENS, out / "tokens.json")
    (out / "deck.json").write_text(json.dumps(deck, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "tokens.js").write_text("window.TOKENS=" + json.dumps(tokens, ensure_ascii=False) + ";\n", encoding="utf-8")
    (out / "deck.js").write_text("window.DECK=" + json.dumps(deck, ensure_ascii=False) + ";\n", encoding="utf-8")
    return out


def _chrome(url, *extra):
    cmd = [chrome(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=1920,1080",
           "--virtual-time-budget=20000", *extra, url]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120)


def check(deck_path):
    with tempfile.TemporaryDirectory() as d:
        out = export(deck_path, d)
        dom = _chrome((out / "render.html").as_uri() + "?check=1", "--dump-dom").stdout
    m = re.search(r'<pre id="report">(.*?)</pre>', dom, re.S)
    if not m or not m.group(1).strip():
        return {"ok": False, "errors": ["render.html 검사 결과를 읽지 못함"], "pages": []}
    raw = m.group(1).replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    return json.loads(raw)


def pages(deck):
    return [(si, k) for si, s in enumerate(deck["slides"]) for k in range(max(1, len(s.get("steps") or [])))]


def png(deck_path, out):
    deck, _ = load(deck_path)
    out = Path(out)
    rd = export(deck_path, out / "render")
    (out / "slides").mkdir(parents=True, exist_ok=True)
    files = []
    for si, k in pages(deck):
        f = out / "slides" / f"s{si + 1:02d}-k{k + 1:02d}.png"
        _chrome((rd / "render.html").as_uri() + f"?slide={si}&step={k}", f"--screenshot={f}")
        files.append(f)
    from PIL import Image
    cols = 2 if len(files) > 1 else 1
    rows = (len(files) + cols - 1) // cols
    sheet = Image.new("RGB", (960 * cols, 540 * rows), "white")
    for i, f in enumerate(files):
        sheet.paste(Image.open(f).convert("RGB").resize((960, 540)), (960 * (i % cols), 540 * (i // cols)))
    sheet.save(out / "contact.png")
    return files


def stateAt(deck, si, step):
    """render.html의 stateAt과 같은 규칙(누적 show/hide/set)."""
    s = deck["slides"][si]
    els = {e["id"]: dict(e) for e in s.get("elements", [])}  # id는 validate_ids가 먼저 확인한다
    caption = s.get("caption", "")
    for st in (s.get("steps") or [])[: step + 1]:
        for i in st.get("show", []):
            els[i]["hidden"] = False
        for i in st.get("hide", []):
            els[i]["hidden"] = True
        for i, p in (st.get("set") or {}).items():
            els[i].update(p)
        if st.get("caption"):
            caption = st["caption"]
    return [e for e in els.values() if not e.get("hidden")], caption


def set_font(run, name):
    """라틴(a:latin)뿐 아니라 동아시아(a:ea)·복합(a:cs) 글꼴도 지정한다.
    font.name만 쓰면 한글이 테마 기본 글꼴로 대체된다."""
    from pptx.oxml.ns import qn
    run.font.name = name
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {})
            rPr.append(el)
        el.set("typeface", name)


def validate_ids(deck):
    """id가 없거나 겹치면 한 요소가 조용히 사라지므로 먼저 막는다(render.html 검사와 같은 규칙)."""
    seen, errs = set(), []
    for si, s in enumerate(deck["slides"], 1):
        for i, e in enumerate(s.get("elements", []), 1):
            if not e.get("id"):
                errs.append(f"slide {si}: {i}번째 요소에 id 없음")
            elif e["id"] in seen:
                errs.append(f"slide {si}: id 중복 {e['id']}")
            else:
                seen.add(e["id"])
    if errs:
        sys.exit("\n".join(errs))


def text_width(s, px_):
    """pptx 글자 상자 폭 추정: 한글·한자 1em, 그 밖 0.62em. 렌더러의 measureText를 대신한다."""
    return sum(1.0 if ord(ch) >= 0x2E80 else 0.62 for ch in s) * px_ + 16


def pptx(deck_path, out_file):
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.dml import MSO_LINE
    from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.oxml.ns import qn
    from pptx.util import Emu, Pt

    deck, T = load(deck_path)
    validate_ids(deck)
    C, R, L, S = T["colors"], T["roles"], T["layout"], T["typography"]["sizes"]
    ppi, ppt = T["canvas"]["pptx"]["pxPerIn"], T["canvas"]["pptx"]["pxPerPt"]
    E = lambda v: Emu(int(v / ppi * 914400))
    rgb = lambda k: RGBColor.from_string((C.get(k, k) or "#000000").lstrip("#"))
    size = lambda s: s if isinstance(s, (int, float)) else S[s]
    bold = lambda w: w == "emphasis"
    font = T["typography"]["family"]["pptx"]

    prs = Presentation()
    prs.slide_width, prs.slide_height = E(1920), E(1080)
    blank = prs.slide_layouts[6]

    def text(sl, s, x, y, sz="label", color="LINE", align="left", weight="base", w=None):
        p_ = size(sz)
        w = w or text_width(s, p_)
        x0 = x - w / 2 if align == "center" else x - w if align == "right" else x
        tb = sl.shapes.add_textbox(E(x0), E(y), E(w), E(p_ * 1.4))
        tf = tb.text_frame
        tf.word_wrap, tf.margin_left, tf.margin_right, tf.margin_top, tf.margin_bottom = False, 0, 0, 0, 0
        para = tf.paragraphs[0]
        para.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
        run = para.add_run()
        run.text = s
        run.font.size, run.font.bold = Pt(p_ / ppt), bold(weight)
        set_font(run, font)
        run.font.color.rgb = rgb(color)
        return tb

    def line(sl, x1, y1, x2, y2, color, width, dash=False, head=False):
        cn = sl.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, E(x1), E(y1), E(x2), E(y2))
        cn.line.color.rgb, cn.line.width = rgb(color), Pt(width / ppt)
        if dash:
            cn.line.dash_style = MSO_LINE.DASH
        if head:
            ln = cn.line._get_or_add_ln()
            te = ln.makeelement(qn("a:tailEnd"), {"type": "triangle", "w": "med", "len": "med"})
            ln.append(te)

    for si, k in pages(deck):
        s = deck["slides"][si]
        els, caption = stateAt(deck, si, k)
        sl = prs.slides.add_slide(blank)
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = rgb("BG")
        t = s.get("type", "content")
        if t == "cover":
            text(sl, s["title"], L["cover"]["x"], L["cover"]["titleY"], "coverTitle", weight="emphasis")
            if s.get("subtitle"):
                text(sl, s["subtitle"], L["cover"]["x"], L["cover"]["titleY"] + S["coverTitle"] * 1.3 + L["cover"]["subGap"], "coverSub", "BODY")
        elif t == "question":
            y0 = (1080 - (S["part"] * 1.3 + L["question"]["gap"] + S["question"] * 1.4)) / 2
            text(sl, s["part"], 960, y0, "part", "ACCENT", "center", "emphasis")
            text(sl, s["question"], 960, y0 + S["part"] * 1.3 + L["question"]["gap"], "question", "LINE", "center", "emphasis")
        else:
            if s.get("header"):
                text(sl, s["header"], L["header"]["x"], L["header"]["y"], "header", "BODY")
            for i, m in enumerate(s.get("messages", [])):
                text(sl, L["message"]["bullet"] + m, L["message"]["x"], L["message"]["y"] + i * L["message"]["lineGap"], "message", "BODY")
        for e in els:
            typ = e["type"]
            if typ == "box":
                r = R[e.get("role", "component")]
                sh = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, E(e["x"]), E(e["y"]), E(e["w"]), E(e["h"]))
                sh.shadow.inherit = False
                if r.get("fill"):
                    sh.fill.solid()
                    sh.fill.fore_color.rgb = rgb(r["fill"])
                else:
                    sh.fill.background()
                if r.get("stroke") and r.get("strokeWidth"):
                    sh.line.color.rgb, sh.line.width = rgb(r["stroke"]), Pt(r["strokeWidth"] / ppt)
                    if r.get("dash"):
                        sh.line.dash_style = MSO_LINE.DASH
                else:
                    sh.line.fill.background()
                labels = e.get("label") or []
                labels = [labels] if isinstance(labels, str) else labels
                pos = e.get("labelPos") or ("above" if e.get("role") == "boundary" else "center")
                w8 = "emphasis" if e.get("bold") else r.get("weight", "base")
                if pos == "center" and (labels or e.get("sub")):
                    tf = sh.text_frame
                    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                    tf.word_wrap = False
                    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                    items = [(l, e.get("size", "label"), r.get("text", "LINE"), w8) for l in labels]
                    if e.get("sub"):
                        items.append((e["sub"], "sub", r["text"] if (r.get("fill") or e.get("role") == "inactive") else "BODY", "base"))
                    for n, (s_, sz, colr, ww) in enumerate(items):
                        para = tf.paragraphs[0] if n == 0 else tf.add_paragraph()
                        para.alignment = PP_ALIGN.CENTER
                        run = para.add_run()
                        run.text = s_
                        run.font.size, run.font.bold = Pt(size(sz) / ppt), bold(ww)
                        set_font(run, font)
                        run.font.color.rgb = rgb(colr)
                elif labels:
                    pad = T["geometry"]["labelPad"]
                    right = pos == "top-right"
                    y = e["y"] - T["geometry"]["boundaryLabelAbove"] if pos == "above" else e["y"] + pad
                    text(sl, " ".join(labels), e["x"] + e["w"] - pad if right else e["x"] + pad, y,
                         e.get("size", "label"), r.get("text", "LINE"), "right" if right else "left", w8, w=e["w"] - 2 * pad)
            elif typ == "arrow":
                r = R[e.get("role", "flow")]
                P = e["points"]
                for n in range(len(P) - 1):
                    last = n == len(P) - 2
                    line(sl, *P[n], *P[n + 1], r["stroke"], r["strokeWidth"], r.get("dash"), last and e.get("head", True))
                if e.get("label"):
                    (ax, ay), (bx, by) = P[-2], P[-1]
                    text(sl, e["label"], e.get("labelX", (ax + bx) / 2), e.get("labelY", min(ay, by) - S["sub"] * 1.3 - 8), "sub", "BODY", "center", w=400)
            elif typ == "marker":
                r = R[e.get("role", "markerOk")]
                d = T["geometry"]["markerDiameter"]
                sh = sl.shapes.add_shape(MSO_SHAPE.OVAL, E(e["cx"] - d / 2), E(e["cy"] - d / 2), E(d), E(d))
                sh.fill.solid()
                sh.fill.fore_color.rgb = rgb(r["fill"])
                sh.line.fill.background()
                mtf = sh.text_frame
                mtf.margin_left = mtf.margin_right = mtf.margin_top = mtf.margin_bottom = 0
                mtf.word_wrap = False
                mtf.vertical_anchor = MSO_ANCHOR.MIDDLE
                mtf.paragraphs[0].alignment = PP_ALIGN.CENTER
                run = mtf.paragraphs[0].add_run()
                run.text = str(e["n"])
                run.font.size, run.font.bold = Pt(26 / ppt), True
                set_font(run, font)
                run.font.color.rgb = rgb(r["text"])
            elif typ == "cross":
                h = e.get("size", T["geometry"]["crossSize"]) / 2
                line(sl, e["cx"] - h, e["cy"] - h, e["cx"] + h, e["cy"] + h, "PROBLEM", T["geometry"]["crossStroke"])
                line(sl, e["cx"] + h, e["cy"] - h, e["cx"] - h, e["cy"] + h, "PROBLEM", T["geometry"]["crossStroke"])
            elif typ == "text":
                text(sl, e["text"], e["x"], e["y"], e.get("size", "label"), T["textColors"][e.get("color", "line")],
                     e.get("align", "left"), "emphasis" if e.get("bold") else "base")
        if s.get("footnote"):
            text(sl, s["footnote"], L["footnote"]["x"], L["footnote"]["y"], "footnote", "BODY")
        if caption:
            sl.notes_slide.notes_text_frame.text = caption
    prs.save(out_file)
    return out_file


def pptx_readback(path, deck_path):
    """pptx를 다시 읽어 장수·글자 크기·글꼴을 대조한다(이미지 렌더 없이 확인할 수 있는 것)."""
    from pptx import Presentation
    from pptx.oxml.ns import qn
    deck, T = load(deck_path)
    prs = Presentation(path)
    errors = []
    want = len(pages(deck))
    if len(prs.slides) != want:
        errors.append(f"pptx 장수 {len(prs.slides)} != 페이지 {want}")
    min_pt = T["typography"]["minPx"] / T["canvas"]["pptx"]["pxPerPt"]
    for n, sl in enumerate(prs.slides, 1):
        for sh in sl.shapes:
            if not sh.has_text_frame:
                continue
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if r.font.size and r.font.size.pt < min_pt:
                        errors.append(f"pptx {n}장: {r.font.size.pt}pt < {min_pt}pt '{r.text}'")
                    want_font = T["typography"]["family"]["pptx"]
                    ea = r._r.find(qn("a:rPr") + "/" + qn("a:ea"))
                    ea_face = ea.get("typeface") if ea is not None else None
                    if r.font.name != want_font or ea_face != want_font:
                        errors.append(f"pptx {n}장: 글꼴 latin={r.font.name} ea={ea_face}")
    return errors


SOFFICE_CANDIDATES = ["soffice", "/Applications/LibreOffice.app/Contents/MacOS/soffice",
                     r"C:\Program Files\LibreOffice\program\soffice.exe"]
FONTCONFIG_CANDIDATES = ["/opt/homebrew/etc/fonts/fonts.conf", "/usr/local/etc/fonts/fonts.conf"]


def preview(pptx_path, deck_path):
    """pptx를 LibreOffice로 PDF로 바꿔 화면을 확인한다. 맥 LibreOffice는 자체 fontconfig로는
    사용자 글꼴을 못 찾을 수 있어, Homebrew fontconfig 설정이 있으면 FONTCONFIG_FILE로 준다."""
    so = next((c for c in SOFFICE_CANDIDATES if shutil.which(c) or Path(c).exists()), None)
    if not so:
        return ["LibreOffice(soffice)가 없어 pptx 화면은 미검증"]
    pptx_path = Path(pptx_path)
    env = dict(os.environ)
    fc = next((c for c in FONTCONFIG_CANDIDATES if Path(c).exists()), None)
    if fc and "FONTCONFIG_FILE" not in env:
        env["FONTCONFIG_FILE"] = fc
    subprocess.run([so, "--headless", "--convert-to", "pdf", "--outdir", str(pptx_path.parent), str(pptx_path)],
                   capture_output=True, env=env, timeout=300)
    pdf = pptx_path.with_suffix(".pdf")
    if not pdf.exists():
        return ["LibreOffice PDF 변환 실패"]
    errors = []
    _, T = load(deck_path)
    want = T["typography"]["family"]["pptx"].replace(" ", "").lower()
    if shutil.which("pdffonts"):
        fonts = subprocess.run(["pdffonts", str(pdf)], capture_output=True, text=True).stdout.lower()
        if want not in fonts.replace(" ", ""):
            errors.append(f"PDF에 {T['typography']['family']['pptx']}가 없음: 글꼴이 대체됨(글꼴 설치·FONTCONFIG_FILE 확인)")
    if shutil.which("pdftoppm"):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["pdftoppm", "-png", "-scale-to-x", "960", "-scale-to-y", "540", str(pdf), f"{d}/p"], capture_output=True)
            files = sorted(Path(d).glob("p-*.png"), key=lambda f: int(f.stem.split("-")[1]))
            cols = 2 if len(files) > 1 else 1
            sheet = Image.new("RGB", (960 * cols, 540 * ((len(files) + cols - 1) // cols)), "white")
            for i, f in enumerate(files):
                sheet.paste(Image.open(f).convert("RGB"), (960 * (i % cols), 540 * (i // cols)))
            sheet.save(pptx_path.with_name(pptx_path.stem + "-contact.png"))
    return errors


def selftest():
    res = check(EXAMPLE)
    assert res["ok"], res["errors"]
    deck = json.loads(EXAMPLE.read_text(encoding="utf-8"))
    bad = json.loads(json.dumps(deck))
    s0 = next(s for s in bad["slides"] if s.get("elements"))
    t = next(e for e in s0["elements"] if e["type"] == "text")
    s0["elements"].append(dict(t, id="dup-overlap"))                 # 같은 자리 글자 → 겹침
    s0["elements"].append({"id": "tiny", "type": "text", "x": 900, "y": 900, "text": "작다", "size": 12})
    b = next(e for e in s0["elements"] if e["type"] == "box" and e.get("role") != "boundary")
    s0["elements"].append(dict(b))                                     # 같은 id → 중복
    s0["elements"].append({"id": "offx", "type": "box", "x": 1800, "y": 400, "w": 400, "h": 80})
    s0["elements"].append({"id": "edge", "type": "text", "x": b["x"] + 10, "y": b["y"] + b["h"] - 10, "text": "걸침", "size": "sub"})
    with tempfile.TemporaryDirectory() as d:
        bp = Path(d) / "bad.json"
        bp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
        r2 = check(bp)
        assert not r2["ok"], "틀린 덱이 통과함"
        joined = " ".join(r2["errors"])
        for want in ("겹침", "12px", "테두리에 걸침", "id 중복", "영역 밖 요소 offx"):
            assert want in joined, (want, r2["errors"])
        out = Path(d) / "x.pptx"
        pptx(EXAMPLE, out)
        errs = pptx_readback(out, EXAMPLE)
        assert not errs, errs
    print("selftest ok")


def main(argv):
    if argv[:1] == ["--selftest"]:
        return selftest()
    if len(argv) < 2:
        sys.exit(__doc__)
    cmd, deck_path, rest = argv[0], argv[1], argv[2:]
    out = rest[rest.index("-o") + 1] if "-o" in rest else None
    if cmd in ("export", "png", "pptx") and not out:
        sys.exit(f"{cmd}에는 -o <출력 경로>가 필요합니다.")
    if cmd == "export":
        print(export(deck_path, out))
    elif cmd == "check":
        r = check(deck_path)
        print(json.dumps(r, ensure_ascii=False, indent=2))
        sys.exit(0 if r["ok"] else 1)
    elif cmd == "png":
        for f in png(deck_path, out):
            print(f)
        print(Path(out) / "contact.png")
    elif cmd == "pptx":
        pptx(deck_path, out)
        errs = pptx_readback(out, deck_path)
        if "--preview" in rest:
            errs += preview(out, deck_path)
        print(out)
        if errs:
            print("\n".join(errs))
            sys.exit(1)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
