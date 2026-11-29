---
type: Architecture Decision Record
title: "0012 Single source per role, checked by an AI hook on commit"
description: "Commits touching plugins/*/skills/ are blocked by each AI tool's PreToolUse hook until the AI checks that every role has one source and reruns with SINGLE_SOURCE_CHECKED=1"
tags: [decision]
generated: { by: claude-code/claude-opus-5-5, at: 2026-11-29T19:00:00Z }
---

# 역할마다 원천은 한 곳, 커밋마다 AI hook이 검사시킨다

Scope: repo

## Decision

- skill의 디자인 값·그리기 코드·움직임 코드·타이밍 계산·규칙 문장은 역할마다 저장소 안 한 곳에만 둔다. AGENTS.md `플러그인 변경 규칙`의 한 줄이 원본이다.
- `.claude/hooks/check-single-source-before-commit.sh`를 Claude Code·Codex·Antigravity의 PreToolUse hook으로 건다. `git commit`에 `plugins/*/skills/` 변경이 있고 명령에 `SINGLE_SOURCE_CHECKED=1`이 없으면 막고 검사 지시를 돌려준다.

## Reason

akbun-presentation을 디자인 원천으로 만든 뒤(0010) 영상 skill이 움직임 코드를 따로 두려는 일이 생겼다. 같은 역할이 두 곳에 있으면 한쪽만 고쳐져 어긋난다. 이 판정은 파일 이름으로 못 하고 읽어야 알 수 있어, 스크립트가 아니라 AI에게 검사를 시킨다.

버린 대안: git pre-commit hook(사람 커밋까지 막고, AI에게 지시를 돌려줄 길이 없음), 스크립트로 중복 코드 탐지(역할이 같아도 글자는 달라 못 잡음), AGENTS.md 문장만 두기(읽고 지나침).

트레이드오프: skill을 건드린 커밋은 매번 한 번 막힌다. 표시는 AI가 스스로 붙이므로 검사를 했는지는 커밋 메시지와 리뷰로만 확인한다.
