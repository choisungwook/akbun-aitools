---
type: Architecture Decision Record
title: "0010 akbun-presentation is the design source; video tools meet it only through the render folder"
description: "tokens.json holds every design value, deck.json holds the deck with stable element ids and cumulative steps, render.html is the only renderer, and the exported render folder is the contract with video tools"
resource: ../../docs/adr/0010-presentation-is-design-source-with-render-folder-contract.md
tags: [decision]
generated: { by: claude-code/claude-opus-5-5, at: 2026-11-29T16:00:00Z }
sources:
  - id: adr
    resource: ../../docs/adr/0010-presentation-is-design-source-with-render-folder-contract.md
    title: ADR 0010
    last_modified: 2026-11-29T16:00:00Z
---

Scope: akbun-presentation / akbun-presentation; video tools (akbun-editvideo and a video export app outside this repo)

## Decision

All design values (colors, fonts, sizes, fixed positions, stroke widths, per-role shapes) live only in `references/tokens.json`; SKILL.md keeps judgment rules and reasons. A deck is one `deck.json` of `box`/`text`/`arrow`/`marker`/`cross` elements with stable ids, and step slides are cumulative `show`/`hide`/`set`. `scripts/render.html` is the only renderer; `deck.py pptx` maps the same spec to pptx shapes. Video tools read only the folder `deck.py export` writes and interpolate same-id elements between steps through `stateAt`/`drawState`, keeping no design values of their own. Renders use the OFL font Pretendard, pptx uses Gmarket Sans. Numeric rules are checked by render.html's check mode.[^adr]

## Rejected

Design inside a new video skill (two sources again), video tools importing presentation scripts by path (both plugins required, versions drift), pptx as the source converted to images (no interpolation, depends on a renderer program), Remotion (React build, company-size license).[^adr]

[^adr]: ADR 0010
