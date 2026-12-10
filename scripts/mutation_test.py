"""뮤테이션 테스트. 검사 코드를 한 군데씩 일부러 틀리게 바꾸고 테스트가 실패하는지 본다.

살아남은 변이(테스트가 여전히 통과)는 그 줄을 지키는 테스트가 없다는 뜻이다.
변이는 구문 트리에서 만든다: 비교 연산자 교체, and↔or, not 제거, 정수 상수 +1.
변이한 모듈은 디스크에 쓰지 않고 원래 파일 이름으로 메모리에 올려 테스트를 돌린다.
"""

from __future__ import annotations

import argparse
import ast
import copy
import os
import subprocess
import sys
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
TARGETS = ("repo_model", "check_pr_body", "validate_plugins", "validate_editvideo", "check_boundaries")
# 살아남아도 되는 변이 비율의 상한을 지키는 기준. 점수가 오르면 이 값도 올린다(내리지 않는다).
MIN_SCORE = 0.90
COMPARE: dict[type[ast.cmpop], type[ast.cmpop]] = {
  ast.Eq: ast.NotEq,
  ast.NotEq: ast.Eq,
  ast.Lt: ast.LtE,
  ast.LtE: ast.Lt,
  ast.Gt: ast.GtE,
  ast.GtE: ast.Gt,
  ast.In: ast.NotIn,
  ast.NotIn: ast.In,
  ast.Is: ast.IsNot,
  ast.IsNot: ast.Is,
}
BOOTSTRAP = """
import sys, types, unittest
name, path, scripts = sys.argv[1:4]
sys.path.insert(0, scripts)
module = types.ModuleType(name)
module.__file__ = path
sys.modules[name] = module
exec(compile(sys.stdin.read(), path, "exec"), module.__dict__)
tests = unittest.defaultTestLoader.discover(scripts, pattern="test_*.py")
sys.exit(0 if unittest.TextTestRunner(failfast=True, verbosity=0).run(tests).wasSuccessful() else 1)
"""


@dataclass(frozen=True)
class Mutant:
  module: str
  line: int
  change: str
  source: str


def swap(node: ast.AST) -> Iterator[tuple[str, ast.AST]]:
  """node 하나를 바꾼 사본들. (설명, 바꾼 node)."""
  if isinstance(node, ast.Compare):
    for index, op in enumerate(node.ops):
      other = COMPARE.get(type(op))
      if other is not None:
        changed = copy.deepcopy(node)
        changed.ops[index] = other()
        yield f"{type(op).__name__} → {other.__name__}", changed
  elif isinstance(node, ast.BoolOp):
    changed = copy.deepcopy(node)
    changed.op = ast.Or() if isinstance(node.op, ast.And) else ast.And()
    yield f"{type(node.op).__name__} → {type(changed.op).__name__}", changed
  elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
    yield "not 제거", copy.deepcopy(node.operand)
  elif isinstance(node, ast.Constant) and type(node.value) is int:
    yield f"{node.value} → {node.value + 1}", ast.Constant(node.value + 1)


class Replace(ast.NodeTransformer):
  def __init__(self, target: ast.AST, replacement: ast.AST) -> None:
    self.target = target
    self.replacement = replacement

  def visit(self, node: ast.AST) -> ast.AST:
    if node is self.target:
      return ast.copy_location(self.replacement, node)
    return super().visit(node)


def mutants(module: str) -> list[Mutant]:
  tree = ast.parse((SCRIPTS / f"{module}.py").read_text())
  found: list[Mutant] = []
  for node in ast.walk(tree):
    for change, replacement in swap(node):
      original = copy.deepcopy(tree)
      twin = next(candidate for candidate, source in zip(ast.walk(original), ast.walk(tree), strict=True) if source is node)
      changed = ast.fix_missing_locations(Replace(twin, replacement).visit(original))
      found.append(Mutant(module, getattr(node, "lineno", 0), change, ast.unparse(changed)))
  return found


def survives(mutant: Mutant) -> bool:
  path = str(SCRIPTS / f"{mutant.module}.py")
  try:
    result = subprocess.run(
      [sys.executable, "-c", BOOTSTRAP, mutant.module, path, str(SCRIPTS)],
      input=mutant.source,
      capture_output=True,
      text=True,
      timeout=120,
      env={**os.environ, "HYPOTHESIS_PROFILE": "mutation"},
    )
  except subprocess.TimeoutExpired:
    # 변이가 무한 반복을 만든 경우다. 원본은 main이 먼저 확인한다.
    return False
  return result.returncode == 0


def main() -> int:
  parser = argparse.ArgumentParser(description="scripts/ 검사 코드의 뮤테이션 테스트")
  parser.add_argument("modules", nargs="*", default=list(TARGETS))
  parser.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
  args = parser.parse_args()
  # 변이 없이도 테스트가 실패하면 모든 변이가 잡힌 것처럼 보인다. 먼저 원본으로 한 번 돌린다.
  for module in args.modules:
    if not survives(Mutant(module, 0, "원본", (SCRIPTS / f"{module}.py").read_text())):
      print(f"원본 scripts/{module}.py로 테스트가 통과하지 않아 뮤테이션 테스트를 할 수 없음")
      return 1
  everything = [mutant for module in args.modules for mutant in mutants(module)]
  with ThreadPoolExecutor(args.jobs) as pool:
    alive = [mutant for mutant, survived in zip(everything, pool.map(survives, everything), strict=True) if survived]
  for mutant in alive:
    print(f"살아남음  scripts/{mutant.module}.py:{mutant.line}  {mutant.change}")
  score = 1 - len(alive) / len(everything) if everything else 1.0
  print(f"변이 {len(everything)}개 중 {len(everything) - len(alive)}개를 테스트가 잡음 (점수 {score:.2f}, 기준 {MIN_SCORE:.2f})")
  return 0 if score >= MIN_SCORE else 1


if __name__ == "__main__":
  sys.exit(main())
