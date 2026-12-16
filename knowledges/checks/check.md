---
type: Validation Script
title: check.sh
description: "Single entry that runs every repository check with pinned tools; fast set before push, full set for check code, hooks, mods and toolchain"
resource: ../../scripts/check.sh
tags: [check, ci]
generated: { by: codex, at: 2026-12-13T14:30:00Z }
stale_after: 2027-06-10T00:00:00Z
sources:
  - id: runner
    resource: ../../scripts/check.py
    title: check.py
    last_modified: 2026-12-13T14:30:00Z
  - id: workflow
    resource: ../../.github/workflows/check.yml
    title: check.yml
    last_modified: 2026-12-10T12:00:00Z
  - id: toolchain
    resource: ../../pyproject.toml
    title: pyproject.toml
    last_modified: 2026-12-10T12:00:00Z
---

Single entry that runs every repository check with pinned tools.[^runner]

## Run

Run the fast set, the full set, or chosen stages:

```bash
scripts/check.sh
scripts/check.sh --full
scripts/check.sh --only lint,tests
scripts/check.sh --list
```

## Stages

| Stage | Set | What it decides |
|---|---|---|
| lint, format, types, dead-code | fast | ruff, ruff format (scripts/ only), pyright strict (scripts/), vulture |
| boundaries | fast | `check_boundaries.py`: skill scripts import only stdlib, same-plugin modules and allowed packages declared in PEP 723 |
| ast-rules | fast | ast-grep rules in `scripts/lint-rules/` and their rule tests |
| shell | fast | shellcheck |
| plugins, editvideo | fast | validate_plugins.py, validate_editvideo.py |
| tests | fast | `scripts/test_*.py`: integration, property-based (hypothesis, derandomized), differential (two clean_vtt.py), contract (marketplaces, hooks, risk table), hook replay |
| selftests | fast | every skill script selftest that needs no network or home directory (video selftests need `ffmpeg` on PATH; CI installs it with apt) |
| proofs | fast | `prove_rules.py`: Z3 proves the version bump and risk prefix rules for all inputs |
| selftests-slow | full | `FULL_ONLY_SELFTESTS` includes slow tests and scripts that need Chrome or a font download. Both legacy renderers under `akbun-edit-collage` stay in this set after the rename. |
| mods | full | `claude plugin validate` and `claude plugin test` per mod, including the seeded simulation of akbun-message-queue |
| mutation | full | `mutation_test.py`: AST mutants of the check code must be killed at or above `MIN_SCORE` |

## Environment

- Tool versions are pinned in `pyproject.toml` and `uv.lock`.[^toolchain] The first run downloads from pypi.org and files.pythonhosted.org; later runs need no network.
- The fast set writes only inside the repository (`.venv`, `.cache/`, tool caches such as `.ruff_cache` and `.hypothesis`) and the temp directory, so it runs inside the Claude Code sandbox and in cloud sessions. `check.sh` moves the uv cache to `.cache/uv` when the home cache is not writable.
- Each run writes `.cache/check/last.jsonl` (stage, status, seconds, output tail).
- `--strict` (CI) counts a skipped stage as a failure; without it the last line reports how many stages were skipped. Exit codes of `check.sh`: 0 pass, 1 failure (including a failed tool install), 127 uv missing.
- CI: check.yml runs the fast set (version bump compared with the PR base through `CHECK_BASE`), the tests with slow selftests and mutation testing, and the mod tests as three jobs.[^workflow]

[^runner]: check.py
[^workflow]: check.yml
[^toolchain]: pyproject.toml
