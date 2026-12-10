"""base와 비교해 파일이 바뀐 plugin의 manifest 세 파일 version을 한 번 올린다.

  uv run --locked scripts/bump_version.py [--base origin/main] [--minor]

커밋하지 않은 변경과 새 파일도 센다. 이미 base보다 올라가 있는 plugin은 건드리지 않으므로 여러 번 실행해도 한 번만 오른다.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from repo_model import MANIFESTS, SemVer, bump_candidates, manifest_version
from validate_plugins import ROOT, git, plugins_in_paths, version_at


def next_version(base: SemVer, minor: bool) -> SemVer:
  by_patch, by_minor, _ = bump_candidates(base.major, base.minor, base.patch)
  return SemVer(*(by_minor if minor else by_patch))


def write_version(plugin: Path, old: SemVer, new: SemVer) -> None:
  for rel in MANIFESTS:
    path = plugin / rel
    text, count = re.subn(rf'("version"\s*:\s*"){re.escape(str(old))}(")', rf"\g<1>{new}\g<2>", path.read_text(), count=1)
    if count != 1:
      raise SystemExit(f"{path}: version {old} 줄을 찾지 못함")
    path.write_text(text)


def bump(root: Path, base_ref: str, minor: bool) -> list[str]:
  """바뀐 plugin마다 한 일을 한 줄씩 돌려준다."""
  changed = git(root, "diff", "--name-only", "--no-renames", base_ref).splitlines() + git(root, "ls-files", "--others", "--exclude-standard").splitlines()
  report: list[str] = []
  for name in sorted(plugins_in_paths(changed)):
    plugin = root / "plugins" / name
    base = SemVer.parse(version_at(root, base_ref, name))
    current = manifest_version(plugin) if plugin.is_dir() else None
    if base is None or current is None:
      continue
    if isinstance(current, list):
      report.extend(current)
    elif current != base:
      report.append(f"{name}: 이미 {current} (base {base})")
    else:
      new = next_version(base, minor)
      write_version(plugin, base, new)
      report.append(f"{name}: {base} → {new}")
  return report


def main() -> int:
  parser = argparse.ArgumentParser(description="바뀐 plugin의 version을 base에서 한 번 올린다")
  parser.add_argument("--base", default="origin/main")
  parser.add_argument("--minor", action="store_true", help="patch 대신 minor를 올린다")
  args = parser.parse_args()
  print("\n".join(bump(ROOT, args.base, args.minor)) or "바뀐 plugin 없음")
  return 0


if __name__ == "__main__":
  sys.exit(main())
