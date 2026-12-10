# /// script
# requires-python = ">=3.12"
# dependencies = ["PyYAML==6.0.3"]
# ///

import re
import sys
from pathlib import Path
from typing import cast
from urllib.parse import unquote, urlsplit

from repo_model import frontmatter, read_manifest, skill_files

ROOT = Path(__file__).resolve().parents[1]
CODEX_MANIFEST = ".codex-plugin/plugin.json"
ALLOWED_KEYS = {"name", "description", "license", "allowed-tools", "metadata", "disable-model-invocation"}


def frontmatter_errors(content: str, directory_name: str) -> list[str]:
  data = frontmatter(content)
  if isinstance(data, str):
    return [data]
  errors: list[str] = []
  unknown = set(data) - ALLOWED_KEYS
  if unknown:
    errors.append(f"허용하지 않은 키: {sorted(map(str, unknown))}")
  name = data.get("name")
  if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
    errors.append("name 형식 오류")
  if name != directory_name:
    errors.append("name과 디렉터리 불일치")
  description = data.get("description")
  if not isinstance(description, str) or not description.strip() or len(description) > 1024 or any(c in description for c in "<>"):
    errors.append("description 형식 오류")
  if data.get("disable-model-invocation") is not True:
    errors.append("직접 호출 전용 boolean true 필요")
  return errors


def local_link_errors(path: Path) -> list[str]:
  errors: list[str] = []
  links: list[str] = re.findall(r"\]\(([^\s)]+)\)", path.read_text())
  for link in links:
    target = link.strip("<>")
    if str(urlsplit(target).scheme) or target.startswith("#"):
      continue
    destination = unquote(target.split("#", 1)[0])
    if not (path.parent / destination).exists():
      errors.append(f"없는 링크: {target}")
  return errors


def indexed_skills(content: str) -> set[str]:
  return set(re.findall(r"plugins/akbun-editvideo/skills/([^/\s)]+)/", content))


def repository_errors(root: Path) -> list[str]:
  plugin = root / "plugins/akbun-editvideo"
  files = skill_files(plugin)
  names = {path.parent.name for path in files}
  errors: list[str] = []
  if not files:
    return ["영상 스킬 없음"]
  for path in files:
    errors.extend(f"{path.relative_to(root)}: {error}" for error in frontmatter_errors(path.read_text(), path.parent.name))
  for document in ("README.md", "docs/manual_editvideo.md"):
    indexed = indexed_skills((root / document).read_text())
    if indexed != names:
      errors.append(f"{document}: 목록 누락={sorted(names - indexed)}, 오래된 항목={sorted(indexed - names)}")
  documents = list((plugin / "skills").rglob("*.md"))
  documents += [root / name for name in ("README.md", "docs/manual_editvideo.md", "docs/terms_editvideo.md", "docs/README.md")]
  for path in documents:
    errors.extend(f"{path.relative_to(root)}: {error}" for error in local_link_errors(path))
  codex = read_manifest(plugin / CODEX_MANIFEST)
  if isinstance(codex, str):
    return [*errors, f"{CODEX_MANIFEST} {codex}"]
  listed: object = codex.get("interface", {}).get("defaultPrompt", [])
  prompts = [prompt for prompt in cast(list[object], listed) if isinstance(prompt, str)] if isinstance(listed, list) else None
  if prompts is None or len(prompts) != len(cast(list[object], listed)):
    errors.append("defaultPrompt는 문자열 목록이어야 함")
    prompts = []
  called = set(re.findall(r"\(((?:akbun-|davinciresolve-)[a-z0-9-]+)\)", "\n".join(prompts)))
  required = {name for name in names if name.startswith("akbun-davinciresolve-look-")}
  if called - names or required - called:
    errors.append(f"prompt 오류: 없는 스킬={sorted(called - names)}, 새 스킬 예시 누락={sorted(required - called)}")
  agents = (root / "AGENTS.md").read_text()
  for document in ("docs/manual_editvideo.md", "docs/terms_editvideo.md"):
    if document not in agents:
      errors.append(f"AGENTS 문서 갱신 규칙 누락: {document}")
  return errors


def main() -> int:
  errors = repository_errors(ROOT)
  if errors:
    print("\n".join(errors))
    return 1
  count = len(skill_files(ROOT / "plugins/akbun-editvideo"))
  print(f"{count}개 스킬: frontmatter·README·매뉴얼·로컬 링크·manifest·prompt 정합성 확인")
  return 0


if __name__ == "__main__":
  sys.exit(main())
