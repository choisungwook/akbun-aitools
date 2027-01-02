---
type: Validation Script
title: validate_plugins.py
description: "Checks the three manifest versions match and bump +1, SKILL.md frontmatter name, README list, tables and example gallery cells (one skill each, its own name, link and images, sorted by name), and the manual_draw list"
resource: ../../scripts/validate_plugins.py
tags: [check, ci]
generated: { by: claude-code/claude-opus-5-6, at: 2027-01-02T00:00:00Z }
stale_after: 2027-05-13T00:00:00Z
sources:
  - id: script
    resource: ../../scripts/validate_plugins.py
    title: validate_plugins.py
    last_modified: 2026-12-10T12:00:00Z
  - id: workflow
    resource: ../../.github/workflows/check.yml
    title: check.yml
    last_modified: 2026-12-10T12:00:00Z
---

Checks the three manifest versions match and bump +1, SKILL.md frontmatter name, README list, tables and example gallery cells (one skill each, its own name, link and images, sorted by name), and the manual_draw list.[^script]

## Run

Run the same check locally:

```bash
uv run --python 3.12 scripts/validate_plugins.py --base origin/main
```

## Self-test and CI

- Self-test: [test_validate_plugins.py](../../scripts/test_validate_plugins.py)
- CI: check.yml runs it through `scripts/check.sh` on every PR and every push to main.[^workflow] Shared types and manifest/frontmatter reading live in `scripts/repo_model.py`.

[^script]: validate_plugins.py
[^workflow]: check.yml
