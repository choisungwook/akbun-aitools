---
type: Claude Code Plugin
title: akbun-youtube
description: "YouTube skills written as YAML for people and AI — a channel settings sheet that follows official YouTube documentation, Codex computer-use skills that set an uploaded video's metadata and register AI-translated titles and descriptions (English, Japanese, French, Simplified Chinese), analysis of your own videos' metrics and style, and a storyboard (editable pptx) and script from an idea or quote"
resource: ../../plugins/akbun-youtube/
tags: [plugin]
generated: { by: claude-code, at: 2027-01-02T00:00:00Z }
stale_after: 2027-02-13T00:00:00Z
sources:
  - id: manifest
    resource: ../../plugins/akbun-youtube/.claude-plugin/plugin.json
    title: akbun-youtube Claude manifest
    last_modified: 2026-12-20T06:28:29Z
  - id: readme
    resource: ../../README.md
    title: README plugin list
    last_modified: 2026-11-15T05:20:00Z
  - id: dami-decisions
    resource: ../../plugins/akbun-youtube/skills/akbun-youtube-storyboard-dami/references/decisions.md
    title: akbun-youtube-storyboard-dami design decisions
    last_modified: 2026-11-15T05:20:00Z
  - id: dami-detail
    resource: ../../plugins/akbun-youtube/skills/akbun-youtube-storyboard-dami-detail/references/detail.md
    title: akbun-youtube-storyboard-dami-detail keys, checks and design decisions
    last_modified: 2026-11-15T05:20:00Z
---

YouTube skills written as YAML for people and AI — a channel settings sheet that follows official YouTube documentation, Codex computer-use skills that set an uploaded video's metadata and register AI-translated titles and descriptions (English, Japanese, French, Simplified Chinese), analysis of your own videos' metrics and style, and a storyboard (editable pptx) and script from an idea or quote[^manifest]

## Where

- Skills: [plugins/akbun-youtube/skills/](../../plugins/akbun-youtube/skills/)
- Three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`), same `version`. Rules: [plugin-versioning](../policies/plugin-versioning.md)
- Skill list and when to use each: README `## plugin 목록` → `### akbun-youtube` table (source of truth)[^readme]
- [Video metadata](../../plugins/akbun-youtube/skills/akbun-youtube-set-video-metadata/SKILL.md) uses Chrome CDP or Codex computer use. Check the channel and video ID from the upload record, preserve visibility and verify only requested edits. Monetization requires an explicit request for that video. The description template accepts omitted equipment, and translations preserve the sections present in the original.
- [Shorts guideline](../../plugins/akbun-youtube/skills/akbun-youtube-shorts-guideline/SKILL.md) is the source for Shorts layout values and rules. Change the JSON files, not the prose.

## akbun-youtube-storyboard-dami design

Design reasons live in the skills: summary mode in `references/decisions.md`[^dami-decisions] and `references/philosophy.md` (read first, edited before any rule changes), detail mode at the end of `references/detail.md`[^dami-detail]. Only what those files do not say is kept here:

- Principles 1–3 in `philosophy.md`, the `SKILL.md`-only-routes layout, the unlimited timeline length (only the overview is held to one slide) and overwriting `examples/` in place instead of keeping `before/` folders are the owner's explicit requests.
- Starting values, not measured: `answer_cut` 20% and the per-genre `hook_max` and `cut_dur`. Sketch style was tested with one image model only.
- `answer_cut` is the cut where the hook's promise is seen on screen, not where the idea is first explained; a fresh-context review flagged it as a judgment call.
- Trial finding: with the first cut attached as a style reference, its hands leaked into most other sketches, so the prompt copies only line weight and shading.

[^manifest]: akbun-youtube Claude manifest
[^dami-decisions]: akbun-youtube-storyboard-dami design decisions
[^readme]: README plugin list
[^dami-detail]: akbun-youtube-storyboard-dami-detail keys, checks and design decisions
