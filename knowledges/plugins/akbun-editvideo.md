---
type: Claude Code Plugin
title: akbun-editvideo
description: "Video editing skills for DaVinci Resolve — explainer scenes and deck motion, sound design and YouTube publishing, subtitles and chapter markers, narration cleanup and vertical YouTube Shorts"
resource: ../../plugins/akbun-editvideo/
tags: [plugin]
generated: { by: claude-code, at: 2027-01-02T00:00:00Z }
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

Video editing skills for DaVinci Resolve — explainer scenes and deck motion, sound design and YouTube publishing, subtitles and chapter markers, narration cleanup and vertical YouTube Shorts[^readme]

## Where

- Skills: [plugins/akbun-editvideo/skills/](../../plugins/akbun-editvideo/skills/)
- Three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`), same `version`[^manifest]. Rules: [plugin-versioning](../policies/plugin-versioning.md)
- Skill list and when to use each: README `## plugin 목록` → `### akbun-editvideo` table (source of truth)[^readme]
- Deck motion: `akbun-edit-deck-motion` adds only motion and timing to a design source render folder (ADR 0010 contract); interpolation lives only in its `scripts/motion.js`, timing only in `scripts/motion.py`
- Explainer design input: `akbun-davinciresolve-explainer` keeps only its own palettes (night, apple-orchard, fiery-ocean) and `gouache`; other designs come in as an external design file (`theme.design`), e.g. built from akbun-presentation tokens by `scene.py design-from-tokens`. `load_spec` rejects unknown layer names, missing files, text wider than its box or card, and tags on code cards before drawing; built-in palettes: `MARK` (code-line mark, tag underline) must keep 3:1 contrast on `CODE_BG` and `TAG_BG`
- Horong: `akbun-video-design-horong` is the hand-drawn explainer design system. Values live only in its `references/tokens.json`, rules in `references/rules.jsonl`; `horong.py --selftest` fails when a color breaks the contrast, glare or color-blind limits. Placing scenes on a Resolve timeline and refitting them to a recording is in its `references/timeline.md`.
- Narration cleanup edits the timeline that holds the recording and keeps one copy from before. It records the final cuts after restoring speech at the boundaries; recordings with digital silence get room noise 48 dB below the loud parts for analysis only, otherwise no breath is found.
- Sound design uses `references/rules.json` for mix targets. `scripts/sound_mix.py` renders stems and a master. Music under continuous speech uses the `bed` role. Change a single role's gain on a timeline copy. Post-edit review distinguishes source recordings, stems and the final render.
- [YouTube publishing](../../plugins/akbun-editvideo/skills/akbun-davinciresolve-publish-youtube/SKILL.md) checks the exact queue delta and active project/timeline IDs, disables direct upload immediately after enqueueing, starts only the recorded job, keeps chapter timestamps separate from on-screen titles and records the render job and resulting video ID in `upload.md`. [Studio edits](akbun-youtube.md) reuse that video.
- Resolve scripting calls return False/None instead of raising: scripts check `SaveProject`, `SetSetting` and `ImportMedia` results and report failure. `Timeline.AddMarker` counts from the timeline start, `MarkIn`/`MarkOut`/`recordFrame` are absolute, clipInfo `endFrame` is exclusive
- Manual and glossary: [docs/manual_editvideo.md](../../docs/manual_editvideo.md), [docs/terms_editvideo.md](../../docs/terms_editvideo.md)
- Extra check: [validate-editvideo](../checks/validate-editvideo.md)
- Not here on purpose: single-look scene styles (paper collage, newspaper, document flip, window-card tours, quote cards, motion stamps, terminal typing, year credits), and project setup, saturation and editing style are asked for in words through the DaVinci Resolve MCP (examples in the manual). A skill stays only where it carries checks or limits a request would not mention.
- Shorts come as candidates (one continuous stretch) or a summary (re-edited). Both keep the wide picture between black bars unless filling the screen is asked for.
- Decisions: [0006](../decisions/0006-travel-vlog-orchestrator-is-color-workflow.md) (deprecated: the travel vlog workflow and its sub-skills were removed)

[^manifest]: akbun-editvideo Claude manifest
[^readme]: README plugin list
