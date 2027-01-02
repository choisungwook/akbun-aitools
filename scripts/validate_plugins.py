# /// script
# requires-python = ">=3.12"
# dependencies = ["PyYAML==6.0.3"]
# ///

import argparse
import json
import re
import subprocess
import sys
from collections.abc import Iterable, Mapping
from pathlib import Path

from repo_model import MANIFESTS, SemVer, frontmatter, manifest_version, plugin_dirs, skill_files

ROOT = Path(__file__).resolve().parents[1]


def skill_errors(plugin: Path, found: set[str]) -> list[str]:
  errors: list[str] = []
  for skill in skill_files(plugin):
    rel = f"{plugin.name}/skills/{skill.parent.name}"
    found.add(rel)
    data = frontmatter(skill.read_text())
    if isinstance(data, str):
      errors.append(f"{rel}: frontmatter 없음 또는 YAML 오류")
    elif data.get("name") != skill.parent.name:
      errors.append(f"{rel}: frontmatter name이 디렉터리 이름과 다름 ({data.get('name')})")
  return errors


def plugin_errors(root: Path) -> list[str]:
  errors: list[str] = []
  readme = (root / "README.md").read_text()
  _, marker, index = readme.partition("## plugin 목록")
  if not marker:
    errors.append("README.md: '## plugin 목록' 섹션 없음")
  listed = set(re.findall(r"plugins/([^/\s)]+/skills/[^/\s)]+)/", index))
  found: set[str] = set()
  for plugin in plugin_dirs(root):
    version = manifest_version(plugin)
    errors.extend(version if isinstance(version, list) else [])
    errors.extend(skill_errors(plugin, found))
  errors.extend(f"README.md: '## plugin 목록'에 없는 skill {rel}" for rel in sorted(found - listed))
  errors.extend(f"README.md: 존재하지 않는 skill 링크 {rel}" for rel in sorted(listed - found))
  errors.extend(table_errors(index))
  errors.extend(example_errors(readme))
  errors.extend(manual_errors(root, found))
  return errors


def table_errors(index: str) -> list[str]:
  """plugin 목록의 skill 표: 머리줄은 '| skill | 이럴 때 쓰세요 |', 표는 plugin 절마다 하나, 행은 '때'로 끝난다."""
  errors: list[str] = []
  headers = re.findall(r"^\|\s*skill\s*\|.*$", index, re.M | re.I)
  errors += [f"README.md: skill 표 머리줄은 '| skill | 이럴 때 쓰세요 |'여야 함 ('{h.strip()}')" for h in headers if h.strip() != "| skill | 이럴 때 쓰세요 |"]
  sections = len(re.findall(r"^### ", index, re.M))
  if len(headers) != sections:
    errors.append(f"README.md: plugin 절 {sections}개, skill 표 머리줄 {len(headers)}개")
  for name, text in re.findall(r"^\| \[([^\]]+)\]\(\./plugins/[^)]+\) \|([^|\n]*)\|\s*$", index, re.M):
    if not text.strip().endswith("때"):
      errors.append(f"README.md: {name} 행은 쓰면 좋은 상황을 '~할 때'로 끝내야 함 ('{text.strip()}')")
  return errors


def example_errors(readme: str) -> list[str]:
  """'## plugin 예시'의 '### ... 예시' 표는 칸마다 skill 이름과 그 skill의 그림만 두고, 칸은 이름순."""
  _, _, rest = readme.partition("## plugin 예시")
  section = rest.split("\n## ", 1)[0]
  errors: list[str] = []
  for title, body in re.findall(r"^### ([^\n]+ 예시)\n(.*?)(?=^### |\Z)", section, re.M | re.S):
    names: list[str] = []
    for cell in re.findall(r"<td[^>]*>.*?</td>", body, re.S):
      name = re.match(r'<td[^>]*><a href="[^"]*/([^"/]+)/SKILL\.md"><b>\1</b></a>', cell)
      linked = re.findall(r'<a href="[^"]*/([^"/]+)/SKILL\.md"><img ', cell)
      own = re.findall(rf'<img src="\./imgs/{re.escape(name[1])}[-./]', cell) if name else []
      if not name or not linked or set(linked) != {name[1]} or not len(linked) == len(own) == cell.count("<img "):
        errors.append(f"README.md: {title} 칸은 skill 이름 링크와 그 skill의 그림(./imgs/<skill 이름>…, SKILL.md 링크)만 둠 ({cell[:120]})")
      else:
        names.append(name[1])
    if "<img " in re.sub(r"<td[^>]*>.*?</td>", "", body, flags=re.S):
      errors.append(f"README.md: {title} 그림은 표 칸 안에 둠")
    if names != sorted(set(names)):
      errors.append(f"README.md: {title} 칸은 skill마다 하나씩 이름순으로 둠")
  return errors


