---
type: Claude Code Plugin
title: akbun-draw-architecture
description: "Architecture drawing skills by akbun — AWS VPC and AWS Reference Architecture style draw.io diagrams and flat boundary architecture SVGs"
resource: ../../plugins/akbun-draw-architecture/
tags: [plugin]
generated: { by: claude-code/claude-opus-5-5, at: 2026-12-12T05:47:17Z }
stale_after: 2027-02-13T00:00:00Z
sources:
  - id: manifest
    resource: ../../plugins/akbun-draw-architecture/.claude-plugin/plugin.json
    title: akbun-draw-architecture Claude manifest
    last_modified: 2026-11-08T01:23:16Z
  - id: readme
    resource: ../../README.md
    title: README plugin list
    last_modified: 2026-11-13T14:10:15Z
---

Architecture drawing skills by akbun — AWS VPC and AWS Reference Architecture style draw.io diagrams and flat boundary architecture SVGs[^manifest]

## Where

- Skills: [plugins/akbun-draw-architecture/skills/](../../plugins/akbun-draw-architecture/skills/)
- Three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`), same `version`. Rules: [plugin-versioning](../policies/plugin-versioning.md)
- Skill list and when to use each: README `## plugin 목록` → `### akbun-draw-architecture` table (source of truth)[^readme]
- Decisions: [0002](../decisions/0002-reference-image-is-not-pixel-target.md), [0014](../decisions/0014-drawio-aws-layout-spec-and-renderer.md)
- akbun-drawio-aws: the model writes a coordinate-free layout spec (`examples/*.yaml`), `scripts/render_drawio.py` places, routes and checks it; PNG export uses akbun-drawio-vpc's `export_drawio.sh`

[^manifest]: akbun-draw-architecture Claude manifest
[^readme]: README plugin list
