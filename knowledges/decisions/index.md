# Decisions

* [0002 Reference image is not a pixel target](0002-reference-image-is-not-pixel-target.md) - Reference images/videos are only a style source; done is judged by rule checks, not pixel similarity
* [0004 Notion sync prefers CLI, MCP as fallback](0004-md-to-notion-cli-first.md) - Use the Notion CLI first; MCP only for what the CLI cannot do
* [0005 YouTube output is a transcript-grounded script](0005-youtube-transcript-is-grounded.md) - Produce a chronological Markdown transcript, not a summary
* [0006 Travel vlog orchestrator is the color workflow skill](0006-travel-vlog-orchestrator-is-color-workflow.md) - akbun-davinciresolve-workflow owns the full order from cut to render
* [0008 Explainer SVG reduced to the chalkboard skill](0008-explainer-svg-reduced-to-chalkboard.md) - Replace the akbun-draw-explainer-svg router with the akbun-draw-chalkboard skill and delete the other tokens
* [0009 diagram-haru picks a layout from the relation; shade chips only for comparisons](0009-diagram-haru-spec-assembled-prompt-and-color-roles.md) - Spec-only model output assembled from jsonl; relation-first layout choice including sequence; work-folder shapes/palettes; ink lines and text, shade chips only when comparing
* [0010 akbun-presentation is the design source; video tools meet it only through the render folder](0010-presentation-is-design-source.md) - tokens.json holds design values, deck.json the deck with stable ids, render.html is the only renderer, the exported render folder is the contract
