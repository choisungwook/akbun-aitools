---
type: Claude Code Plugin
title: akbun-analysis
description: "Code review and change analysis skills — why/how investigation of PRs from git history, diff blast-radius proof by execution, credential authn/authz checks, adversarial review, and cognitive-load review"
resource: ../../plugins/akbun-analysis/
tags: [plugin]
generated: { by: claude-code, at: 2026-12-23T00:00:00Z }
stale_after: 2027-02-13T00:00:00Z
sources:
  - id: manifest
    resource: ../../plugins/akbun-analysis/.claude-plugin/plugin.json
    title: akbun-analysis Claude manifest
    last_modified: 2026-11-13T13:19:20Z
  - id: readme
    resource: ../../README.md
    title: README plugin list
    last_modified: 2026-11-13T14:10:15Z
---

Code review and change analysis skills — why/how investigation of PRs from git history, diff blast-radius proof by execution, credential authn/authz checks, adversarial review, and cognitive-load review[^readme]

## Where

- Skills: [plugins/akbun-analysis/skills/](../../plugins/akbun-analysis/skills/)
- Three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`), same `version`[^manifest]. Rules: [plugin-versioning](../policies/plugin-versioning.md)
- Cognitive-load audit (`akbun-analysis-review-cognitive-load`) keeps its rules as natural-language JSONL in `references/`; measuring code is written per run, not stored
- Skill list and when to use each: README `## plugin 목록` → `### akbun-analysis` table (source of truth)[^readme]

[^manifest]: akbun-analysis Claude manifest
[^readme]: README plugin list
