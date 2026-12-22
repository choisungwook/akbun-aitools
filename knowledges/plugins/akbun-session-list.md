---
type: Claude Code Plugin
title: akbun-session-list
description: "Claude Code mod — lists this project's sessions in a pane with a right-click menu to open, rename, copy or delete a session and to split or detach panels in herdr and tmux"
resource: ../../mods/akbun-session-list/
tags: [plugin, mod]
generated: { by: claude-code, at: 2026-12-22T02:43:51Z }
stale_after: 2027-03-22T00:00:00Z
sources:
  - id: manifest
    resource: ../../mods/akbun-session-list/.claude-plugin/plugin.json
    title: akbun-session-list Claude manifest
    last_modified: 2026-12-22T02:43:51Z
  - id: readme
    resource: ../../mods/akbun-session-list/README.md
    title: akbun-session-list README
    last_modified: 2026-12-22T02:43:51Z
---

Claude Code mod (hooks module, not skills) that shows the project's saved sessions in a `Sessions` pane and manages them from a menu, like the desktop app's session list[^manifest]

## Where

- Hooks module: [mods/akbun-session-list/hooks/register.tsx](../../mods/akbun-session-list/hooks/register.tsx); session files and titles in `hooks/sessions.ts`, herdr/tmux commands in `hooks/mux.ts`, the terminal list in the surface module `hooks/rows.tsx`. Menu, shortcuts and limits in its README[^readme]
- The mod API has no call that lists sessions, so the mod lists `*.jsonl` beside the running session's transcript (`$.session.info().transcriptPath`) and reads each file's last 64 KiB for `custom-title`, `ai-title` and `last-prompt` records.
- Right-click exists only inside a `Client` surface module on the terminal (`onPointer`, `button: "right"`); the engine's `ContextMenu` component covers transcript rows on desktop, not pane rows. On other surfaces a press on the row opens the same menu.
- Resume in place is `$.session.load({ id })`. A split is `herdr pane split` then `herdr pane run`, or `tmux split-window`; detach is `herdr pane move --new-tab` or `tmux break-pane`. Outside both the resume command is copied instead.
- Rename is a label in `$.store` (the mod does not write transcripts); delete removes the `.jsonl` after a confirm and never the running session; open-in-place and delete refuse a session written in the last 2 minutes, since it may be running in another panel.
- The terminal list keeps the keys after a click, so it forwards single characters to the hooks module (`ui.message`), which runs the same action table the menu buttons use.
- herdr commands follow the herdr 0.9.5 CLI docs and were not run against herdr; the tmux forms were run on tmux.
- Lives under `mods/`, listed only in `.claude-plugin/marketplace.json`.
- Checks: `claude plugin validate` and `claude plugin test` on the folder.

[^manifest]: akbun-session-list Claude manifest
[^readme]: akbun-session-list README
