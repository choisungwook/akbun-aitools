---
type: Claude Code Plugin
title: akbun-contentcreator
description: "Content creation skills for the faceless study channel 악분일상 — pick experiment-sized video topics, turn Obsidian study notes into problem→expectation→experiment→result scripts with 15-second hooks, interview the creator and critique a script against viewer expectation, plan motion-graphics scenes from a script with layered assets, prompts and transitions, render intent-first paper-collage scenes from a four-frame sketch, run the video workflow from script to edit and upload, and build the upload kit from a finished script: honest titles and thumbnail text, a Tistory post cross-linked with the video, and under-60-second Shorts"
resource: ../../plugins/akbun-contentcreator/
tags: [plugin]
generated: { by: claude-code/claude-opus-5-5, at: 2026-12-07T00:40:00Z }
stale_after: 2027-02-13T00:00:00Z
sources:
  - id: manifest
    resource: ../../plugins/akbun-contentcreator/.claude-plugin/plugin.json
    title: akbun-contentcreator Claude manifest
    last_modified: 2026-11-13T06:37:06Z
  - id: readme
    resource: ../../README.md
    title: README plugin list
    last_modified: 2026-11-13T14:10:15Z
---

Content creation skills for the faceless study channel 악분일상 — pick experiment-sized video topics, turn Obsidian study notes into problem→expectation→experiment→result scripts with 15-second hooks, interview the creator and critique a script against viewer expectation, plan motion-graphics scenes from a script with layered assets, prompts and transitions, run the video workflow from script to edit and upload, and build the upload kit from a finished script: honest titles and thumbnail text, a Tistory post cross-linked with the video, and under-60-second Shorts[^manifest]

## Where

- Skills: [plugins/akbun-contentcreator/skills/](../../plugins/akbun-contentcreator/skills/)
- Three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`), same `version`. Rules: [plugin-versioning](../policies/plugin-versioning.md)
- Skills: topic-finder, script-builder (note to script), review-script-podo (interview the user in rounds while showing the script, writing script.md and interview.md as it goes), review-script-yuja (write or critique a script by viewer expectation vs reality), motion-plan (split the script into scenes, pick motion vs recording, and write a scene table with subject and marker assets, their prompts and transitions under one user-set screen system), hanji (intent sentence, four-frame sketch approved before rendering, cutout prompts, Pillow renderer with halftone cutouts on grey paper, numeric intent and composition checks, akbun-storyboard export and pull, hierarchy-based sound-effect track, tinted subject-photo backdrops, gold-to-ink and odometer text animations), docflip (capture official doc pages, stack them as printed sheets on a desk, turn each from the corner on the script's cue at 8 fps stop motion and draw red hand marks on the quoted sentence, with numeric cue and hold checks and a 2x2 sketch before rendering), video-workflow (run review, scene plan and Resolve project prepare in order, then narration cleanup, subtitles and pre-upload review after the user edits; YouTube upload is a separate stage), publish-kit
- Skill list and when to use each: README `## plugin 목록` → `### akbun-contentcreator` table (source of truth)[^readme]

[^manifest]: akbun-contentcreator Claude manifest
[^readme]: README plugin list
