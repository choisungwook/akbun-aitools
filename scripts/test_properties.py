# pyright: standard
"""속성 기반 테스트와 차등 테스트. 예시 몇 개가 아니라 생성한 입력 전체에서 성질이 성립하는지 본다."""

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

from hypothesis import given, settings
from hypothesis import strategies as st

from check_pr_body import body_errors, risk_tier, unquote_git_path
from repo_model import HIGH_RISK, MEDIUM_RISK, RiskTier, SemVer, frontmatter
from validate_plugins import bump_errors, plugins_in_paths

# 같은 커밋이면 같은 입력을 만들어 실패를 다시 만들 수 있게 한다. 뮤테이션 테스트는 예시 수를 줄여 돈다.
settings.register_profile("repeatable", derandomize=True, deadline=None)
settings.register_profile("mutation", derandomize=True, deadline=None, max_examples=25)
settings.load_profile(os.environ.get("HYPOTHESIS_PROFILE", "repeatable"))

ROOT = Path(__file__).resolve().parents[1]
LEARNING = ROOT / "plugins/akbun-learning/skills"

numbers = st.integers(min_value=0, max_value=10**6)
versions = st.builds(SemVer, numbers, numbers, numbers)
paths = st.one_of(
  st.text(min_size=1, max_size=30).filter(lambda text: "\n" not in text),
  st.builds(lambda prefix, rest: prefix + rest, st.sampled_from(HIGH_RISK + MEDIUM_RISK + ("docs/", "imgs/")), st.text(alphabet="abc/._-", max_size=12)),
)


def git_quote(path: str) -> str:
  """core.quotepath가 켜진 git이 경로를 내는 방식: 비ASCII 바이트는 8진수, 전체를 따옴표로 감싼다."""
  body = "".join(chr(byte) if 0x20 <= byte < 0x7F and chr(byte) not in '"\\' else f"\\{byte:03o}" for byte in path.encode())
  return f'"{body}"'


def load(path: Path) -> ModuleType:
  spec = importlib.util.spec_from_file_location(path.parent.parent.name.replace("-", "_"), path)
  assert spec is not None and spec.loader is not None
  module = importlib.util.module_from_spec(spec)
  spec.loader.exec_module(module)
  return module


class SemVerProperties(unittest.TestCase):
  @given(versions)
  def test_text_round_trip(self, version: SemVer) -> None:
    self.assertEqual(SemVer.parse(str(version)), version)

  @given(st.text(max_size=20))
  def test_parse_accepts_only_three_numbers(self, text: str) -> None:
    parsed = SemVer.parse(text)
    if parsed is not None:
      self.assertEqual(len(text.split(".")), 3)
      self.assertTrue(all(part.isdigit() for part in text.split(".")))

  @given(versions)
  def test_every_bump_is_a_distinct_later_version(self, version: SemVer) -> None:
    bumps = version.bumps()
    self.assertEqual(len(bumps), 3)
    self.assertTrue(all(bump > version for bump in bumps))

  @given(versions, versions)
  def test_bump_check_accepts_exactly_the_bumps(self, base: SemVer, head: SemVer) -> None:
    accepted = bump_errors({"p"}, {"p": str(base)}, {"p": str(head)}) == []
    self.assertEqual(accepted, head in base.bumps())


class RiskTierProperties(unittest.TestCase):
  @given(st.lists(paths, max_size=8), st.lists(paths, max_size=8))
  def test_more_paths_never_lower_the_tier(self, first: list[str], second: list[str]) -> None:
    self.assertGreaterEqual(RiskTier.of_paths(first + second).rank, RiskTier.of_paths(first).rank)
    self.assertEqual(RiskTier.of_paths(first + second), RiskTier.of_paths(second + first))

  @given(st.lists(paths, min_size=1, max_size=8))
  def test_reasons_are_the_paths_of_that_tier(self, files: list[str]) -> None:
    tier, reasons = risk_tier(files)
    self.assertEqual(tier is RiskTier.LOW, reasons == [])
    self.assertTrue(all(RiskTier.of_path(path) is tier for path in reasons))

  @given(st.text(alphabet=st.characters(blacklist_categories=("Cs", "Cc")), min_size=1, max_size=20))
  def test_git_quoted_path_reads_back(self, path: str) -> None:
    self.assertEqual(unquote_git_path(git_quote(path)), path)

  @given(st.lists(paths, max_size=8))
  def test_changed_plugins_are_plugin_directories(self, files: list[str]) -> None:
    for name in plugins_in_paths(files):
      self.assertTrue(any(path.startswith(f"plugins/{name}/") for path in files))


class NeverCrashes(unittest.TestCase):
  """검사 스크립트는 어떤 글이 와도 예외 대신 오류 목록으로 답한다."""

  @given(st.text(max_size=300))
  def test_frontmatter(self, content: str) -> None:
    self.assertIsInstance(frontmatter("---\n" + content + "\n---\n"), (dict, str))

  @given(st.text(max_size=400), st.sampled_from(list(RiskTier)))
  def test_pr_body(self, body: str, tier: RiskTier) -> None:
    self.assertIsInstance(body_errors(body, tier), list)

  @given(st.lists(st.sampled_from(["# 구현", "# 검증", "# 리스크", "등급: 높음", "등급: 낮음", "| a | b | c |", "|---|---|---|", "- 줄", "```", ""]), max_size=30), st.sampled_from(list(RiskTier)))
  def test_low_tier_body_never_needs_a_risk_section(self, lines: list[str], tier: RiskTier) -> None:
    errors = body_errors("\n".join(lines), tier)
    if tier is RiskTier.LOW:
      self.assertFalse(any("필요" in error and "리스크" in error for error in errors))


cue_text = st.text(alphabet="abcde 가나다", min_size=1, max_size=12).filter(lambda text: text.strip() != "")
cues = st.lists(st.tuples(st.integers(0, 3599), cue_text), max_size=12)


def vtt(items: list[tuple[int, str]]) -> str:
  lines = ["WEBVTT", ""]
  for seconds, text in items:
    stamp = f"00:{seconds // 60:02d}:{seconds % 60:02d}"
    lines += [f"{stamp}.000 --> {stamp}.900", f"<c>{text}</c>", ""]
  return "\n".join(lines)


class CleanVttDifferential(unittest.TestCase):
  """clean_vtt.py는 YouTube용과 X용 2개다. 인라인 태그가 <c>뿐인 입력에서는 두 구현의 출력이 같아야 한다."""

  youtube = load(LEARNING / "akbun-describe-youtube-transcript/scripts/clean_vtt.py")
  twitter = load(LEARNING / "akbun-describe-twitter-transcript/scripts/clean_vtt.py")

  @given(cues)
  def test_both_implementations_agree(self, items: list[tuple[int, str]]) -> None:
    with tempfile.TemporaryDirectory() as temporary:
      source = Path(temporary) / "in.vtt"
      source.write_text(vtt(items), encoding="utf-8")
      outputs: list[str] = []
      for module in (self.youtube, self.twitter):
        target = Path(temporary) / f"{module.__name__}.txt"
        count = module.clean_vtt(source, target)
        text = target.read_text(encoding="utf-8")
        self.assertLessEqual(count, len(items))
        self.assertEqual(count, len([line for line in text.splitlines() if line]))
        outputs.append(text)
      self.assertEqual(outputs[0], outputs[1])


if __name__ == "__main__":
  unittest.main()
