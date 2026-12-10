# pyright: standard
import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from check_pr_body import body_errors, main, risk_tier, summary, unquote_git_path
from repo_model import RiskTier

LOW, MEDIUM, HIGH = RiskTier.LOW, RiskTier.MEDIUM, RiskTier.HIGH


BODY = """<!-- 안내 -->
# 구현

skill 설명 한 줄 수정
- SKILL.md 설명 줄 교체

# 검증

| 대상 | 방법 | 결과 |
|---|---|---|
| plugin 정합성 | validate_plugins.py | 오류 0건 |

# 리스크

등급: 중간
- 설명 문장의 뜻이 바뀌었는지는 사람이 읽어야 함
"""


class TierTests(unittest.TestCase):
  def test_change_sets_tier(self):
    self.assertEqual(risk_tier(["README.md", "imgs/a.png"])[0], "낮음")
    self.assertEqual(risk_tier(["README.md", "plugins/akbun-draw/skills/x/SKILL.md"])[0], "중간")
    self.assertEqual(risk_tier(["plugins/akbun-draw/skills/x/SKILL.md", ".github/workflows/a.yml"])[0], "높음")
    for path in ("AGENTS.md", "CLAUDE.md", "scripts/check_pr_body.py", ".claude/settings.json", ".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
      with self.subTest(path=path):
        self.assertEqual(risk_tier([path])[0], "높음")

  def test_git_quoted_non_ascii_path(self):
    # git diff --name-only가 core.quotepath 기본값으로 낸 scripts/검사.py, plugins/한글.md
    self.assertEqual(risk_tier(['"scripts/\\352\\262\\200\\354\\202\\254.py"'])[0], "높음")
    self.assertEqual(risk_tier(['"plugins/\\355\\225\\234\\352\\270\\200.md"'])[0], "중간")


class PathTests(unittest.TestCase):
  def test_only_fully_quoted_paths_are_unquoted(self):
    for path in ('"', "a", '"a', 'a"', "", "docs/a b.md"):
      with self.subTest(path=path):
        self.assertEqual(unquote_git_path(path), path)
    self.assertEqual(unquote_git_path('""'), "")
    self.assertEqual(unquote_git_path('"a b"'), "a b")

  def test_summary_lists_at_most_ten_reasons(self):
    report = summary(HIGH, [f"scripts/{i}.py" for i in range(12)])
    self.assertEqual(report.splitlines()[0], "리스크 등급: 높음")
    self.assertEqual(len(report.splitlines()), 11)
    self.assertIn("scripts/9.py", report)
    self.assertNotIn("scripts/10.py", report)


class CommandTests(unittest.TestCase):
  def run_main(self, files: str, body: str) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as temporary:
      listing = Path(temporary) / "changed.txt"
      listing.write_text(files)
      body_file = Path(temporary) / "body.md"
      body_file.write_text(body)
      step_summary = Path(temporary) / "summary.md"
      output = io.StringIO()
      with (
        mock.patch("sys.argv", ["check_pr_body.py", "--files", str(listing), "--body-file", str(body_file)]),
        mock.patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": str(step_summary)}),
        contextlib.redirect_stdout(output),
      ):
        code = main()
      self.assertTrue(step_summary.read_text().startswith("리스크 등급: "))
      return code, output.getvalue()

  def test_exit_code_and_report(self):
    code, output = self.run_main("plugins/a/skills/s/SKILL.md\n\n", BODY)
    self.assertEqual((code, output), (0, "리스크 등급: 중간\n- plugins/a/skills/s/SKILL.md\n"))
    code, output = self.run_main("scripts/x.py\n", BODY)
    self.assertEqual(code, 1)
    self.assertIn("선언 중간, 계산 높음", output)


class BodyTests(unittest.TestCase):
  def test_complete_body_passes(self):
    self.assertEqual(body_errors(BODY, MEDIUM), [])

  def test_low_tier_may_omit_risk(self):
    body = BODY.replace("# 리스크\n\n등급: 중간\n- 설명 문장의 뜻이 바뀌었는지는 사람이 읽어야 함\n", "")
    self.assertEqual(body_errors(body, LOW), [])
    self.assertTrue(body_errors(body, MEDIUM))

  def test_no_structure_section_is_needed(self):
    self.assertNotIn("# 구조", BODY)
    for tier in (MEDIUM, HIGH):
      with self.subTest(tier=tier):
        self.assertEqual(body_errors(BODY.replace("등급: 중간", f"등급: {tier}"), tier), [])

  def test_code_block_lines_do_not_count_toward_limit(self):
    block = "```text\n" + "".join(f"n{i} --> n{i + 1}\n" for i in range(40)) + "```\n"
    self.assertEqual(body_errors(BODY + block, MEDIUM), [])
    self.assertTrue(body_errors(BODY + block.replace("```", "~~~"), MEDIUM))

  def test_limit_is_forty_lines_inclusive(self):
    used = len([line for line in BODY.splitlines() if line.strip() and not line.startswith("<!--")])
    at_limit = BODY + "\n".join(f"- 줄 {i}" for i in range(40 - used))
    self.assertEqual(body_errors(at_limit, MEDIUM), [])
    self.assertTrue(any("41줄" in error for error in body_errors(at_limit + "\n- 한 줄 더", MEDIUM)))

  def test_unknown_declared_tier_is_rejected(self):
    self.assertTrue(any("선언 최고" in error for error in body_errors(BODY.replace("등급: 중간", "등급: 최고"), MEDIUM)))

  def test_declared_tier_must_match_changed_paths(self):
    self.assertTrue(body_errors(BODY, HIGH))
    self.assertTrue(body_errors(BODY.replace("등급: 중간", "등급: 낮음"), MEDIUM))

  def test_missing_sections_are_rejected(self):
    cases = {
      "구현": BODY.replace("skill 설명 한 줄 수정\n- SKILL.md 설명 줄 교체\n", ""),
      "검증": BODY.replace("| plugin 정합성 | validate_plugins.py | 오류 0건 |\n", ""),
      "형식": BODY.replace("| plugin 정합성 | validate_plugins.py | 오류 0건 |", "- validate_plugins.py → 오류 0건"),
      "칸 부족": BODY.replace("| plugin 정합성 | validate_plugins.py | 오류 0건 |", "| plugin 정합성 | 오류 0건 |"),
      "못 보는 것": BODY.replace("- 설명 문장의 뜻이 바뀌었는지는 사람이 읽어야 함\n", ""),
    }
    for name, body in cases.items():
      with self.subTest(name=name):
        self.assertTrue(body_errors(body, MEDIUM))

  def test_comments_do_not_count_as_content(self):
    body = BODY.replace("| plugin 정합성 | validate_plugins.py | 오류 0건 |", "<!-- | 대상 | 방법 | 결과 | -->")
    self.assertTrue(body_errors(body, MEDIUM))

  def test_long_body_is_rejected(self):
    body = BODY + "\n".join(f"- 줄 {i}" for i in range(40))
    self.assertTrue(any("40줄" in error for error in body_errors(body, MEDIUM)))


if __name__ == "__main__":
  unittest.main()
