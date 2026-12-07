---
type: Policy
title: README skill index
description: "Adding or removing a skill updates the README plugin table in the same change"
tags: [policy]
generated: { by: claude-code/claude-opus-5-5, at: 2026-12-07T11:47:10Z }
stale_after: 2027-05-13T00:00:00Z
sources:
  - id: agents
    resource: ../../AGENTS.md
    title: AGENTS.md
    last_modified: 2026-12-07T11:47:10Z
  - id: readme
    resource: ../../README.md
    title: README
    last_modified: 2026-12-07T11:47:10Z
---

Adding or removing a skill updates the README plugin table in the same change.

## Rules

- Tables live under README `## plugin 목록`.[^readme]
- Header is `| skill | 이럴 때 쓰세요 |`; each row describes the situation and ends with "때".[^agents]
- akbun-draw skills also update the situation table in docs/manual_draw.md.
- No plugin/skill counts in README.
- `### <plugin> 예시` sections are galleries, not tables: images linked to SKILL.md, `width="33.33%" align="top"`, three per line, then a `<sub>` line of skill names.[^agents]
- A table of contents of the `##` headers sits under the intro.[^agents]
- `## 재설치` per-tool commands sit in `<details>` folding panels.[^agents]
- Checked by [validate-plugins](../checks/validate-plugins.md).

[^agents]: AGENTS.md
[^readme]: README
