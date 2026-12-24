"""저장소 검사를 한 명령으로 돌린다. 로컬·Claude 클라우드 세션·CI가 같은 명령을 쓴다.

  scripts/check.sh            빠른 검사(수 초~수십 초): push 전에 돌린다
  scripts/check.sh --full     느린 검사까지: 뮤테이션 테스트, 느린 selftest, mod 테스트
  scripts/check.sh --only lint,tests
  scripts/check.sh --strict   도구가 없어 건너뛴 단계를 실패로 센다(CI)

빠른 단계는 네트워크를 쓰지 않고, 저장소 안(.venv, .cache/, 도구 캐시)과 임시 폴더에만 쓴다. 그래서 샌드박스 안에서도 돈다.
단계마다 결과 한 줄을 내고 .cache/check/last.jsonl에 명령·시간·종료 코드를 남긴다.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

ROOT = Path(__file__).resolve().parents[1]
BIN = Path(sys.executable).parent
PYTHON = sys.executable
TRACE = ROOT / ".cache/check/last.jsonl"
# --full에서만 도는 selftest. 빠른 검사는 네트워크와 홈 디렉터리 없이 돌아야 하므로 아래는 뺀다.
FULL_ONLY_SELFTESTS = {
  # 60초 넘게 걸린다
  "plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer/scripts/scene.py",
  # Chrome을 띄운다(홈 디렉터리에 프로필을 쓴다)
  "plugins/akbun-presentation/skills/akbun-presentation/scripts/deck.py",
  # 처음 실행할 때 글꼴을 내려받아 ~/.cache에 둔다
  "plugins/akbun-editvideo/skills/akbun-edit-collage/scripts/hanji.py",
  "plugins/akbun-editvideo/skills/akbun-edit-collage/scripts/collage.py",
  "plugins/akbun-editvideo/skills/akbun-edit-docflip/scripts/docflip.py",
  "plugins/akbun-editvideo/skills/akbun-edit-newsprint/scripts/newsprint.py",
}
Status = Literal["ok", "FAIL", "SKIP"]


@dataclass(frozen=True)
class Outcome:
  status: Status
  detail: str = ""


@dataclass(frozen=True)
class Stage:
  name: str
  what: str
  run: Callable[[], Outcome]
  full_only: bool = False


def tool(name: str) -> str:
  return str(BIN / name)


def command(*args: str) -> Callable[[], Outcome]:
  def run() -> Outcome:
    return execute(args)

  return run


def execute(args: Sequence[str], cwd: Path = ROOT) -> Outcome:
  result = subprocess.run(list(args), cwd=cwd, capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
  return Outcome("ok" if result.returncode == 0 else "FAIL", (result.stdout + result.stderr).strip())


def tracked(*patterns: str) -> list[str]:
  return subprocess.run(["git", "-c", "core.quotePath=false", "ls-files", "--", *patterns], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()


def shell_scripts() -> Outcome:
  # zsh 스크립트는 shellcheck가 읽지 못한다
  files = [path for path in tracked("*.sh") if not (ROOT / path).read_text().startswith("#!/bin/zsh")]
  return execute([tool("shellcheck"), "--severity=warning", *files])


def plugins() -> Outcome:
  # CI는 PR의 base 커밋을 CHECK_BASE로 준다. 로컬은 origin/main과 비교한다.
  base = os.environ.get("CHECK_BASE") or "origin/main"
  if subprocess.run(["git", "rev-parse", "--verify", "-q", f"{base}^{{commit}}"], cwd=ROOT, capture_output=True).returncode != 0:
    outcome = execute([PYTHON, "scripts/validate_plugins.py"])
    return outcome if outcome.status == "FAIL" else Outcome("SKIP", f"{base}를 찾지 못해 version 증가 검사를 못 함(git fetch origin main)")
  return execute([PYTHON, "scripts/validate_plugins.py", "--base", base])


def selftest_argument(path: str) -> str | None:
  source = (ROOT / path).read_text()
  if '"--selftest"' in source or "'--selftest'" in source:
    return "--selftest"
  return "selftest" if '"selftest"' in source or "'selftest'" in source else None


def selftests(slow: bool) -> Callable[[], Outcome]:
  def run() -> Outcome:
    scripts = [path for path in tracked("plugins/**/scripts/*.py", ".agents/skills/*/scripts/*.py") if (path in FULL_ONLY_SELFTESTS) == slow]
    runnable = [(path, argument) for path in scripts if (argument := selftest_argument(path)) is not None]

    def selftest(item: tuple[str, str]) -> Outcome:
      return execute([PYTHON, *item])

    with ThreadPoolExecutor(os.cpu_count() or 2) as pool:
      outcomes = list(pool.map(selftest, runnable))
    failed = [f"{path}\n{outcome.detail[-1500:]}" for (path, _), outcome in zip(runnable, outcomes, strict=True) if outcome.status == "FAIL"]
    return Outcome("FAIL", "\n\n".join(failed)) if failed else Outcome("ok", f"selftest {len(runnable)}개")

  return run


def mods() -> Outcome:
  claude = shutil.which("claude")
  if claude is None:
    return Outcome("SKIP", "claude CLI 없음: mod 테스트는 'claude plugin test'로 돈다")
  details: list[str] = []
  for mod in sorted(path for path in (ROOT / "mods").iterdir() if path.is_dir()):
    for action in ("validate", "test"):
      outcome = execute([claude, "plugin", action, str(mod)])
      if outcome.status == "FAIL":
        return Outcome("FAIL", f"claude plugin {action} {mod.name}\n{outcome.detail}")
    details.append(mod.name)
  return Outcome("ok", f"mod {len(details)}개")


STAGES = (
  Stage("lint", "ruff: 안 쓰는 import·변수, 버그 패턴", command(tool("ruff"), "check", ".")),
  Stage("format", "ruff format: scripts/ 포맷", command(tool("ruff"), "format", "--check", ".")),
  Stage("types", "pyright strict: scripts/ 타입", command(tool("pyright"))),
  Stage("dead-code", "vulture: 죽은 코드", command(tool("vulture"), "scripts", "plugins", ".agents/skills", "--min-confidence", "80", "--exclude", "*/examples/*")),
  Stage("boundaries", "import 경계", command(PYTHON, "scripts/check_boundaries.py")),
  Stage("ast-rules", "ast-grep: 사용자 정의 린트와 규칙 시험", command("sh", "-c", f"'{tool('ast-grep')}' test --skip-snapshot-tests && '{tool('ast-grep')}' scan")),
  Stage("shell", "shellcheck: hook·skill 셸 스크립트", shell_scripts),
  Stage("plugins", "manifest·frontmatter·README 정합성", plugins),
  Stage("editvideo", "akbun-editvideo 문서 정합성", command(PYTHON, "scripts/validate_editvideo.py")),
  Stage("tests", "통합·속성·차등·계약 테스트", command(PYTHON, "-m", "unittest", "discover", "-s", "scripts", "-p", "test_*.py")),
  Stage("selftests", "skill 스크립트 selftest(골든 예시 포함)", selftests(slow=False)),
  Stage("proofs", "Z3: version·리스크 등급 규칙 증명", command(PYTHON, "scripts/prove_rules.py")),
  Stage("selftests-slow", "느리거나 브라우저·네트워크가 필요한 selftest", selftests(slow=True), full_only=True),
  Stage("mods", "mod 검사와 테스트(결정론적 시뮬레이션 포함)", mods, full_only=True),
  Stage("mutation", "뮤테이션 테스트", command(PYTHON, "scripts/mutation_test.py"), full_only=True),
)


def timed(stage: Stage) -> tuple[Stage, Outcome, float]:
  start = time.monotonic()
  try:
    outcome = stage.run()
  except (OSError, subprocess.SubprocessError) as error:
    outcome = Outcome("FAIL", f"{type(error).__name__}: {error}")
  return stage, outcome, time.monotonic() - start


def main() -> int:
  parser = argparse.ArgumentParser(description="저장소 검사를 한 번에 실행")
  parser.add_argument("--full", action="store_true", help="느린 단계까지 실행")
  parser.add_argument("--only", help="쉼표로 구분한 단계 이름만 실행")
  parser.add_argument("--strict", action="store_true", help="건너뛴 단계를 실패로 센다")
  parser.add_argument("--list", action="store_true", help="단계 목록만 출력")
  args = parser.parse_args()
  names = set(args.only.split(",")) if args.only else None
  unknown = (names or set()) - {stage.name for stage in STAGES}
  if unknown:
    parser.error(f"없는 단계: {sorted(unknown)}")
  chosen = [stage for stage in STAGES if (stage.name in names if names is not None else args.full or not stage.full_only)]
  if args.list:
    print("\n".join(f"{stage.name:15} {'full' if stage.full_only else 'fast'}  {stage.what}" for stage in STAGES))
    return 0
  with ThreadPoolExecutor(os.cpu_count() or 2) as pool:
    results = list(pool.map(timed, chosen))
  TRACE.parent.mkdir(parents=True, exist_ok=True)
  with TRACE.open("w") as trace:
    for stage, outcome, seconds in results:
      print(f"{outcome.status:4} {stage.name:15} {seconds:6.1f}s  {stage.what}")
      trace.write(json.dumps({"stage": stage.name, "status": outcome.status, "seconds": round(seconds, 2), "detail": outcome.detail[-4000:]}, ensure_ascii=False) + "\n")
  bad = [(stage, outcome) for stage, outcome, _ in results if outcome.status == "FAIL" or (args.strict and outcome.status == "SKIP")]
  for stage, outcome, _ in results:
    if outcome.status != "ok":
      print(f"\n--- {stage.name} ({outcome.status}) ---\n{outcome.detail[-4000:]}")
  counts = {status: sum(outcome.status == status for _, outcome, _ in results) for status in ("ok", "FAIL", "SKIP")}
  print(f"\n{'실패' if bad else '통과'}: {len(results)}단계 중 통과 {counts['ok']}, 실패 {counts['FAIL']}, 건너뜀 {counts['SKIP']}. 기록: {TRACE.relative_to(ROOT)}")
  return 1 if bad else 0


if __name__ == "__main__":
  sys.exit(main())
