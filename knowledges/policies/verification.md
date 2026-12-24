---
type: Policy
title: Verification
description: "Run the checks matching the changed paths while editing and put commands and output in the PR verification table"
tags: [policy]
generated: { by: claude-code/claude-opus-5-6, at: 2026-12-24T06:10:00Z }
stale_after: 2027-05-13T00:00:00Z
sources:
  - id: agents
    resource: ../../AGENTS.md
    title: AGENTS.md
    last_modified: 2026-11-29T19:00:00Z
---

Run the checks matching the changed paths while editing and put commands and output in the PR verification table.

## Rules

- Anything, before push → `scripts/check.sh` (fast: lint, format, types, dead code, import boundaries, ast-grep rules, shell, consistency checks, tests, offline selftests, Z3 proofs). `scripts/**`, hooks, `mods/**`, toolchain → `scripts/check.sh --full` (adds mutation testing, slow or browser/network selftests, mod tests). See [check](../checks/check.md) and [decision 0013](../decisions/0013-verification-ladder-single-check-entry.md).[^agents]
- Prefer the earliest layer that can decide: types, static analysis, tests, proofs, runtime checks; a written rule only when none can.
- plugins/, README, docs/manual_draw.md → validate_plugins.py --base origin/main.
- akbun-editvideo, docs/ → validate_editvideo.py.
- Before a PR, a subagent without the authoring context reviews the diff; the result goes in the verification table.
- Before `git push` or `gh pr create`, when plugins/, knowledges/decisions/, scripts/ or AGENTS.md changed, the branch must change `knowledges/log.md` and add a `knowledges/decisions/NNNN-*.md` record when the decision meets the three decision-record conditions (or add `결정 없음: <reason>` to the log line); `.claude/hooks/check-knowledges-before-push.sh` blocks the command otherwise, and once the records are there it runs `scripts/check.sh` and blocks on failure (not when uv is missing). Claude Code (`.claude/settings.json`), Codex (`.codex/hooks.json`) and Antigravity (`.agents/hooks.json`, `--agy`) all call it; tools without hooks check by hand. Both hooks check the checkout in the input's `cwd` when it belongs to the same repository (a linked worktree), else `CLAUDE_PROJECT_DIR`; `cd x &&` and `git -C x` inside the command are not followed.
- Before `git commit` touching `plugins/*/skills/`, `.claude/hooks/check-single-source-before-commit.sh` (same three registrations) blocks until the AI checks [single source per role](single-source.md) and reruns with `SINGLE_SOURCE_CHECKED=1`.
- Before opening a PR, run `scripts/check.sh --full` locally (the same command as the `Check` workflow); before merging, `gh pr checks <n>` must be all pass. A red check that already fails on main is not waved through as pre-existing: it is fixed in the same PR or in a fix PR merged first. Rejected: merging with a PR comment that blames main — main stayed red after #380 and every later PR inherited the failure.
- Checks: [check](../checks/check.md), [validate-plugins](../checks/validate-plugins.md), [validate-editvideo](../checks/validate-editvideo.md), [check-pr-body](../checks/check-pr-body.md).

[^agents]: AGENTS.md
