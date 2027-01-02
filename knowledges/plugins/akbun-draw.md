---
type: Claude Code Plugin
title: akbun-draw
description: "Image drawing skills by akbun — image-generation prompts and editable SVGs in fixed akbun styles"
resource: ../../plugins/akbun-draw/
tags: [plugin]
generated: { by: claude-code/claude-opus-5-6, at: 2027-01-02T00:00:00Z }
stale_after: 2027-02-13T00:00:00Z
sources:
  - id: manifest
    resource: ../../plugins/akbun-draw/.claude-plugin/plugin.json
    title: akbun-draw Claude manifest
    last_modified: 2026-11-16T00:00:00Z
  - id: readme
    resource: ../../README.md
    title: README plugin list
    last_modified: 2026-11-13T14:10:15Z
---

Image drawing skills by akbun — image-generation prompts and editable SVGs in fixed akbun styles[^manifest]

## Where

- Skills: [plugins/akbun-draw/skills/](../../plugins/akbun-draw/skills/)
- Agent: [akbun-draw-review-loupe](../../plugins/akbun-draw/agents/akbun-draw-review-loupe.md) judges composition of result images against `akbun-draw-template-cartoon-maru/references/composition.jsonl`, which single-image styles (dotori, wash) also read through maru's `scripts/prompt_parts.py`
- Camera: [akbun-draw-camera](../../plugins/akbun-draw/skills/akbun-draw-camera/SKILL.md) owns camera values in `references/cameras.jsonl`; maru, dotori, wash and crumb load them through `scripts/camera_prompt.py`. `plain_ground` marks the values that never ask for a horizon or a place; the single-image styles without a background (dotori, wash, crumb) accept only those, and each maru shot lists the cameras it fits (`shots.jsonl` `cameras`)
- `akbun-draw-code-nari` owns the Fusion window-card builder `scripts/resolve_cards.py` and `references/fusion-cards.md`, moved from the deleted page-tour skill
- Three manifests (`.claude-plugin`, `.codex-plugin`, `.antigravity-plugin`), same `version`. Rules: [plugin-versioning](../policies/plugin-versioning.md)
- Skill list and when to use each: README `## plugin 목록` → `### akbun-draw` table (source of truth)[^readme]
- Choosing a draw skill: [docs/manual_draw.md](../../docs/manual_draw.md)
- `akbun-draw-diagram-haru`: the model writes only a spec; by default `haru_svg.py` scores it with `haru_prompt.py check` and draws a 16:9 SVG directly (layout rules per layout id, viewBox fitted to the drawing, PNG and text width via akbun-draw-codeblock), and only when the user asks for an image model does `haru_prompt.py` assemble the prompt from `references/*.jsonl`; layout routing lives in `layouts.jsonl` fields, so a layout is one jsonl line plus script support only for new fields. The workflow starts from the relation the reader must see and maps it to a layout (`row`/`column`/`columns` steps, `hub`, `layers`, `split`/`stack` comparison, `loop`, `sequence` for time-ordered messages with lifelines, `wait` gaps and `spans` brackets, `zones` for titled start/work/result areas on pale gray panels). A store whose pending rows are the point is a `table` shape (`cols`, `rows` with `live` rows in one ink outline and `done` rows gray); `role` puts a small gray line under a shape name and `muted` greys out a path not taken; the palette's two neutral grays (`muted`, `panel`) are bound to these roles, not picked. Missing shapes/palettes go in the work folder's `shapes.jsonl`/`palettes.jsonl` as new ids, merged at build/check. Lines, arrows and all text are ink; text is upright even-weight presentation-style lettering (Korean and English in the same even strokes), not hand-lettering; shade color is off by default and only appears as pale chips behind labels when the figure compares two or more roles or cases (`chip`, palette `pastel`, at least two chip colors). Arrows are straight; failures use `blocked`; `split` has titles and no divider; `stack` uses panel outlines and `same`. Rejected: accent arrows and `focus` yellow fills (text color drifted, color leaked onto shapes), faking sequences with `column`, half names in every label, hardcoded per-layout keys. Decision: [0009](../decisions/0009-diagram-haru-spec-assembled-prompt-and-color-roles.md).
- `akbun-draw-mermaid-database-garam`: outputs Mermaid code, not an image prompt, headed by the fixed `references/theme.md` frontmatter (beige rounded nodes, terracotta text, blue pill edge labels via `themeCSS`; GRANT SQL labels are wrapped in `<code>` and drawn as plain text above the arrow because Mermaid labels carry no edge id). Line style encodes state (solid = already granted/run, dotted = SQL still to verify) and results are never drawn so readers check them in the lab.
- `akbun-draw-folk`: like storybook-vintage, the model writes only a spec and `folk_prompt.py` assembles the prompt from `style.jsonl`/`palettes.jsonl`. Fixed style: thick impasto relief, even near-black outline around every shape and every repeated dab, flat frontal shapes with floors/tabletops as flat bands, one local color per shape, no people or text. Palette picked in order (sunset, night or lit windows → `dusk`, warm-dominant day → `terracotta`, else `cobalt`); canvas `16:9` or `3:4`.
- `akbun-draw-recap-nuri`: readable summary cards. Fixed: type scale and gaps as a share of the short side, shared edges, numbered sections, pale-fill emphasis. Varies per card: 4 color families (by topic) × 3 shape sets (by title length). Tables and icons only when the content needs them; style lines for unused parts are deleted from the prompt because leftover lines make image models draw those parts; shape-set phrases are fixed English pasted verbatim because Korean phrases in the English prompt got mixed or mistranslated
- `akbun-draw-crumb`: the model writes only a spec and `crumb_prompt.py` assembles the prompt from `style.jsonl`/`palettes.jsonl`/`canvases.jsonl`. Fixed style: crumbly crayon outline, dry pencil fill with paper flecks, eyes without whites; eyes, brows and mouth per character from `expressions.jsonl` chosen from the input, no cheek color or comic marks, zigzag ground scribble, plain white background. A user photo is only read for clothes, hair, species, markings, pose and held objects, never passed to the image tool.
- `akbun-draw-codeblock`: static SVG of a dark code block beside a white architecture panel with an olive highlight block and a green curved arrow from the key line to its node. The model writes only `spec.json`; `codeblock_svg.py` draws and checks it and gets code lines from akbun-draw-code-window-lilac `code_svg.py` (`night` theme) instead of a second code renderer.
- `akbun-draw-stickman`: static SVG/PNG of one to three cream stick figures with short bubbles and a big title on ink or a user photo. The model writes only `spec.json` (position, pose, mood, prop, lines); `stickman_svg.py` picks the largest text and figure scale without overlap, keeps the 16:9 duration-badge corner free, and rejects question marks. Text width and PNG come from akbun-draw-codeblock `codeblock_svg.py`. No image model is used.
- `akbun-mascot-whale`: the mascot spec other skills refer to. `references/turnaround.jpg` and `references/expressions.jpg` decide the shape; the body outline stays the same at every angle and only face, belly, fins and fluke move. Light backgrounds use the gray palette, dark ones the softer sheet colors
- Prompt builders must not contradict themselves: a sentence about a part the picture does not have (signs, chips, other panels, horizon) is added only when the spec has it, line breaks in lettering are sent as `line 1 "…", line 2 "…"` instead of a slash the model would draw, and colors named by the user win over the palette. Selftests compare the example `.txt` with a fresh build
- Result checks: look at one contact sheet first, open single images at full size for what the sheet is too small to judge, regenerate at most 3 times per image, change the spec after the same miss twice
- Skill commands use `uv run --no-project`, because plain `uv run --python 3.12` deletes and recreates the `.venv` of the user's project when its Python version differs (scripts with inline metadata run isolated and are not affected)
- Decisions: [0002](../decisions/0002-reference-image-is-not-pixel-target.md), [0008](../decisions/0008-explainer-svg-reduced-to-chalkboard.md)

[^manifest]: akbun-draw Claude manifest
[^readme]: README plugin list
