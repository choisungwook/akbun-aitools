"""저장소 검사가 함께 쓰는 타입. 문자열·튜플 대신 여기 타입으로 값을 주고받는다.

- SemVer: 'N.N.N' 형식만 만들 수 있다. 형식이 틀린 글자는 parse가 None을 돌려준다.
- RiskTier: 세 등급만 있다. 등급 비교는 rank로 한다.
- frontmatter, manifest_version: SKILL.md와 manifest 세 파일을 읽는 방법은 여기 한 곳에만 있다.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any, cast

import yaml

MANIFESTS = (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".antigravity-plugin/plugin.json")
_VERSION = re.compile(r"(\d+)\.(\d+)\.(\d+)")
_FRONTMATTER = re.compile(r"\A---\n(.*?)\n---(?:\n|$)", re.S)


def bump_candidates(major: Any, minor: Any, patch: Any) -> tuple[tuple[Any, Any, Any], ...]:
  """base에서 한 번 올린 version 3개(patch, minor, major 순).

  덧셈과 상수만 써서 정수와 Z3 정수 식 양쪽에서 같은 코드가 돈다. prove_rules.py가 이 함수를 그대로 증명한다.
  """
  return ((major, minor, patch + 1), (major, minor + 1, 0), (major + 1, 0, 0))


@dataclass(frozen=True, order=True)
class SemVer:
  major: int
  minor: int
  patch: int

  def __post_init__(self) -> None:
    if min(self.major, self.minor, self.patch) < 0:
      raise ValueError(f"version 숫자는 0 이상이어야 함: {self}")

  @classmethod
  def parse(cls, text: object) -> SemVer | None:
    match = _VERSION.fullmatch(text) if isinstance(text, str) else None
    return cls(int(match[1]), int(match[2]), int(match[3])) if match else None

  def bumps(self) -> frozenset[SemVer]:
    return frozenset(SemVer(*parts) for parts in bump_candidates(self.major, self.minor, self.patch))

  def __str__(self) -> str:
    return f"{self.major}.{self.minor}.{self.patch}"


class RiskTier(StrEnum):
  LOW = "낮음"
  MEDIUM = "중간"
  HIGH = "높음"

  @property
  def rank(self) -> int:
    return list(RiskTier).index(self)

  @classmethod
  def parse(cls, text: str) -> RiskTier | None:
    return cls(text) if text in cls._value2member_map_ else None

  @classmethod
  def of_path(cls, path: str) -> RiskTier:
    if path.startswith(HIGH_RISK):
      return cls.HIGH
    if path.startswith(MEDIUM_RISK):
      return cls.MEDIUM
    return cls.LOW

  @classmethod
  def of_paths(cls, paths: Iterable[str]) -> RiskTier:
    return max((cls.of_path(path) for path in paths), key=lambda tier: tier.rank, default=cls.LOW)


HIGH_RISK = ("AGENTS.md", "CLAUDE.md", ".github/", ".claude/", ".claude-plugin/", ".agents/", ".codex/", "scripts/", "pyproject.toml", "uv.lock", "sgconfig.yml")
MEDIUM_RISK = ("plugins/", "mods/")


def frontmatter(content: str) -> Mapping[str, Any] | str:
  """SKILL.md 머리의 YAML mapping. 읽지 못하면 이유를 글로 돌려준다."""
  match = _FRONTMATTER.match(content)
  if not match:
    return "YAML frontmatter 없음"
  try:
    data = yaml.safe_load(match[1])
  except yaml.YAMLError as error:
    return f"잘못된 YAML: {error}"
  if not isinstance(data, dict):
    return "frontmatter는 mapping이어야 함"
  return cast(Mapping[str, Any], data)


def read_manifest(path: Path) -> Mapping[str, Any] | str:
  if not path.exists():
    return "없음"
  try:
    data = json.loads(path.read_text())
  except json.JSONDecodeError as error:
    return f"JSON 오류: {error}"
  if not isinstance(data, dict):
    return "JSON 오류: object가 아님"
  return cast(Mapping[str, Any], data)


def manifest_version(plugin: Path) -> SemVer | list[str]:
  """manifest 세 파일이 같은 version이면 그 값, 아니면 오류 목록."""
  errors: list[str] = []
  versions: list[object] = []
  for rel in MANIFESTS:
    data = read_manifest(plugin / rel)
    if isinstance(data, str):
      errors.append(f"{plugin.name}: {rel} {data}")
    else:
      versions.append(data.get("version"))
  if errors:
    return errors
  version = SemVer.parse(versions[0])
  if version is None or any(other != versions[0] for other in versions):
    return [f"{plugin.name}: manifest {len(MANIFESTS)}개 파일의 version이 다르거나 형식 오류 {versions}"]
  return version


def plugin_dirs(root: Path) -> list[Path]:
  return sorted(path for path in (root / "plugins").iterdir() if path.is_dir())


def skill_files(plugin: Path) -> list[Path]:
  return sorted((plugin / "skills").glob("*/SKILL.md"))
