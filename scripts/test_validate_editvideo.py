# pyright: standard
import shutil
import tempfile
import unittest
from pathlib import Path

from validate_editvideo import ROOT, frontmatter_errors, local_link_errors, repository_errors

VALID = "---\nname: sample\ndescription: 설명\ndisable-model-invocation: true\n---\n# Sample\n"


class FrontmatterTests(unittest.TestCase):
  def test_direct_invocation_key_is_supported(self):
    self.assertEqual(frontmatter_errors(VALID, "sample"), [])

  def test_policy_cannot_be_removed_or_misspelled(self):
    for content in (VALID.replace("disable-model-invocation: true\n", ""), VALID.replace("invocation", "invokation")):
      with self.subTest(content=content):
        self.assertTrue(frontmatter_errors(content, "sample"))

  def test_policy_requires_boolean_true(self):
    for value in ('"true"', "false", "1"):
      with self.subTest(value=value):
        self.assertTrue(frontmatter_errors(VALID.replace("true", value), "sample"))

  def test_malformed_metadata_is_rejected(self):
    for content in (VALID.replace("description: 설명", "description: ["), VALID.replace("description: 설명", "description: ''"), VALID.replace("name: sample", "name: wrong")):
      with self.subTest(content=content):
        self.assertTrue(frontmatter_errors(content, "sample"))

  def test_length_limits_are_inclusive(self):
    def content(name: str, description: str) -> str:
      return f"---\nname: {name}\ndescription: {description}\ndisable-model-invocation: true\n---\n"

    self.assertEqual(frontmatter_errors(content("a" * 64, "가" * 1024), "a" * 64), [])
    self.assertEqual(frontmatter_errors(content("a" * 65, "설명"), "a" * 65), ["name 형식 오류"])
    self.assertEqual(frontmatter_errors(content("sample", "가" * 1025), "sample"), ["description 형식 오류"])

  def test_each_rule_reports_its_own_error(self):
    self.assertEqual(frontmatter_errors(VALID.replace("name: sample", "name: Sample_1"), "Sample_1"), ["name 형식 오류"])
    self.assertEqual(frontmatter_errors(VALID.replace("name: sample", "name: other"), "sample"), ["name과 디렉터리 불일치"])
    self.assertEqual(frontmatter_errors(VALID.replace("설명", "a > b"), "sample"), ["description 형식 오류"])
    self.assertEqual(frontmatter_errors(VALID.replace("---\n# Sample", "extra: 1\n---\n# Sample"), "sample"), ["허용하지 않은 키: ['extra']"])
    self.assertEqual(frontmatter_errors("# Sample\n", "sample"), ["YAML frontmatter 없음"])


class LinkTests(unittest.TestCase):
  def test_only_missing_local_targets_are_reported(self):
    with tempfile.TemporaryDirectory() as temporary:
      page = Path(temporary) / "page.md"
      (Path(temporary) / "a b.md").write_text("")
      page.write_text("[웹](https://example.com/x) [절](#절) [있음](a%20b.md#절) [꺾쇠](<a%20b.md>) [없음](gone.md#절)\n")
      self.assertEqual(local_link_errors(page), ["없는 링크: gone.md#절"])


class RepositoryTests(unittest.TestCase):
  def test_stale_inventory_and_missing_prompt_are_rejected(self):
    with tempfile.TemporaryDirectory() as temporary:
      root = Path(temporary)
      for name in ("plugins", "docs", "mods", "knowledges"):
        shutil.copytree(ROOT / name, root / name)
      for name in ("README.md", "AGENTS.md"):
        shutil.copy2(ROOT / name, root / name)
      self.assertEqual(repository_errors(root), [])
      skill = root / "plugins/akbun-editvideo/skills/akbun-davinciresolve-saturation"
      skill.rename(skill.with_name("akbun-davinciresolve-saturation-renamed"))
      errors = repository_errors(root)
      self.assertTrue(any("목록 누락" in error for error in errors))
      self.assertTrue(any("없는 링크" in error for error in errors))
      self.assertTrue(any("prompt 오류" in error for error in errors))


if __name__ == "__main__":
  unittest.main()
