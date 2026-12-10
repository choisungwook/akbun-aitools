# pyright: standard
"""Z3로 규칙이 모든 입력에서 성립함을 증명한다. 예시를 돌리는 테스트와 달리 반례가 없음을 보인다.

- version: repo_model.bump_candidates를 Z3 정수 식으로 그대로 실행해, 0 이상인 모든 (major, minor, patch)에서
  후보 3개가 서로 다르고, patch 증가는 base 바로 다음 version, minor·major 증가는 그 자리 숫자가 커진
  version 중 가장 앞(아래 자리를 0으로 되돌린 값)임을 증명한다.
- 리스크 등급: 어떤 경로 문자열도 높음 접두사와 중간 접두사를 동시에 갖지 않음을 증명한다(판정 순서와 무관).
"""

from __future__ import annotations

import sys
from typing import Any

import z3

from repo_model import HIGH_RISK, MEDIUM_RISK, bump_candidates

Triple = tuple[Any, Any, Any]


def later(a: Triple, b: Triple) -> Any:
  """a가 b보다 뒤 version(사전식 순서)."""
  return z3.Or(a[0] > b[0], z3.And(a[0] == b[0], a[1] > b[1]), z3.And(a[0] == b[0], a[1] == b[1], a[2] > b[2]))


def same(a: Triple, b: Triple) -> Any:
  return z3.And(a[0] == b[0], a[1] == b[1], a[2] == b[2])


def not_before(a: Triple, b: Triple) -> Any:
  return z3.Or(same(a, b), later(a, b))


def counterexample(assumption: Any, claim: Any) -> str | None:
  """assumption 아래에서 claim이 깨지는 입력. 없으면 None(= 증명됨)."""
  solver = z3.Solver()
  solver.add(assumption, z3.Not(claim))
  result = solver.check()
  if result == z3.unsat:
    return None
  return str(solver.model()) if result == z3.sat else "판정 불가(unknown)"


def claims() -> dict[str, tuple[Any, Any]]:
  major, minor, patch = z3.Ints("major minor patch")
  base: Triple = (major, minor, patch)
  natural = z3.And(major >= 0, minor >= 0, patch >= 0)
  by_patch, by_minor, by_major = bump_candidates(major, minor, patch)
  other_major, other_minor, other_patch = z3.Ints("other_major other_minor other_patch")
  other: Triple = (other_major, other_minor, other_patch)
  other_natural = z3.And(*[part >= 0 for part in other])
  path = z3.String("path")
  high = z3.Or(*[z3.PrefixOf(z3.StringVal(prefix), path) for prefix in HIGH_RISK])
  medium = z3.Or(*[z3.PrefixOf(z3.StringVal(prefix), path) for prefix in MEDIUM_RISK])
  return {
    "version: 올린 version은 모두 base보다 뒤": (natural, z3.And(later(by_patch, base), later(by_minor, base), later(by_major, base))),
    "version: 후보 3개는 서로 다름": (natural, z3.Not(z3.Or(same(by_patch, by_minor), same(by_minor, by_major), same(by_patch, by_major)))),
    "version: patch 증가는 base 바로 다음 version": (z3.And(natural, other_natural, later(other, base)), not_before(other, by_patch)),
    "version: minor 증가는 minor가 커진 가장 앞 version": (z3.And(natural, other_natural, other[0] == major, other[1] > minor), not_before(other, by_minor)),
    "version: major 증가는 major가 커진 가장 앞 version": (z3.And(natural, other_natural, other[0] > major), not_before(other, by_major)),
    "리스크: 높음과 중간 접두사는 겹치지 않음": (z3.BoolVal(True), z3.Not(z3.And(high, medium))),
  }


def main() -> int:
  failed = 0
  for name, (assumption, claim) in claims().items():
    found = counterexample(assumption, claim)
    print(f"{'증명' if found is None else '반례'}  {name}" + ("" if found is None else f"  {found}"))
    failed += found is not None
  return 1 if failed else 0


if __name__ == "__main__":
  sys.exit(main())
