#!/usr/bin/env python3
"""레퍼런스 매뉴얼 Markdown의 문체·구조 위반을 검사한다.

사용법:
  python3 check_manual_style.py <파일_또는_폴더...>
  python3 check_manual_style.py --selftest
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

INLINE_CODE_RE = re.compile(r"`[^`]*`")
MD_IMAGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
FENCE_RE = re.compile(r"^([ \t]*)(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$")
ORDERED_ITEM_RE = re.compile(r"^([ \t]*)(\d+)\.\s+")
EMOJI_RE = re.compile(
  "["
  "\U0001f300-\U0001f5ff"
  "\U0001f600-\U0001f64f"
  "\U0001f680-\U0001f6ff"
  "\U0001f900-\U0001f9ff"
  "\U0001fa70-\U0001faff"
  "\u2600-\u26ff"
  "\u2700-\u27bf"
  "]+"
)

PROSE_RULES: list[tuple[str, re.Pattern[str], str]] = [
  (
    "imperative-sipsio",
    re.compile(r"(으?십시오|시기\s*바랍니다)"),
    "관공서식 명령형 대신 '~해야 합니다', '~하지 않도록 주의합니다', '~을 참고합니다'를 쓰세요",
  ),
  (
    "reader-subject",
    re.compile(r"(?<!\w)(당신[은는이가의]?|여러분[은는이가의]?|사용자는)(?!\w)"),
    "독자 주어('당신', '여러분', '사용자는')는 생략하세요",
  ),
  (
    "tutorial-tone",
    re.compile(r"(이\s*장을\s*마치면|알아보겠습니다|알아봅니다|살펴보겠습니다|살펴봅니다)"),
    "강의·튜토리얼 투 대신 레퍼런스 매뉴얼의 범위·기능 정의 문장으로 쓰세요",
  ),
  (
    "hype-or-dismissive",
    re.compile(r"(?<!\w)(혁신적인|강력한|놀라운|완벽한|쉽게|간단히|당연히|누구나)(?!\w)"),
    "광고어·독자를 낮추는 표현 대신 구체적인 동작과 조건을 쓰세요",
  ),
  (
    "translationese",
    re.compile(r"(하는\s*것이\s*가능합니다|[이가]\s*이루어집니다)"),
    "번역투 대신 '~할 수 있습니다', '~합니다'로 바로 쓰세요",
  ),
  (
    "redundant-colon-lead",
    re.compile(r"^\s*[^#\-\*>\d].*하려면:\s*$"),
    "제목 아래 '~하려면:' 콜론 줄을 되풀이하지 말고 바로 문장이나 단계를 시작하세요",
  ),
  (
    "exclamation-mark",
    re.compile(r"!"),
    "레퍼런스 매뉴얼 본문에는 느낌표를 쓰지 마세요",
  ),
  (
    "emoji",
    EMOJI_RE,
    "레퍼런스 매뉴얼 본문에는 이모지를 쓰지 마세요",
  ),
]


@dataclass(frozen=True)
class Violation:
  path: str
  line: int
  rule: str
  message: str
  snippet: str


def strip_inline_syntax(line: str) -> str:
  cleaned = MD_IMAGE_RE.sub("", line)
  cleaned = INLINE_CODE_RE.sub("", cleaned)
  return cleaned


def check_text(text: str, path: str = "<input>") -> list[Violation]:
  violations: list[Violation] = []
  lines = text.splitlines()

  in_fence = False
  fence_char = ""
  fence_len = 0

  # 단일 항목 번호 목록 추적 (index.md 목차 파일은 Part에 장이 1개일 수 있어 제외)
  is_index_toc = Path(path).name == "index.md"
  ordered_indent: str | None = None
  ordered_start_line = 0
  ordered_count = 0

  # 파일 전체에서 절(##/###) 첫 문장이 '~때 씁니다'로 반복되는 패턴 추적
  section_waiting_first_line = False
  repeated_openings: list[tuple[int, str]] = []

  def flush_ordered() -> None:
    nonlocal ordered_indent, ordered_start_line, ordered_count
    if not is_index_toc and ordered_indent is not None and ordered_count == 1:
      violations.append(
        Violation(
          path=path,
          line=ordered_start_line,
          rule="single-item-numbered-list",
          message="1단계뿐인 작업에는 번호 목록(1.)을 쓰지 말고 문장이나 코드 블록으로 바로 쓰세요",
          snippet=lines[ordered_start_line - 1].strip(),
        )
      )
    ordered_indent = None
    ordered_start_line = 0
    ordered_count = 0

  for idx, raw_line in enumerate(lines, start=1):
    fence_match = FENCE_RE.match(raw_line)
    if fence_match:
      marker = fence_match.group(2)
      if not in_fence:
        in_fence = True
        fence_char = marker[0]
        fence_len = len(marker)
      elif marker[0] == fence_char and len(marker) >= fence_len and raw_line.strip() == marker:
        in_fence = False
        fence_char = ""
        fence_len = 0
      continue

    if in_fence:
      continue

    stripped = raw_line.strip()

    # 번호 목록 추적 (표준 Markdown의 `1. ...\n1. ...` 자동 번호 목록 허용)
    om = ORDERED_ITEM_RE.match(raw_line)
    if om:
      indent = om.group(1)
      if ordered_indent is None or indent != ordered_indent:
        flush_ordered()
        ordered_indent = indent
        ordered_start_line = idx
        ordered_count = 1
      else:
        ordered_count += 1
    elif stripped and not raw_line.startswith(" ") and not raw_line.startswith("\t"):
      flush_ordered()

    # ## / ### 첫 문장 반복 패턴 추적
    hm = HEADING_RE.match(raw_line)
    if hm:
      level = len(hm.group(1))
      section_waiting_first_line = level in (2, 3)
      # 제목 자체에도 금지 표현 검사는 적용 (중복 콜론 제외)
      clean_heading = strip_inline_syntax(hm.group(2))
      for rule_id, pattern, msg in PROSE_RULES:
        if rule_id == "redundant-colon-lead":
          continue
        if pattern.search(clean_heading):
          violations.append(Violation(path, idx, rule_id, msg, stripped))
      continue

    if not stripped:
      continue

    clean = strip_inline_syntax(raw_line)

    if section_waiting_first_line:
      section_waiting_first_line = False
      first_sentence = re.split(r"\.(?:\s|$)", clean, maxsplit=1)[0].strip()
      if first_sentence.endswith("때 씁니다"):
        repeated_openings.append((idx, stripped))

    for rule_id, pattern, msg in PROSE_RULES:
      if pattern.search(clean):
        violations.append(Violation(path, idx, rule_id, msg, stripped))

  flush_ordered()

  if len(repeated_openings) >= 3:
    for line_no, snippet in repeated_openings:
      violations.append(
        Violation(
          path=path,
          line=line_no,
          rule="repetitive-section-opening",
          message="한 장에서 3개 이상의 절이 '~할 때 씁니다'로 시작합니다. 앞뒤 문맥에 맞춰 조건절을 다양하게 풀어 쓰세요",
          snippet=snippet,
        )
      )

  return violations


def collect_markdown_files(targets: list[str]) -> list[Path]:
  files: list[Path] = []
  for target in targets:
    p = Path(target)
    if p.is_dir():
      files.extend(sorted(p.rglob("*.md")))
    elif p.is_file():
      files.append(p)
    else:
      raise FileNotFoundError(f"경로를 찾을 수 없습니다: {target}")
  return files


def run_selftest() -> int:
  # 1. 나쁜 예시가 모든 규칙에 걸리는지 확인
  bad_sample = """# 1장. 테스트

