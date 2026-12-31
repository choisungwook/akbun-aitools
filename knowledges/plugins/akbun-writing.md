---
type: Claude Code Plugin
title: akbun-writing
description: "Writing, review, and blog support skills by akbun"
resource: ../../plugins/akbun-writing/
tags: [plugin]
generated: { by: codex, at: 2026-12-31T02:38:44Z }
stale_after: 2027-02-13T00:00:00Z
sources:
  - id: manifest
    resource: ../../plugins/akbun-writing/.claude-plugin/plugin.json
    title: akbun-writing Claude manifest
    last_modified: 2026-12-31T00:38:30Z
  - id: readme
    resource: ../../README.md
    title: README plugin list
    last_modified: 2026-12-31T00:38:30Z
---

Writing, review, and blog support skills by akbun[^manifest]

[Magazine layout](../../plugins/akbun-writing/skills/akbun-writing-magazine/SKILL.md) arranges existing copy and media using a JSON catalog of unbranded layouts, generated sample photos and original copy with an offline HTML preview. It also turns saved articles and feeds into a private issue with four news layouts, a source index and claim-level verification records.

## Where

- Skills: [plugins/akbun-writing/skills/](../../plugins/akbun-writing/skills/)
- Three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`), same `version`. Rules: [plugin-versioning](../policies/plugin-versioning.md)
- Skill list and when to use each: README `## plugin 목록` → `### akbun-writing` table (source of truth)[^readme]
- Decisions: [0004](../decisions/0004-md-to-notion-cli-first.md)

[^manifest]: akbun-writing Claude manifest
[^readme]: README plugin list
