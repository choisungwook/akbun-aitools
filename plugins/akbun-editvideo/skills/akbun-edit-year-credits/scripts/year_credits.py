#!/usr/bin/env python3
"""한 해 recap 엔딩 크레딧 타임라인을 DaVinci Resolve에 만든다.

  check  spec.json [--fps 30]  컷 길이·줄 폭·스크롤 속도를 style.json 기준으로 검사하고 계획을 출력한다(Resolve 불필요)
  build  spec.json             새 타임라인: V1 CREDITS에 Text+ 크레딧·머리말 한 클립, V2 ASSETS에 사진·영상 컷
  selftest

좌표는 1920x1080 픽셀(왼쪽 위 원점), 시간은 타임라인 시작 기준 초다. Fusion 좌표(정규화, 아래 원점) 변환은 이 스크립트가 한다.
build는 외부 스크립팅으로 Resolve에 붙는다(Studio, Preferences > General > External scripting = Local).
Resolve MCP의 run_script_unsafe에서는 runpy.run_path(이 파일)["build"](resolve, "<spec.json>")로 부른다.

 uv run --no-project --python 3.12 scripts/year_credits.py check <작업 폴더>/spec.json
 uv run --no-project --python 3.12 scripts/year_credits.py build <작업 폴더>/spec.json
"""
import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = json.load(open(os.path.join(HERE, "..", "references", "style.json"), encoding="utf-8"))
W, H = STYLE["canvas"]["width"], STYLE["canvas"]["height"]
PHOTO = (".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff", ".webp")
VIDEO = (".mp4", ".mov", ".m4v", ".mkv", ".mxf")
BIN = "YEAR_CREDITS"


def wide(ch):
  """한글 자모·음절, 한자, CJK 문장부호."""
  o = ord(ch)
  return 0x1100 <= o <= 0x11FF or 0x3000 <= o <= 0x9FFF or 0xAC00 <= o <= 0xD7A3


def line_em(line):
  """줄 폭을 em 단위로 어림한다. wide 글자 1, 공백 0.5, 그 밖의 글자 0.6(나눔명조 실측)."""
  return sum(0.5 if c == " " else 1.0 if wide(c) else 0.6 for c in line)


def credit_lines(stanzas):
  """문단 사이에 빈 줄 하나를 넣은 줄 목록."""
  out = []
  for i, s in enumerate(stanzas):
    out += ([""] if i else []) + list(s)
  return out


def asset_of(a):
  return {"path": a, "in": 0.0} if isinstance(a, str) else {"path": a["path"], "in": float(a.get("in", 0.0))}


def plan(spec, fps):
  """spec -> 프레임 단위 계획. 컷은 전체 길이를 자산 수로 나누고 나머지 프레임은 앞 컷부터 1프레임씩 준다."""
  m, c = STYLE["motion"], STYLE["credits"]
  assets = [asset_of(a) for a in spec["assets"]]
  total = round(float(spec.get("seconds", len(assets) * m["cut_seconds"])) * fps)
  base, extra = divmod(total, len(assets)) if assets else (0, 0)
  cuts, at = [], 0
  for i, a in enumerate(assets):
    n = base + (1 if i < extra else 0)
    cuts.append({**a, "at": at, "frames": n})
    at += n
  lines = credit_lines(spec["credits"])
  em, pitch = c["em_px_per_size"] * c["size"], c["pitch_px_per_size"] * c["size"] * c["line_spacing"]
  start_top = STYLE["box"]["credits_column"][1] + STYLE["box"]["credits_column"][3]  # 첫 줄 윗선이 글 영역 아래 끝
  end_top = H / 2 - (len(lines) - 1) * pitch - em / 2  # 마지막 줄 가운데가 화면 가운데
  scroll = total - round(m["hold_seconds"] * fps)
  return {"fps": fps, "total": total, "cuts": cuts, "lines": lines, "em": em, "pitch": pitch,
          "start_top": start_top, "end_top": end_top, "scroll": scroll,
          "speed": (start_top - end_top) / (scroll / fps) if scroll > 0 else math.inf}


