"""skill 스크립트의 import 경계 검사.

skill은 plugin 단위로 설치되므로 스크립트가 import할 수 있는 것은 넷뿐이다.
1. 표준 라이브러리
2. 같은 plugin 안의 모듈
3. THIRD_PARTY에 적힌 외부 패키지. 스크립트에 PEP 723 블록이 있으면 그 dependencies에도 있어야 한다
4. HOST_PROVIDED: 실행하는 앱이 넣어 주는 모듈

저장소 검사 코드(scripts/)는 plugins/를 import하지 않고, 그 반대도 같다.
"""

from __future__ import annotations

import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# import 이름 → 배포 패키지 이름. 새 외부 패키지를 쓰려면 이 표에 한 줄을 더한다.
THIRD_PARTY = {
  "PIL": "pillow",
  "numpy": "numpy",
  "yaml": "pyyaml",
  "pygments": "pygments",
  "pptx": "python-pptx",
  "resvg_py": "resvg-py",
  "svgpathtools": "svgpathtools",
  "genanki": "genanki",
  "faster_whisper": "faster-whisper",
}
HOST_PROVIDED = {"DaVinciResolveScript"}
_PEP723 = re.compile(r"^# /// script\n(.*?)^# ///$", re.S | re.M)


def imported_modules(tree: ast.AST) -> set[str]:
  names: set[str] = set()
  for node in ast.walk(tree):
    if isinstance(node, ast.Import):
      names.update(alias.name.split(".")[0] for alias in node.names)
    elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
      names.add(node.module.split(".")[0])
  return names


def declared_dependencies(source: str) -> set[str] | None:
  """PEP 723 블록의 dependencies에 적힌 패키지 이름(소문자). 블록이 없으면 None."""
  block = _PEP723.search(source)
  if block is None:
    return None
  try:
    data = tomllib.loads("\n".join(line[2:] for line in block[1].splitlines()))
  except tomllib.TOMLDecodeError:
    return set()
  requirements: list[object] = data.get("dependencies", [])
  names = [match[0] for item in requirements if isinstance(item, str) and (match := re.match(r"[A-Za-z0-9_.-]+", item))]
  return {normalized(name) for name in names}


def normalized(package: str) -> str:
  """패키지 이름 비교용: 소문자, -_. 를 -로(PEP 503)."""
  return re.sub(r"[-_.]+", "-", package).lower()


def script_errors(path: Path, plugin_modules: set[str]) -> list[str]:
  source = path.read_text()
  declared = declared_dependencies(source)
  errors: list[str] = []
  for name in sorted(imported_modules(ast.parse(source))):
    if name in sys.stdlib_module_names or name in plugin_modules or name in HOST_PROVIDED:
      continue
    package = THIRD_PARTY.get(name)
    if package is None:
      errors.append(f"{path}: '{name}'는 표준 라이브러리도, 같은 plugin의 모듈도, 허용한 외부 패키지도 아님")
    elif declared is not None and normalized(package) not in declared:
      errors.append(f"{path}: '{name}'를 import하는데 PEP 723 dependencies에 '{package}'가 없음")
  return errors


def boundary_errors(root: Path) -> list[str]:
  errors: list[str] = []
  for plugin in sorted(path for path in (root / "plugins").iterdir() if path.is_dir()):
    scripts = sorted(plugin.rglob("*.py"))
    modules = {path.stem for path in scripts}
    for path in scripts:
      errors.extend(script_errors(path, modules))
  repo_modules = {path.stem for path in (root / "scripts").glob("*.py")}
  for path in sorted((root / "scripts").glob("*.py")):
    foreign = imported_modules(ast.parse(path.read_text())) - sys.stdlib_module_names - repo_modules - DEV_PACKAGES
    errors.extend(f"{path}: '{name}'는 scripts/ 밖의 모듈" for name in sorted(foreign))
  return [error.replace(f"{root}/", "") for error in errors]


# scripts/가 쓰는 외부 패키지. pyproject.toml의 dev 그룹에 고정돼 있다.
DEV_PACKAGES = {"yaml", "hypothesis", "z3"}


def main() -> int:
  errors = boundary_errors(ROOT)
  if errors:
    print("\n".join(errors))
    return 1
  print("import 경계: skill 스크립트는 표준 라이브러리·같은 plugin·허용한 패키지만 import함")
  return 0


if __name__ == "__main__":
  sys.exit(main())
