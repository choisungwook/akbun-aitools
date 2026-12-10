---
type: Validation Script
title: validate_editvideo.py
description: "Checks akbun-editvideo frontmatter, manual, glossary, links, and defaultPrompt consistency (manifest versions are checked by validate_plugins.py)"
resource: ../../scripts/validate_editvideo.py
tags: [check, ci]
generated: { by: claude-code, at: 2026-12-10T12:00:00Z }
stale_after: 2027-05-13T00:00:00Z
sources:
  - id: script
    resource: ../../scripts/validate_editvideo.py
    title: validate_editvideo.py
    last_modified: 2026-12-10T12:00:00Z
  - id: workflow
    resource: ../../.github/workflows/check.yml
    title: check.yml
    last_modified: 2026-12-10T12:00:00Z
---

Checks akbun-editvideo frontmatter, manual, glossary, links and defaultPrompt consistency.[^script]

## Run

Run the same check locally:

```bash
uv run --python 3.12 scripts/validate_editvideo.py
```

## Self-test and CI

- Self-test: [test_validate_editvideo.py](../../scripts/test_validate_editvideo.py)
- CI: check.yml runs it through `scripts/check.sh` on every PR and every push to main.[^workflow] Shared types and manifest/frontmatter reading live in `scripts/repo_model.py`.

[^script]: validate_editvideo.py
[^workflow]: check.yml