def check(spec, fps, base_dir="."):
  """[(항목, 통과 여부, 값)]. 하나라도 False면 build하지 않는다."""
  p, m, c = plan(spec, fps), STYLE["motion"], STYLE["credits"]
  col_w = STYLE["box"]["credits_column"][2]
  cut_s = [x["frames"] / fps for x in p["cuts"]]
  paths = [os.path.join(base_dir, x["path"]) for x in p["cuts"]]
  wide = [ln for ln in p["lines"] if line_em(ln) * p["em"] > col_w]
  shaped = isinstance(spec["credits"], list) and all(isinstance(s, list) and all(isinstance(ln, str) for ln in s) for s in spec["credits"])
  sizes = [len(s) for s in spec["credits"]]
  header = spec.get("header", "")
  r = [
    ("자산 2개 이상", len(p["cuts"]) >= 2, len(p["cuts"])),
    ("자산 파일이 있고 사진·영상 확장자", all(os.path.isfile(q) and q.lower().endswith(PHOTO + VIDEO) for q in paths),
     [q for q in paths if not (os.path.isfile(q) and q.lower().endswith(PHOTO + VIDEO))] or "모두"),
    ("컷 길이 %.1f~%.1f초" % tuple(m["cut_range"]), bool(cut_s) and m["cut_range"][0] <= min(cut_s) and max(cut_s) <= m["cut_range"][1],
     "%.2f~%.2f초" % (min(cut_s), max(cut_s)) if cut_s else "-"),
    ("credits는 문단(줄 문자열 목록)의 목록", shaped, "-"),
    ("문단 %d~%d줄, %d문단 이하" % (*c["stanza_lines"], c["max_stanzas"]),
     bool(sizes) and all(c["stanza_lines"][0] <= n <= c["stanza_lines"][1] for n in sizes) and len(sizes) <= c["max_stanzas"], sizes),
    ("줄 폭 %dpx 이하" % col_w, not wide, wide or "모두"),
    ("빈 줄은 문단 사이만", all(ln.strip() for s in spec["credits"] for ln in s), "-"),
    ("스크롤 %dpx/s 이하" % m["max_scroll_px_per_s"], p["speed"] <= m["max_scroll_px_per_s"], "%.1fpx/s" % p["speed"]),
    ("머리말 1줄 %d자 이하" % STYLE["header"]["max_chars"], "\n" not in header and len(header) <= STYLE["header"]["max_chars"], len(header)),
  ]
  return r, p


def report(rows, p):
  ok = sum(1 for _, good, _ in rows if good)
  print("| 검사 | 결과 | 값 |\n|---|---|---|")
  for name, good, val in rows:
    print("| %s | %s | %s |" % (name, "통과" if good else "실패", val))
  print("\n점수 %d/%d (%.0f%%). 길이 %d프레임(%.2f초), 컷 %d개, 크레딧 %d줄, 스크롤 %.1fpx/s, 마지막 %.1f초 멈춤" % (
    ok, len(rows), 100 * ok / len(rows), p["total"], p["total"] / p["fps"], len(p["cuts"]), len(p["lines"]), p["speed"],
    (p["total"] - p["scroll"]) / p["fps"]))
  return ok == len(rows)


def header_font(text):
  h = STYLE["header"]
  # 라틴 굵은 글꼴은 ASCII만 있다(→ 같은 기호는 빈 상자로 그려짐, 실측). 그 밖의 글자가 하나라도 있으면 한글 글꼴
  return h["latin"] if all(" " <= ch <= "~" for ch in text) else h["korean"]


def fusion_y(top_px):
  return 1 - top_px / H


