---
type: Policy
title: Plugin versioning
description: "Changing a skill or agent under plugins/ bumps that plugin's version once, from origin/main"
tags: [policy]
generated: { by: claude-code/claude-opus-5-6, at: 2026-12-24T00:00:00Z }
stale_after: 2027-05-13T00:00:00Z
sources:
  - id: agents
    resource: ../../AGENTS.md
    title: AGENTS.md
    last_modified: 2026-12-24T00:00:00Z
  - id: deploy
    resource: ../../docs/guide_deploy_plugins.md
    title: Plugin deploy guide
    last_modified: 2026-11-08T01:23:16Z
---

Changing a skill or agent under plugins/ bumps that plugin's version once, from origin/main.

## Rules

- The three manifest `version` values are always equal; `uv run --locked scripts/bump_version.py` bumps the changed plugins once from the base.[^agents]
- Patch +1 by default; minor +1 when behavior changes a lot or breaks compatibility.
- Bump once per PR from the origin/main value, no matter how many edits.
- A new skill adds one example line to the manifest's `interface.defaultPrompt`.
- Repo-only skills (`repo-` prefix) are not plugins and have no version: they live in `.agents/skills/<name>/`, which `.claude/skills` and `.codex/skills` symlink to. `scripts/test_contracts.py` checks the links and that Claude and Codex agree on manual-only invocation.[^agents]
- Deploy steps: the deploy guide.[^deploy]
- Checked by [validate-plugins](../checks/validate-plugins.md).

[^agents]: AGENTS.md
[^deploy]: Plugin deploy guide