def manual_errors(root: Path, found: set[str]) -> list[str]:
  """docs/manual_draw.md가 akbun-draw의 skill을 빠짐없이, 없는 skill 없이 다루는지 본다."""
  manual = root / "docs/manual_draw.md"
  draw = {rel.split("/")[-1] for rel in found if rel.startswith("akbun-draw/")}
  if not manual.exists():
    return ["docs/manual_draw.md 없음"]
  linked = set(re.findall(r"plugins/akbun-draw/skills/([^/\s)]+)/", manual.read_text()))
  errors = [f"docs/manual_draw.md: 빠진 skill {name}" for name in sorted(draw - linked)]
  errors += [f"docs/manual_draw.md: 존재하지 않는 skill {name}" for name in sorted(linked - draw)]
  for target in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", manual.read_text()):
    if "://" not in target and not (manual.parent / target).exists():
      errors.append(f"docs/manual_draw.md: 깨진 링크 {target}")
  return errors


def bump_errors(changed: Iterable[str], base_versions: Mapping[str, object], head_versions: Mapping[str, object]) -> list[str]:
  errors: list[str] = []
  for name in sorted(changed):
    base = SemVer.parse(base_versions.get(name))
    head = SemVer.parse(head_versions.get(name))
    if base is None or head is None:
      continue
    if head == base:
      errors.append(f"{name}: plugin 파일이 바뀌었는데 version이 base와 같음 ({base})")
    elif head not in base.bumps():
      errors.append(f"{name}: version은 base에서 한 번만 올림 ({base} -> {head})")
  return errors


def git(root: Path, *args: str) -> str:
  return subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True).stdout


def plugins_in_paths(paths: Iterable[str]) -> set[str]:
  names: set[str] = set()
  for line in paths:
    parts = line.split("/")
    if len(parts) < 3 or parts[0] != "plugins":
      continue
    if "/".join(parts[2:]) in MANIFESTS:
      continue
    names.add(parts[1])
  return names


def changed_plugins(root: Path, base: str) -> set[str]:
  return plugins_in_paths(git(root, "diff", "--name-only", "--no-renames", f"{base}...HEAD").splitlines())


def version_at(root: Path, ref: str, name: str) -> object:
  try:
    return json.loads(git(root, "show", f"{ref}:plugins/{name}/{MANIFESTS[0]}")).get("version")
  except (subprocess.CalledProcessError, json.JSONDecodeError):
    return None


def version_errors(root: Path, base: str) -> list[str]:
  changed = changed_plugins(root, base)
  base_versions = {name: version_at(root, base, name) for name in changed}
  head_versions = {name: version_at(root, "HEAD", name) for name in changed}
  return bump_errors(changed, base_versions, head_versions)


def main() -> int:
  parser = argparse.ArgumentParser(description="plugin manifest·SKILL.md frontmatter·README 목록·manual_draw 정합성 검사")
  parser.add_argument("--base", help="이 ref와 비교해 바뀐 plugin의 version 증가를 검사")
  args = parser.parse_args()
  errors = plugin_errors(ROOT)
  if args.base:
    errors.extend(version_errors(ROOT, args.base))
  if errors:
    print("\n".join(errors))
    return 1
  plugins = plugin_dirs(ROOT)
  skills = sum(len(skill_files(plugin)) for plugin in plugins)
  print(f"plugin {len(plugins)}개, skill {skills}개: manifest version·frontmatter·README 목록·manual_draw 정합성 확인")
  return 0


if __name__ == "__main__":
  sys.exit(main())