def build(resolve, spec_path):
  """spec대로 새 타임라인을 만든다. 같은 이름 타임라인이 있으면 아무것도 바꾸지 않고 멈춘다."""
  spec = json.load(open(spec_path, encoding="utf-8"))
  base_dir = os.path.dirname(os.path.abspath(spec_path))
  project = resolve.GetProjectManager().GetCurrentProject()
  fps = float(project.GetSetting("timelineFrameRate"))
  rows, p = check(spec, fps, base_dir)
  if not report(rows, p):
    raise SystemExit("검사 실패: spec을 고친 뒤 다시 build한다")
  name = spec["timeline"]
  if any(project.GetTimelineByIndex(i).GetName() == name for i in range(1, project.GetTimelineCount() + 1)):
    raise SystemExit("같은 이름 타임라인이 있음: %s. 새 이름을 spec timeline에 쓴다" % name)
  missing_font = subtitle_scripts().missing_font
  hf, c = header_font(spec.get("header", "")), STYLE["credits"]
  for f in ([hf] if spec.get("header") else []) + [c]:
    missing = missing_font(resolve, f["font"], f["style"])
    if missing:
      raise SystemExit("%s. %s" % (missing, STYLE["fonts_license"]))

  mp = project.GetMediaPool()
  root = mp.GetRootFolder()
  folder = next((f for f in root.GetSubFolderList() if f.GetName() == BIN), None) or mp.AddSubFolder(root, BIN)
  mp.SetCurrentFolder(folder)
  have = {it.GetClipProperty("File Path"): it for it in folder.GetClipList() or []}
  items = []
  for x in p["cuts"]:
    path = os.path.abspath(os.path.join(base_dir, x["path"]))
    if path not in have:
      got = mp.ImportMedia([path]) or []
      if not got:
        raise SystemExit("가져오기 실패: " + path)
      have[path] = got[0]
    item = have[path]
    # AppendToTimeline의 startFrame·endFrame은 원본 클립 fps의 프레임이다. 사진은 FPS·Frames가 없거나 1이라 길이 검사를 건너뛴다
    src_fps = float(item.GetClipProperty("FPS") or 0) or fps
    first, count = round(x["in"] * src_fps), round(x["frames"] / fps * src_fps)
    frames = int(item.GetClipProperty("Frames") or 0)
    if path.lower().endswith(VIDEO) and first + count > frames:
      raise SystemExit("영상이 짧음: %s는 %d프레임인데 in %.2f초부터 %.2f초가 필요하다. in을 앞당기거나 다른 자산을 쓴다" % (x["path"], frames, x["in"], x["frames"] / fps))
    items.append((item, first, count))

  tl = mp.CreateEmptyTimeline(name)
  project.SetCurrentTimeline(tl)
  resolve.OpenPage("edit")
  tl.SetSetting("useCustomSettings", "1")
  tl.SetSetting("timelineInputResMismatchBehavior", "scaleToFit")
  start = tl.GetStartFrame()
  tl.SetCurrentTimecode(tl.GetStartTimecode())
  title = tl.InsertFusionTitleIntoTimeline("Text+")
  if not title or not title.SetEnd(start + p["total"]):
    raise SystemExit("Text+ 넣기 실패. 화면이 잠겼거나 대화상자가 떠 있으면 닫고 다시 실행한다")
  title.SetName("크레딧")
  tl.SetTrackName("video", 1, "CREDITS")
  build_comp(title.GetFusionCompByIndex(1), spec, p, hf)

  tl.AddTrack("video")
  tl.SetTrackName("video", 2, "ASSETS")
  bx, by, bw, bh = STYLE["box"]["asset"]
  zoom = bw / W
  for x, (item, first, count) in zip(p["cuts"], items):
    got = mp.AppendToTimeline([{"mediaPoolItem": item, "trackIndex": 2, "recordFrame": start + x["at"],
                                "startFrame": first, "endFrame": first + count, "mediaType": 1}])
    clip = got[0] if got and got[0] else None
    if not clip:
      raise SystemExit("자산 놓기 실패: %s" % x["path"])
    # 사진은 넘긴 길이를 무시하고 기본 길이로 들어오므로 끝을 다시 맞춘다
    if clip.GetDuration() != x["frames"]:
      clip.SetEnd(start + x["at"] + x["frames"])
    for k, v in (("ZoomX", zoom), ("ZoomY", zoom), ("Pan", bx + bw / 2 - W / 2), ("Tilt", H / 2 - (by + bh / 2))):
      clip.SetProperty(k, v)
  placed = [(it.GetStart() - start, it.GetDuration()) for it in tl.GetItemListInTrack("video", 2) if it.GetType() != "transition"]
  want = [(x["at"], x["frames"]) for x in p["cuts"]]
  print("타임라인 %s: %d프레임 @%gfps, 컷 %s" % (name, p["total"], fps, "계획과 같음" if placed == want else "확인 필요 %s" % placed))
  return {"timeline": name, "placed": placed == want, "frames": p["total"]}


def build_comp(comp, spec, p, hf):
  """Template(Text+)을 크레딧으로 쓰고 머리말 Text+와 위아래가 흐려지는 사각 마스크를 더한다."""
  c, col, m = STYLE["credits"], STYLE["box"]["credits_column"], STYLE["motion"]
  credits = comp.FindTool("Template")
  out = comp.FindTool("MediaOut1")
  cx = (col[0] + col[2] / 2) / W
  r, g, b = (int(STYLE["colors"]["credits"][i:i + 2], 16) / 255 for i in (1, 3, 5))
  for k, v in (("StyledText", "\n".join(p["lines"])), ("Font", c["font"]), ("Style", c["style"]), ("Size", c["size"]),
               ("LineSpacing", c["line_spacing"]), ("VerticalTopCenterBottom", -1), ("HorizontalLeftCenterRight", 0),
               ("Red1", r), ("Green1", g), ("Blue1", b)):
    credits.SetInput(k, v)
  y0, y1 = fusion_y(p["start_top"]), fusion_y(p["end_top"])
  # 키프레임 대신 클립 시작 기준 표현식: Edit에서 앞을 잘라도 처음부터 다시 올라간다
  credits.Center.SetExpression("Point(%.5f, %.5f + %.5f * min(1, max(0, (time - comp.RenderStart) / %d)))" % (cx, y0, y1 - y0, p["scroll"]))
  mask = comp.AddTool("RectangleMask")
  mask.SetAttrs({"TOOLS_Name": "마스크_크레딧"})
  for k, v in (("Center", {1: cx, 2: 1 - (col[1] + col[3] / 2) / H}), ("Width", (col[2] + 200) / W),
               ("Height", (col[3] - c["fade_px"]) / H), ("SoftEdge", c["fade_px"] / W)):
    mask.SetInput(k, v)
  credits.ConnectInput("EffectMask", mask)

  header = comp.AddTool("TextPlus")
  header.SetAttrs({"TOOLS_Name": "글자_머리말"})
  hx, hy = STYLE["box"]["header_top_left"]
  for k, v in (("StyledText", spec.get("header", "")), ("Font", hf["font"]), ("Style", hf["style"]),
               ("Size", STYLE["header"]["size"]), ("VerticalTopCenterBottom", -1), ("HorizontalLeftCenterRight", -1),
               ("Center", {1: hx / W, 2: fusion_y(hy)})):
    header.SetInput(k, v)
  merge = comp.AddTool("Merge")
  merge.SetAttrs({"TOOLS_Name": "합치기"})
  merge.ConnectInput("Background", credits)
  merge.ConnectInput("Foreground", header)
  merge.Blend.SetExpression("min(1, (time - comp.RenderStart) / %d)" % max(1, round(m["header_fade_seconds"] * p["fps"])))
  out.ConnectInput("Input", merge)


