---
type: Policy
title: Single source per role
description: "Each role a skill plays (design values, render code, motion code, timing math, rule text) has one source in the repo; an AI hook asks for the check before every commit that touches skills"
tags: [policy]
generated: { by: claude-code/claude-opus-5-6, at: 2026-12-24T06:10:00Z }
stale_after: 2027-05-29T00:00:00Z
sources:
  - id: agents
    resource: ../../AGENTS.md
    title: AGENTS.md
    last_modified: 2026-11-29T19:00:00Z
  - id: hook
    resource: ../../.claude/hooks/check-single-source-before-commit.sh
    title: check-single-source-before-commit.sh
    last_modified: 2026-11-29T19:00:00Z
---

Each role a skill plays has one source in the repo.

## Rules

- Roles: design values, render code, motion (interpolation) code, timing math, rule text. When another skill or plugin already has the role, reuse that source through an output-folder contract or merge into one place; never copy.[^agents]
- Example: dark presentation design lives in akbun-presentation `references/tokens.json` and `scripts/render.html` ([0010](../decisions/0010-presentation-is-design-source.md)).
- Before `git commit`, when staged files (or files the same command adds) include `plugins/*/skills/`, the hook blocks and tells the AI to list each changed file's role, grep the repo for the same role, merge or write the reason for keeping two in the commit message, then rerun with `SINGLE_SOURCE_CHECKED=1`.[^hook] Claude Code, Codex and Antigravity (`--agy`) register it like the knowledges hook, and it picks the checkout the same way ([verification](verification.md)). Self-test: `bash .claude/hooks/check-single-source-before-commit.sh --selftest`.
- Decision: [0012](../decisions/0012-single-source-checked-by-ai-hook.md).

[^agents]: AGENTS.md
[^hook]: check-single-source-before-commit.sh
