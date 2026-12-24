# pyright: standard
"""계약 테스트. 서로 다른 파일이 같은 사실을 말하는 곳이 어긋나지 않았는지 본다."""

import json
import re
import unittest
from pathlib import Path
from typing import Any

from repo_model import MANIFESTS, RiskTier, frontmatter, plugin_dirs, read_manifest

ROOT = Path(__file__).resolve().parents[1]
HOOK_CONFIGS = (".claude/settings.json", ".codex/hooks.json", ".agents/hooks.json")


def load(rel: str) -> Any:
  return json.loads((ROOT / rel).read_text())


def hook_scripts(rel: str) -> set[str]:
  """hook 설정이 부르는 .claude/hooks/ 스크립트 이름."""
  return set(re.findall(r"\.claude/hooks/([\w-]+\.sh)", (ROOT / rel).read_text()))


class MarketplaceContract(unittest.TestCase):
  def test_claude_marketplace_lists_every_plugin_and_mod(self) -> None:
    entries = {entry["name"]: entry["source"] for entry in load(".claude-plugin/marketplace.json")["plugins"]}
    on_disk = {path.name: f"./{path.relative_to(ROOT)}" for kind in ("plugins", "mods") for path in sorted((ROOT / kind).iterdir()) if path.is_dir()}
    self.assertEqual(entries, on_disk)

  def test_agents_marketplace_lists_every_plugin(self) -> None:
    entries = {entry["name"]: entry["source"]["path"] for entry in load(".agents/plugins/marketplace.json")["plugins"]}
    self.assertEqual(entries, {path.name: f"./plugins/{path.name}" for path in plugin_dirs(ROOT)})

  def test_manifest_name_is_the_directory_name(self) -> None:
    for plugin in plugin_dirs(ROOT):
      for rel in MANIFESTS:
        with self.subTest(plugin=plugin.name, manifest=rel):
          data = read_manifest(plugin / rel)
          self.assertNotIsInstance(data, str)
          assert not isinstance(data, str)
          self.assertEqual(data.get("name"), plugin.name)


class HookContract(unittest.TestCase):
  def test_registered_hook_scripts_exist(self) -> None:
    for rel in HOOK_CONFIGS:
      for name in hook_scripts(rel):
        with self.subTest(config=rel, hook=name):
          self.assertTrue((ROOT / ".claude/hooks" / name).is_file())

  def test_all_three_tools_register_the_same_gate_hooks(self) -> None:
    gates = {name for name in hook_scripts(HOOK_CONFIGS[0]) if "-before-" in name}
    self.assertTrue(gates)
    for rel in HOOK_CONFIGS[1:]:
      with self.subTest(config=rel):
        self.assertEqual(hook_scripts(rel), gates)


class RepoSkillContract(unittest.TestCase):
  def test_claude_and_codex_link_to_the_shared_skills(self) -> None:
    for rel in (".claude/skills", ".codex/skills"):
      with self.subTest(link=rel):
        self.assertTrue((ROOT / rel).is_symlink())
        self.assertEqual((ROOT / rel).resolve(), (ROOT / ".agents/skills").resolve())

  def test_shared_skills_work_in_every_tool(self) -> None:
    skills = sorted((ROOT / ".agents/skills").glob("*/SKILL.md"))
    self.assertTrue(skills)
    for skill in skills:
      with self.subTest(skill=skill.parent.name):
        content = skill.read_text()
        meta = frontmatter(content)
        assert not isinstance(meta, str), meta
        self.assertEqual(meta.get("name"), skill.parent.name)
        self.assertNotIn("$ARGUMENTS", content)
        codex = skill.parent / "agents/openai.yaml"
        codex_manual_only = codex.is_file() and "allow_implicit_invocation: false" in codex.read_text()
        self.assertEqual(meta.get("disable-model-invocation") is True, codex_manual_only)


class DocumentContract(unittest.TestCase):
  def test_scripts_named_in_workflows_and_agents_exist(self) -> None:
    sources = [*sorted((ROOT / ".github/workflows").glob("*.yml")), ROOT / "AGENTS.md"]
    for source in sources:
      for rel in sorted(set(re.findall(r"(?<![\w/.-])((?:scripts|\.claude/hooks)/[\w.-]+\.(?:py|sh))", source.read_text()))):
        with self.subTest(source=source.name, script=rel):
          self.assertTrue((ROOT / rel).is_file())

  def test_agents_risk_table_matches_the_code(self) -> None:
    table = (ROOT / "AGENTS.md").read_text().split("## 리스크 등급", 1)[1].split("\n## ", 1)[0]
    for label, cell in re.findall(r"^\| (낮음|중간|높음) \| ([^|]+) \|", table, re.M):
      for path in re.findall(r"`([^`]+)`", cell.split("(")[0]):
        with self.subTest(path=path):
          self.assertEqual(RiskTier.of_path(path.replace("**", "x")), RiskTier(label))


if __name__ == "__main__":
  unittest.main()
