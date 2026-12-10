# pyright: standard
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import check_boundaries
from check_boundaries import ROOT, boundary_errors, declared_dependencies

PEP723 = '# /// script\n# requires-python = ">=3.12"\n# dependencies = [{deps}]\n# ///\n'


class DeclaredDependencies(unittest.TestCase):
  def test_block_is_read_and_names_are_lowercased(self) -> None:
    self.assertEqual(declared_dependencies(PEP723.format(deps='"Pillow==11.3.0", "numpy>=2"')), {"pillow", "numpy"})
    self.assertEqual(declared_dependencies(PEP723.format(deps="")), set())
    self.assertEqual(declared_dependencies(PEP723.format(deps='"uvicorn[standard]>=0.30", "Resvg_Py"')), {"uvicorn", "resvg-py"})
    self.assertEqual(declared_dependencies('# /// script\n# requires-python = ">=3.12"\n# ///\n'), set())

  def test_no_block_is_not_an_empty_block(self) -> None:
    self.assertIsNone(declared_dependencies("import os\n"))
    self.assertIsNone(declared_dependencies('dependencies = ["pillow"]\n'))


class BoundaryTests(unittest.TestCase):
  def errors(self, files: dict[str, str]) -> list[str]:
    with tempfile.TemporaryDirectory() as temporary:
      root = Path(temporary)
      (root / "plugins").mkdir()
      (root / "scripts").mkdir()
      for rel, source in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)
      return boundary_errors(root)

  def test_current_repository_keeps_the_boundaries(self) -> None:
    self.assertEqual(boundary_errors(ROOT), [])

  def test_stdlib_same_plugin_host_and_allowed_packages_pass(self) -> None:
    files = {
      "plugins/p/skills/a/scripts/a.py": "import json\nfrom os import path\nimport b\nimport DaVinciResolveScript\nfrom PIL import Image\nfrom . import x\n",
      "plugins/p/skills/b/scripts/b.py": PEP723.format(deps='"pillow", "numpy"') + "import PIL.Image\nimport numpy\n",
    }
    self.assertEqual(self.errors(files), [])

  def test_unknown_package_is_rejected(self) -> None:
    errors = self.errors({"plugins/p/skills/a/scripts/a.py": "def run():\n  import requests\n"})
    self.assertEqual(errors, ["plugins/p/skills/a/scripts/a.py: 'requests'는 표준 라이브러리도, 같은 plugin의 모듈도, 허용한 외부 패키지도 아님"])

  def test_module_of_another_plugin_is_rejected(self) -> None:
    files = {"plugins/p/skills/a/scripts/a.py": "import other\n", "plugins/q/skills/b/scripts/other.py": "import json\n"}
    self.assertEqual(len(self.errors(files)), 1)

  def test_package_missing_from_pep723_block_is_rejected(self) -> None:
    errors = self.errors({"plugins/p/skills/a/scripts/a.py": PEP723.format(deps='"numpy"') + "from PIL import Image\n"})
    self.assertEqual(errors, ["plugins/p/skills/a/scripts/a.py: 'PIL'를 import하는데 PEP 723 dependencies에 'pillow'가 없음"])

  def test_repo_scripts_import_only_scripts_and_dev_packages(self) -> None:
    files = {
      "scripts/check.py": "import json\nimport helper\nimport yaml\nimport z3\nimport hypothesis\n",
      "scripts/helper.py": "",
      "plugins/p/skills/a/scripts/skillmod.py": "",
    }
    self.assertEqual(self.errors(files), [])
    files["scripts/check.py"] = "import skillmod\nimport PIL\n"
    self.assertEqual(self.errors(files), ["scripts/check.py: 'PIL'는 scripts/ 밖의 모듈", "scripts/check.py: 'skillmod'는 scripts/ 밖의 모듈"])

  def test_exit_code_follows_errors(self) -> None:
    self.assertEqual(check_boundaries.main(), 0)
    with mock.patch.object(check_boundaries, "boundary_errors", return_value=["x"]):
      self.assertEqual(check_boundaries.main(), 1)


if __name__ == "__main__":
  unittest.main()
