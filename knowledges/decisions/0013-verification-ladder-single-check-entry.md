---
type: Architecture Decision Record
title: "0013 Verification ladder behind one pinned check entry"
description: "Checks are layered (types, static analysis, tests, proofs, runtime) and run through scripts/check.sh with uv-locked tools; the fast set must run offline inside a sandbox"
tags: [decision]
generated: { by: claude-code, at: 2026-12-10T12:00:00Z }
---

# 검사는 층으로 쌓고, 고정한 도구로 한 명령에서 돌린다

Scope: repo

## Decision

- 규칙은 판정할 수 있는 가장 앞 층에 둔다. 타입(`scripts/repo_model.py`) → 정적 분석(ruff, pyright strict, vulture, import 경계, ast-grep 규칙, shellcheck, actionlint) → 테스트(통합, 속성 기반, 차등, 계약, hook 기록 재생, skill selftest) → 증명(Z3) → 실행 중 확인(mod의 seed 시뮬레이션) → 마지막이 `AGENTS.md`·`SKILL.md` 문장.
- 모든 검사는 `scripts/check.sh` 하나로 돈다. 도구 버전은 `pyproject.toml`·`uv.lock`이 고정하고, 로컬·Claude 클라우드 세션·CI(`check.yml`)가 같은 명령을 쓴다. push 전 hook도 이 명령을 돌린다.
- 빠른 검사는 네트워크와 홈 디렉터리 쓰기 없이 돌아야 한다. 그렇지 못한 selftest(Chrome, 글꼴 내려받기, 60초 초과)는 `--full`로 보낸다.
- 검사 코드(`scripts/`)는 뮤테이션 테스트 점수 기준(`MIN_SCORE`)을 지키고, 기준은 올리기만 한다.
- 리스크 등급에 `mods/**`(중간), `.codex/**`·`pyproject.toml`·`uv.lock`·`sgconfig.yml`(높음)을 더한다.

## Reason

검사가 `validate_plugins.py`·`validate_editvideo.py`·`check_pr_body.py` 3개뿐이어서 skill 스크립트 selftest 45개, hook, mod 테스트는 CI에서 한 번도 돌지 않았다. 두 검사 스크립트가 frontmatter와 manifest를 각자 읽어 한쪽(정규식 대체 경로)이 잘못된 YAML을 통과시키고 있었다. agent가 규칙 문장을 읽고 지키기를 기대하는 것보다 도구가 막는 편이 빠르고 빠짐이 없다.

버린 대안:

- 검사마다 workflow와 명령을 따로 두기: 로컬에서 무엇을 돌려야 CI와 같은지 알 수 없고, PEP 723 블록마다 버전이 달라진다.
- skill 스크립트 전체에 포맷터·pyright 적용: 한 번에 1만 줄이 바뀌어 리뷰할 수 없다. skill 스크립트는 죽은 코드·실행 오류·import 경계·selftest만 건다.
- mutmut 같은 외부 뮤테이션 도구: 변이본을 디스크에 쓰고 프로세스를 fork해 샌드박스에서 동작이 달라진다. 구문 트리 변이를 메모리에서 올리는 러너 1개로 대신한다.
- TLA+ 모델 검사(akbun-message-queue): TLC jar를 내려받아 실행해야 하는데 이 작업 세션에서 허용되지 않아 검증하지 못했다. 같은 성질은 seed 시뮬레이션 테스트로 본다. Lean·Coq은 증명할 만한 대상(산술·순서 규칙)이 Z3로 충분해 쓰지 않는다.
- Claude Code 샌드박스를 저장소 설정으로 켜기: DaVinci Resolve·Apple Notes·Chrome을 다루는 skill이 동작하지 않게 된다. 켜는 것은 사용자가 정하고, 저장소는 켰을 때 검사가 돌도록 PyPI 도메인만 허용 목록에 둔다.

트레이드오프: push마다 빠른 검사(10~20초)가 한 번 돈다. 검사 도구를 올리려면 `uv.lock`을 고쳐야 한다. 기능 플래그·카나리 배포는 배포 단위가 plugin marketplace라 대상이 없어 넣지 않았다.
