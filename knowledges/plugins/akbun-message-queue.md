---
type: Claude Code Plugin
title: akbun-message-queue
description: "Claude Code mod — holds messages typed while Claude works in a queue above the prompt with clickable Send now, Edit and Cancel buttons"
resource: ../../mods/akbun-message-queue/
tags: [plugin, mod]
generated: { by: claude-code/claude-opus-5-5, at: 2026-12-06T10:48:24Z }
stale_after: 2027-02-28T00:00:00Z
sources:
  - id: manifest
    resource: ../../mods/akbun-message-queue/.claude-plugin/plugin.json
    title: akbun-message-queue Claude manifest
    last_modified: 2026-11-29T06:28:16Z
  - id: readme
    resource: ../../mods/akbun-message-queue/README.md
    title: akbun-message-queue README
    last_modified: 2026-11-29T06:28:16Z
---

Claude Code mod (hooks module, not skills) that keeps prompts typed mid-turn in its own queue above the prompt, with Send now, Edit and Cancel buttons, like the desktop app's queued messages[^manifest]

## Where

- Hooks module: [mods/akbun-message-queue/hooks/register.tsx](../../mods/akbun-message-queue/hooks/register.tsx). Install, behaviour and mouse notes in its README[^readme]
- The mod API has no call to read or edit Claude Code's own message queue, so the mod drops a mid-turn `composer` text prompt at `prompt.submit` (`{ drop }`), stores it in `$.state`, clears the prompt box once the engine puts the dropped text back (polled every 50 ms for up to 1 s, stopping if the box holds other text), and sends the first one with `$.prompt.submit` when the main turn ends without an abort. Send now is `$.turn.abort` then `$.prompt.submit`.
- Trade-off: queued prompts are sent after the turn instead of being folded into it between tool calls.
- Mouse clicks reach band buttons in the fullscreen terminal and the desktop/VS Code surfaces; elsewhere the band is reached with ctrl+x tab.
- Lives under `mods/` like akbun-session-meter, listed only in `.claude-plugin/marketplace.json`.
- Checks: `claude plugin validate` and `claude plugin test` on the folder.

[^manifest]: akbun-message-queue Claude manifest
[^readme]: akbun-message-queue README
