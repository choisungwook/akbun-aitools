---
type: Claude Code Plugin
title: akbun-editvideo
description: "Video editing skills for DaVinci Resolve — explainer and motion scenes (deck motion, page tours, quote cards, motion stamps, akbun-edit-collage narration-timed paper cuts with editable timelines by topic and separate audio, docflip official-doc page turns, newsprint official-doc newspaper clippings with match cuts, terminal-typing command scenes, year-credits recap with an ending-credits roll), subtitles and chapter markers, narration cleanup, saturation top-up on a labeled SAT node, project style guide and vertical YouTube Shorts"
resource: ../../plugins/akbun-editvideo/
tags: [plugin]
generated: { by: codex, at: "2026-12-20T11:37:40Z" }
stale_after: 2027-02-13T00:00:00Z
sources:
  - id: manifest
    resource: ../../plugins/akbun-editvideo/.claude-plugin/plugin.json
    title: akbun-editvideo Claude manifest
    last_modified: 2026-12-20T06:28:29Z
  - id: readme
    resource: ../../README.md
    title: README plugin list
    last_modified: 2026-12-13T05:54:00Z
---

Video editing skills for DaVinci Resolve — explainer and motion scenes (deck motion, page tours, quote cards, motion stamps, akbun-edit-collage narration-timed paper cuts with editable timelines by topic and separate audio, docflip official-doc page turns, newsprint official-doc newspaper clippings with match cuts, terminal-typing command scenes, year-credits recap with an ending-credits roll), subtitles and chapter markers, narration cleanup, saturation top-up on a labeled SAT node, project style guide and vertical YouTube Shorts[^manifest]

## Where

- Skills: [plugins/akbun-editvideo/skills/](../../plugins/akbun-editvideo/skills/)
- Three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`), same `version`. Rules: [plugin-versioning](../policies/plugin-versioning.md)
- Skill list and when to use each: README `## plugin 목록` → `### akbun-editvideo` table (source of truth)[^readme]
- Deck motion: `akbun-edit-deck-motion` adds only motion and timing to a design source render folder (ADR 0010 contract); interpolation lives only in its `scripts/motion.js`, timing only in `scripts/motion.py`
- Explainer design input: `akbun-davinciresolve-explainer` keeps only its own palettes (night, apple-orchard, fiery-ocean) and `gouache`; other designs come in as an external design file (`theme.design`), e.g. built from akbun-presentation tokens by `scene.py design-from-tokens`
- Collage edits preserve the author's perspective through recording drafts, narration-timed screen annotations and thumbnail stills. Narration cleanup records the final cuts after restoring speech at the boundaries.
- Sound design uses `references/rules.json` for mix targets. `scripts/sound_mix.py` renders stems and a master. Change a single role's gain on a timeline copy. Post-edit review distinguishes source recordings, stems and the final render.
- [YouTube publishing](../../plugins/akbun-editvideo/skills/akbun-davinciresolve-publish-youtube/SKILL.md) checks the exact queue delta and active project/timeline IDs, disables direct upload immediately after enqueueing, starts only the recorded job, keeps chapter timestamps separate from on-screen titles and records the render job and resulting video ID in `upload.md`. [Studio edits](akbun-youtube.md) reuse that video.
- Manual and glossary: [docs/manual_editvideo.md](../../docs/manual_editvideo.md), [docs/terms_editvideo.md](../../docs/terms_editvideo.md)
- Extra check: [validate-editvideo](../checks/validate-editvideo.md)
- Decisions: [0006](../decisions/0006-travel-vlog-orchestrator-is-color-workflow.md) (deprecated: the travel vlog workflow and its sub-skills were removed)

[^manifest]: akbun-editvideo Claude manifest
[^readme]: README plugin list
