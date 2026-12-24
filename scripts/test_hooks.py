# pyright: standard
"""hook 통합 테스트. 세 도구가 hook에 넘기는 입력을 그대로 다시 넣어(기록 재생) 통과·차단을 본다."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HOOKS = ROOT / ".claude/hooks"
PUSH_HOOK = HOOKS / "check-knowledges-before-push.sh"
# 도구별 hook 입력 형식: Claude Code(문자열), Codex(argv 배열), Antigravity(toolCall)
CLAUDE = '{"tool_name":"Bash","tool_input":{"command":%s}}'
CODEX = '{"tool_input":{"command":["bash","-lc",%s]}}'
ANTIGRAVITY = '{"toolCall":{"args":{"CommandLine":%s}}}'


def git(repo: Path, *args: str) -> None:
  subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *args], check=True, capture_output=True)


class PushHookTests(unittest.TestCase):
  def setUp(self) -> None:
    self.temporary = tempfile.TemporaryDirectory()
    self.addCleanup(self.temporary.cleanup)
    self.repo = Path(self.temporary.name)
    git(self.repo, "init", "-q", "-b", "main")
    git(self.repo, "commit", "-q", "--allow-empty", "-m", "base")
    git(self.repo, "tag", "base")

  def commit(self, files: dict[str, str]) -> None:
    for rel, content in files.items():
      path = self.repo / rel
      path.parent.mkdir(parents=True, exist_ok=True)
      path.write_text(content)
      path.chmod(0o755)
    git(self.repo, "add", "-A")
    git(self.repo, "commit", "-q", "-m", "change")

  def run_hook(self, command: str, template: str = CLAUDE, check: str = "0", cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "CLAUDE_PROJECT_DIR": str(self.repo), "KNOW_RANGE": "base...HEAD", "CHECK_BEFORE_PUSH": check}
    arguments = ["bash", str(PUSH_HOOK), *(["--agy"] if template is ANTIGRAVITY else [])]
    payload = json.loads(template % json.dumps(command))
    if cwd:
      payload["cwd"] = str(cwd)
    return subprocess.run(arguments, input=json.dumps(payload), capture_output=True, text=True, env=env)

  def test_missing_log_blocks_every_push_spelling(self) -> None:
    self.commit({"plugins/p/skills/s/SKILL.md": "a"})
    for command in ("git push", "git push -u origin x", "git -C . push", "git -c a=b push", "cd x && git push", "gh pr create --fill", "gh pr new", "gh -R o/r pr create"):
      with self.subTest(command=command):
        result = self.run_hook(command)
        self.assertEqual(result.returncode, 2)
        self.assertIn("knowledges/log.md", result.stderr)
        self.assertIn("  plugins/p", result.stderr)

  def test_other_commands_and_quoted_text_pass(self) -> None:
    self.commit({"plugins/p/skills/s/SKILL.md": "a"})
    for command in ("git status", "git commit -m 'git push'", 'echo "gh pr create"', "git pushx", "legit push"):
      with self.subTest(command=command):
        self.assertEqual(self.run_hook(command).returncode, 0)

  def test_log_needs_a_decision_or_a_stated_reason(self) -> None:
    self.commit({"scripts/x.py": "a", "knowledges/log.md": "* **Updated**: x\n"})
    self.assertIn("결정 없음", self.run_hook("git push").stderr)
    self.commit({"knowledges/log.md": "* **Updated**: x. 결정 없음: <이유>\n"})
    self.assertEqual(self.run_hook("git push").returncode, 2)
    self.commit({"knowledges/log.md": "* **Updated**: x. 결정 없음: 되돌리기 쉬움\n"})
    self.assertEqual(self.run_hook("git push").returncode, 0)

  def test_decision_record_counts_but_index_does_not(self) -> None:
    self.commit({"AGENTS.md": "a", "knowledges/log.md": "x\n", "knowledges/decisions/index.md": "x\n"})
    self.assertEqual(self.run_hook("git push").returncode, 2)
    self.commit({"knowledges/decisions/0099-x.md": "x\n"})
    self.assertEqual(self.run_hook("git push").returncode, 0)

  def test_documents_only_change_passes(self) -> None:
    self.commit({"README.md": "a", "docs/x.md": "a"})
    self.assertEqual(self.run_hook("git push").returncode, 0)

  def test_codex_and_antigravity_inputs(self) -> None:
    self.commit({"plugins/p/skills/s/SKILL.md": "a"})
    self.assertEqual(self.run_hook("git push", CODEX).returncode, 2)
    blocked = self.run_hook("git push", ANTIGRAVITY)
    self.assertEqual((blocked.returncode, json.loads(blocked.stdout)["decision"]), (0, "deny"))
    self.assertEqual(json.loads(self.run_hook("git status", ANTIGRAVITY).stdout), {})

  def test_failing_check_blocks_push_and_missing_uv_does_not(self) -> None:
    for code, expected in ((0, 0), (1, 2), (127, 0)):
      with self.subTest(code=code):
        self.commit({"README.md": f"{code}", "scripts/check.sh": f"#!/bin/bash\necho 검사 출력 {code}\nexit {code}\n", "knowledges/log.md": f"{code} 결정 없음: 시험\n"})
        result = self.run_hook("git push", check="1")
        self.assertEqual(result.returncode, expected)
        self.assertEqual("검사 출력 1" in result.stderr, code == 1)

  def test_check_does_not_run_before_records_are_complete(self) -> None:
    self.commit({"plugins/p/x.md": "a", "scripts/check.sh": "#!/bin/bash\necho 검사 출력\nexit 1\n"})
    result = self.run_hook("git push", check="1")
    self.assertEqual(result.returncode, 2)
    self.assertNotIn("검사 출력", result.stderr)

  def assert_blocked(self, result: subprocess.CompletedProcess[str], template: str, blocked: bool) -> None:
    if template is ANTIGRAVITY:
      self.assertEqual((result.returncode, json.loads(result.stdout).get("decision")), (0, "deny" if blocked else None))
    else:
      self.assertEqual(result.returncode, 2 if blocked else 0, result.stderr)

  def test_checks_the_checkout_the_command_runs_in(self) -> None:
    """CLAUDE_PROJECT_DIR은 늘 원본이다. 검사 결과는 cwd의 checkout을 따라야 한다."""
    worktree = self.repo / "wt"
    git(self.repo, "worktree", "add", "-q", str(worktree), "-b", "wt")
    for original, linked in ((1, 0), (0, 1)):
      for repo, code in ((self.repo, original), (worktree, linked)):
        for rel, content in {"scripts/check.sh": f"#!/bin/bash\nexit {code}\n", "knowledges/log.md": f"{code} 결정 없음: 시험\n"}.items():
          (repo / rel).parent.mkdir(exist_ok=True)
          (repo / rel).write_text(content)
          (repo / rel).chmod(0o755)
        git(repo, "add", "scripts", "knowledges")
        git(repo, "commit", "-q", "-m", "change")
      for template in (CLAUDE, CODEX, ANTIGRAVITY):
        for cwd, code in ((worktree, linked), (worktree / "scripts", linked), (self.repo, original), (None, original)):
          with self.subTest(original=original, template=template, cwd=cwd):
            self.assert_blocked(self.run_hook("git push", template, "1", cwd), template, code == 1)

  def test_other_repository_or_missing_cwd_falls_back_to_the_project(self) -> None:
    self.commit({"plugins/p/x.md": "a"})
    with tempfile.TemporaryDirectory() as other:
      self.assertEqual(self.run_hook("git push", cwd=Path(other)).returncode, 2)
      git(Path(other), "init", "-q")
      self.assertEqual(self.run_hook("git push", cwd=Path(other)).returncode, 2)
    self.assertEqual(self.run_hook("git push", cwd=self.repo / "gone").returncode, 2)


class CommitHookTests(unittest.TestCase):
  def test_single_source_hook_selftest(self) -> None:
    result = subprocess.run(["bash", str(HOOKS / "check-single-source-before-commit.sh"), "--selftest"], capture_output=True, text=True)
    self.assertEqual(result.returncode, 0, result.stdout)
    self.assertNotIn("FAIL", result.stdout)


if __name__ == "__main__":
  unittest.main()