이 장을 마치면 강력한 기능을 쉽게 쓸 수 있습니다! 🚀
사용자는 설정에서 백업을 활성화하는 것이 가능합니다.

### 방법 A

파일이 있을 때 씁니다.

백업하려면:

1. **설정 > 백업**을 선택합니다.

> **중요:** 저장하기 전에 연결을 끊으십시오.

### 방법 B

jq 1.7.1에서 파이프로 받을 때 씁니다.

### 방법 C

스크립트에서 쓸 때 씁니다.
"""
  found_rules = {v.rule for v in check_text(bad_sample, "<bad>")}
  expected_rules = {
    "imperative-sipsio",
    "reader-subject",
    "tutorial-tone",
    "hype-or-dismissive",
    "translationese",
    "redundant-colon-lead",
    "exclamation-mark",
    "emoji",
    "single-item-numbered-list",
    "repetitive-section-opening",
  }
  missing = expected_rules - found_rules
  if missing:
    print(f"selftest 실패: 감지하지 못한 규칙 {sorted(missing)}", file=sys.stderr)
    return 1

  # 2. 코드 블록, 이미지 문법, 자동 번호 목록(1./1.), index.md 단일 장 Part는 오탐하지 않는지 확인
  safe_sample = """# 1장. 안전 검사

