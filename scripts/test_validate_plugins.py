# pyright: standard
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from bump_version import bump, next_version

from repo_model import MANIFESTS, SemVer, manifest_version
from validate_plugins import ROOT, bump_errors, git, plugin_errors, plugins_in_paths


class BumpTests(unittest.TestCase):
  def test_one_step_bump_is_accepted(self):
    for head in ("1.0.16", "1.1.0", "2.0.0"):
      with self.subTest(head=head):
        self.assertEqual(bump_errors({"p"}, {"p": "1.0.15"}, {"p": head}), [])

  def test_same_or_skipped_version_is_rejected(self):
    for head in ("1.0.15", "1.0.17", "1.2.0", "0.9.0"):
      with self.subTest(head=head):
        self.assertTrue(bump_errors({"p"}, {"p": "1.0.15"}, {"p": head}))

  def test_new_plugin_and_unchanged_plugin_are_skipped(self):
    self.assertEqual(bump_errors({"new"}, {"new": None}, {"new": "1.0.0"}), [])
    self.assertEqual(bump_errors(set(), {"p": "1.0.0"}, {"p": "1.0.0"}), [])


class ChangedPluginTests(unittest.TestCase):
  def test_both_sides_of_a_move_count_and_manifests_do_not(self):
    paths = ["plugins/a/skills/s/SKILL.md", "plugins/b/skills/s/SKILL.md", "plugins/c/.claude-plugin/plugin.json", "README.md", "plugins"]
    self.assertEqual(plugins_in_paths(paths), {"a", "b"})

  def test_paths_shorter_than_a_plugin_file_do_not_count(self):
    self.assertEqual(plugins_in_paths(["plugins/a", "plugins/a/x.md", "docs/a/b.md", "plugins/b/.codex-plugin/plugin.json"]), {"a"})