def subtitle_scripts():
  """Resolve 연결·글꼴 확인의 원천인 make-subtitle의 textplus 모듈."""
  sys.path.insert(0, os.path.join(HERE, "..", "..", "akbun-davinciresolve-make-subtitle", "scripts"))
  import textplus
  return textplus


def connect():
  return subtitle_scripts().connect()[0]


def selftest():
  spec = {"assets": ["a.jpg"] * 4, "seconds": 6, "credits": [["첫 줄", "둘째 줄"], ["셋째", "넷째", "다섯째"]], "header": "2026"}
  p = plan(spec, 30)
  assert p["total"] == 180 and [x["frames"] for x in p["cuts"]] == [45] * 4 and p["cuts"][3]["at"] == 135
  p = plan({**spec, "seconds": 6.1}, 30)
  assert [x["frames"] for x in p["cuts"]] == [46, 46, 46, 45] and sum(x["frames"] for x in p["cuts"]) == p["total"] == 183
  assert credit_lines(spec["credits"]) == ["첫 줄", "둘째 줄", "", "셋째", "넷째", "다섯째"]
  assert abs(line_em("가 a") - 2.1) < 1e-9
  q = plan(spec, 30)
  last_center = q["end_top"] + (len(q["lines"]) - 1) * q["pitch"] + q["em"] / 2
  assert abs(last_center - H / 2) < 1e-9 and q["scroll"] == 120
  rows = dict((k, v) for k, v, _ in check(spec, 30)[0])
  assert rows["컷 길이 0.8~4.0초"] and not rows["자산 파일이 있고 사진·영상 확장자"]
  bad = dict((k, v) for k, v, _ in check({**spec, "credits": [["가" * 20, "나"]], "header": "가" * 17}, 30)[0])
  assert not bad["줄 폭 624px 이하"] and not bad["머리말 1줄 16자 이하"]
  fast = check({**spec, "credits": [["가", "나", "다", "라"]] * 12, "seconds": 4}, 30)[1]
  assert fast["speed"] > STYLE["motion"]["max_scroll_px_per_s"]
  flat = dict((k, v) for k, v, _ in check({**spec, "credits": ["첫 줄", "둘째 줄"]}, 30)[0])
  assert not flat["credits는 문단(줄 문자열 목록)의 목록"]
  assert plan(spec, 29.97)["total"] == 180
  assert header_font("2026 - 2027")["font"] == "Oswald" and header_font("A → B")["font"] == "Pretendard" and header_font("올해")["font"] == "Pretendard"
  ex = os.path.join(HERE, "..", "references", "example", "spec.json")
  assert all(good for _, good, _ in check(json.load(open(ex, encoding="utf-8")), 30, os.path.dirname(ex))[0]), "예시 spec이 검사를 통과하지 않음"
  print("selftest ok")


def main():
  ap = argparse.ArgumentParser()
  sub = ap.add_subparsers(dest="cmd", required=True)
  k = sub.add_parser("check")
  k.add_argument("spec")
  k.add_argument("--fps", type=float, default=30)
  b = sub.add_parser("build")
  b.add_argument("spec")
  sub.add_parser("selftest")
  a = ap.parse_args()
  if a.cmd == "selftest":
    return selftest()
  if a.cmd == "check":
    spec = json.load(open(a.spec, encoding="utf-8"))
    rows, p = check(spec, a.fps, os.path.dirname(os.path.abspath(a.spec)))
    sys.exit(0 if report(rows, p) else 1)
  build(connect(), a.spec)


if __name__ == "__main__":
  main()
