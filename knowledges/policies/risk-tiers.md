---
type: Policy
title: Risk tiers
description: "Changed paths set the PR risk tier; agents never merge high-tier PRs"
tags: [policy]
generated: { by: claude-code, at: 2026-12-10T12:00:00Z }
stale_after: 2027-05-13T00:00:00Z
sources:
  - id: agents
    resource: ../../AGENTS.md
    title: AGENTS.md
    last_modified: 2026-11-15T03:25:00Z
  - id: checker
    resource: ../../scripts/check_pr_body.py
    title: check_pr_body.py
    last_modified: 2026-11-13T16:00:00Z
---

Changed paths set the PR risk tier; agents never merge high-tier PRs.

## Rules

| Tier | Paths |
|---|---|
| low (낮음) | README.md, docs/, imgs/, other docs |
| medium (중간) | plugins/**, mods/** |
| high (높음) | .github/**, AGENTS.md, CLAUDE.md, scripts/**, .claude/**, .claude-plugin/**, .agents/**, .codex/**, pyproject.toml, uv.lock, sgconfig.yml |

Mixed PRs take the highest tier.[^agents] Paths not in the table (including knowledges/) fall through to low; `RiskTier.of_paths` in `scripts/repo_model.py` computes it, and `scripts/test_contracts.py` fails when the AGENTS.md table and the code disagree.[^checker]

[^agents]: AGENTS.md
[^checker]: check_pr_body.py