class RepositoryTests(unittest.TestCase):
  def copy_repo(self, root):
    shutil.copytree(ROOT / "plugins", root / "plugins")
    shutil.copy2(ROOT / "README.md", root / "README.md")
    shutil.copytree(ROOT / "docs", root / "docs")

  def test_current_repository_is_consistent(self):
    with tempfile.TemporaryDirectory() as temporary:
      root = Path(temporary)
      self.copy_repo(root)
      self.assertEqual(plugin_errors(root), [])

  def test_renamed_skill_and_version_mismatch_are_rejected(self):
    with tempfile.TemporaryDirectory() as temporary:
      root = Path(temporary)
      self.copy_repo(root)
      skill = root / "plugins/akbun-draw/skills/akbun-mascot-whale"
      skill.rename(skill.with_name("akbun-mascot-renamed"))
      manifest = root / "plugins/akbun-writing/.codex-plugin/plugin.json"
      data = json.loads(manifest.read_text())
      data["version"] = "9.9.9"
      manifest.write_text(json.dumps(data))
      antigravity = root / "plugins/akbun-draw/.antigravity-plugin/plugin.json"
      data = json.loads(antigravity.read_text())
      data["version"] = "9.9.9"
      antigravity.write_text(json.dumps(data))
      (root / "plugins/akbun-pulse/.antigravity-plugin/plugin.json").unlink()
      errors = plugin_errors(root)
      self.assertTrue(any("디렉터리 이름과 다름" in error for error in errors))
      self.assertTrue(any("'## plugin 목록'에 없는 skill" in error for error in errors))
      self.assertTrue(any("존재하지 않는 skill 링크" in error for error in errors))
      self.assertTrue(any("akbun-writing: manifest" in error for error in errors))
      self.assertTrue(any("akbun-draw: manifest" in error for error in errors))
      self.assertIn("akbun-pulse: .antigravity-plugin/plugin.json 없음", errors)

  def test_old_table_header_and_manual_gaps_are_rejected(self):
    with tempfile.TemporaryDirectory() as temporary:
      root = Path(temporary)
      self.copy_repo(root)
      readme = root / "README.md"
      readme.write_text(readme.read_text().replace("| skill | 이럴 때 쓰세요 |", "| skill | 하는 일 |", 1))
      manual = root / "docs/manual_draw.md"
      manual.write_text(manual.read_text().replace("akbun-draw-explain-sora/SKILL.md", "akbun-draw-gone/SKILL.md"))
      errors = plugin_errors(root)
      self.assertTrue(any("머리줄" in error and "하는 일" in error for error in errors))
      self.assertTrue(any("빠진 skill akbun-draw-explain-sora" in error for error in errors))
      self.assertTrue(any("존재하지 않는 skill akbun-draw-gone" in error for error in errors))
      readme.write_text(
        readme.read_text().replace("| 기술 블로그 글을 akbun 말투로 처음부터 쓸 때 |", "| akbun 스타일 기술 글 |", 1).replace("| skill | 이럴 때 쓰세요 |", "| Skill | 설명 | 비고 |", 1)
      )
      manual.write_text(manual.read_text().replace("../plugins/akbun-draw/skills/akbun-mascot-whale/SKILL.md", "../plugin/akbun-draw/skills/akbun-mascot-whale/SKILL.md"))
      errors = plugin_errors(root)
      self.assertTrue(any("akbun-writing 행은" in error for error in errors))
      self.assertTrue(any("'| Skill | 설명 | 비고 |'" in error for error in errors))
      self.assertTrue(any("깨진 링크 ../plugin/akbun-draw" in error for error in errors))
      manual.unlink()
      self.assertIn("docs/manual_draw.md 없음", plugin_errors(root))
      original = readme.read_text()
      deck = "akbun-edit-deck-motion"
      for old, new, message in (
        (f"<b>{deck}</b>", "<b>akbun-other</b>", "akbun-editvideo 예시 칸은 skill 이름 링크와"),
        (f'{deck}/SKILL.md"><img ', 'akbun-other/SKILL.md"><img ', "akbun-editvideo 예시 칸은 skill 이름 링크와"),
        (f'{deck}/SKILL.md"><img ', f'{deck}/SKILL.md"><img src="x.png"><img ', "akbun-editvideo 예시 칸은 skill 이름 링크와"),
        (f"./imgs/{deck}.gif", "./imgs/akbun-other.gif", "akbun-editvideo 예시 칸은 skill 이름 링크와"),
        ("### akbun-editvideo 예시\n", '### akbun-editvideo 예시\n<img src="x.png">\n', "akbun-editvideo 예시 그림은 표 칸 안에"),
        (deck, "akbun-a", "akbun-editvideo 예시 칸은 skill마다 하나씩 이름순"),
      ):
        readme.write_text(original.replace(old, new))
        self.assertTrue(any(message in error for error in plugin_errors(root)), message)


class BumpVersionTests(unittest.TestCase):
  def test_changed_plugin_is_bumped_exactly_once(self):
    with tempfile.TemporaryDirectory() as temporary:
      root = Path(temporary)
      for name in ("a", "b"):
        for rel in MANIFESTS:
          path = root / "plugins" / name / rel
          path.parent.mkdir(parents=True)
          path.write_text(json.dumps({"name": name, "version": "1.0.9"}, indent=2))
        (root / "plugins" / name / "skills").mkdir()
      for arguments in (["init", "-q", "-b", "main"], ["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base"]):
        git(root, *arguments)
      (root / "plugins/a/skills/new.md").write_text("새 파일")
      self.assertEqual(bump(root, "HEAD", minor=False), ["a: 1.0.9 → 1.0.10"])
      self.assertEqual(manifest_version(root / "plugins/a"), SemVer(1, 0, 10))
      self.assertEqual(manifest_version(root / "plugins/b"), SemVer(1, 0, 9))
      self.assertEqual(bump(root, "HEAD", minor=True), ["a: 이미 1.0.10 (base 1.0.9)"])
      self.assertEqual(bump_errors({"a"}, {"a": "1.0.9"}, {"a": str(manifest_version(root / "plugins/a"))}), [])

  def test_minor_bump_resets_patch(self):
    self.assertEqual(next_version(SemVer(1, 2, 3), minor=True), SemVer(1, 3, 0))


if __name__ == "__main__":
  unittest.main()
