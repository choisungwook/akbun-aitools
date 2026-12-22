---
type: Claude Code Plugin
title: akbun-presentation
description: "Technical presentation decks (pptx) and speaker scripts (md): fixed dark design plus paper-style light-sandwich and dark-step styles"
resource: ../../plugins/akbun-presentation/
tags: [plugin]
generated: { by: claude-code/claude-opus-5-6, at: 2026-12-23T00:00:00Z }
stale_after: 2027-02-13T00:00:00Z
sources:
  - id: manifest
    resource: ../../plugins/akbun-presentation/.claude-plugin/plugin.json
    title: akbun-presentation Claude manifest
    last_modified: 2026-11-13T13:19:20Z
  - id: readme
    resource: ../../README.md
    title: README plugin list
    last_modified: 2026-11-13T14:10:15Z
---

Technical presentation decks (pptx) and speaker scripts (md): fixed dark design plus paper-style light-sandwich and dark-step styles[^manifest]

## Where

- Skills: [plugins/akbun-presentation/skills/](../../plugins/akbun-presentation/skills/)
- Design source: `akbun-presentation` keeps every design value in `references/tokens.json`, decks in `deck.json`, and one renderer `scripts/render.html`; video tools read only the folder `deck.py export` writes. Decision: [0010](../decisions/0010-presentation-is-design-source.md)
- `deck.py` has no inline metadata and runs through `python -I`, so its command needs `uv run --no-project`; without it uv deletes and recreates the `.venv` of the user's project when its Python version differs
- Three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`), same `version`. Rules: [plugin-versioning](../policies/plugin-versioning.md)
- Skill list and when to use each: README `## plugin 목록` → `### akbun-presentation` table (source of truth)[^readme]

[^manifest]: akbun-presentation Claude manifest
[^readme]: README plugin list
