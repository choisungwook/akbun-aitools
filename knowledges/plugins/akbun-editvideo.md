---
type: Claude Code Plugin
title: akbun-editvideo
description: "Video editing skills for DaVinci Resolve — explainer and motion scenes (deck motion, page tours, quote cards, motion stamps, hanji paper-collage scenes, docflip official-doc page turns, newsprint official-doc newspaper clippings with match cuts, terminal-typing command scenes), subtitles and chapter markers, narration cleanup, saturation top-up on a labeled SAT node, project style guide and vertical YouTube Shorts"
resource: ../../plugins/akbun-editvideo/
tags: [plugin]
generated: { by: codex, at: 2026-12-16T12:30:00Z }
stale_after: 2027-02-13T00:00:00Z
sources:
  - id: manifest
    resource: ../../plugins/akbun-editvideo/.claude-plugin/plugin.json
    title: akbun-editvideo Claude manifest
    last_modified: 2026-11-13T14:10:15Z
  - id: readme
    resource: ../../README.md
    title: README plugin list
    last_modified: 2026-11-13T14:10:15Z
---

Video editing skills for DaVinci Resolve — explainer and motion scenes (deck motion, page tours, quote cards, motion stamps, hanji paper-collage scenes with per-scene layouts, switchable cursors, monospace number counters and pulse rings, docflip official-doc page turns, newsprint official-doc newspaper clippings with match cuts, terminal-typing command scenes), subtitles and chapter markers, narration cleanup, saturation top-up on a labeled SAT node, project style guide and vertical YouTube Shorts[^manifest]

## Where

- Skills: [plugins/akbun-editvideo/skills/](../../plugins/akbun-editvideo/skills/)
- [akbun-davinciresolve-explainer-garnet](../../plugins/akbun-editvideo/skills/akbun-davinciresolve-explainer-garnet/SKILL.md) — imports Garnet artwork and text metadata into a new Fusion timeline using the shared explainer conventions.
- Three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`), same `version`. Rules: [plugin-versioning](../policies/plugin-versioning.md)
- Skill list and when to use each: README `## plugin 목록` → `### akbun-editvideo` table (source of truth)[^readme]
- Deck motion: `akbun-edit-deck-motion` adds only motion and timing to a design source render folder (ADR 0010 contract); interpolation lives only in its `scripts/motion.js`, timing only in `scripts/motion.py`
- Explainer design input: `akbun-davinciresolve-explainer` keeps only its own palettes (night, apple-orchard, fiery-ocean) and `gouache`; other designs come in as an external design file (`theme.design`), e.g. built from akbun-presentation tokens by `scene.py design-from-tokens`
- Sound design: `akbun-edit-sound-design` keeps every number and role rule (levels, key rules, ducking depth, master target, tolerances) only in `references/rules.json`; `scripts/sound_mix.py` mixes plan.json layers into role stems and a -14 LUFS master, `scripts/resolve_place_stems.py` puts stems on named Resolve audio tracks
- Manual and glossary: [docs/manual_editvideo.md](../../docs/manual_editvideo.md), [docs/terms_editvideo.md](../../docs/terms_editvideo.md)
- Extra check: [validate-editvideo](../checks/validate-editvideo.md)
- Decisions: [0006](../decisions/0006-travel-vlog-orchestrator-is-color-workflow.md) (deprecated: the travel vlog workflow and its sub-skills were removed)

[^manifest]: akbun-editvideo Claude manifest
[^readme]: README plugin list