이 API는 JSON 응답을 제공합니다.

![설정 창에서 백업 주기를 선택하는 화면](images/01-01.png)

*설정 창에서 백업 주기를 선택합니다.*

```bash
echo "끊으십시오! 🚀 당신은 강력한"
```

1. **설정 > 백업**을 선택합니다.
1. **저장**을 누릅니다.
"""
  safe_violations = check_text(safe_sample, "<safe>")
  if safe_violations:
    print(f"selftest 실패: 정상 예시에서 오탐 발생: {safe_violations}", file=sys.stderr)
    return 1

  index_sample = """# 도구 매뉴얼

## 목차

### Part 1. 둘러보기

1. [개요](01-overview.md)
"""
  index_violations = check_text(index_sample, "manual/index.md")
  if index_violations:
    print(f"selftest 실패: index.md 목차 오탐 발생: {index_violations}", file=sys.stderr)
    return 1

  # 3. 동봉된 jq 예시 매뉴얼 전체가 0건으로 통과하는지 확인
  jq_manual_dir = Path(__file__).resolve().parents[1] / "examples/jq/manual"
  if jq_manual_dir.is_dir():
    for md in sorted(jq_manual_dir.glob("*.md")):
      vs = check_text(md.read_text(encoding="utf-8"), str(md))
      if vs:
        print(f"selftest 실패: 예시 파일 위반 {vs}", file=sys.stderr)
        return 1

  print("selftest 통과: 10개 규칙 감지, 정상 예시·jq 예시 매뉴얼 오탐 0건")
  return 0


def main(argv: list[str] | None = None) -> int:
  parser = argparse.ArgumentParser(description="레퍼런스 매뉴얼 문체·구조 검사기")
  parser.add_argument("targets", nargs="*", help="검사할 Markdown 파일 또는 폴더")
  parser.add_argument("--selftest", action="store_true", help="내장 자가 검사를 실행합니다")
  args = parser.parse_args(argv)

  if args.selftest:
    return run_selftest()

  if not args.targets:
    parser.error("검사할 파일·폴더를 지정하거나 --selftest를 사용하세요")

  files = collect_markdown_files(args.targets)
  all_violations: list[Violation] = []
  for f in files:
    all_violations.extend(check_text(f.read_text(encoding="utf-8"), str(f)))

  if all_violations:
    for v in all_violations:
      print(f"{v.path}:{v.line}: [{v.rule}] {v.message}\n  > {v.snippet}")
    print(f"\n총 {len(all_violations)}건의 문체·구조 위반이 발견되었습니다.", file=sys.stderr)
    return 1

  print(f"통과: {len(files)}개 파일에서 문체·구조 위반 0건")
  return 0


if __name__ == "__main__":
  raise SystemExit(main())
