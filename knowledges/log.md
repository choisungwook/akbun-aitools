# Update log

One line per change: what changed, why, and what was rejected or left unverified. Behavior details live in each `SKILL.md`, not here. Entries up to 2026-12-23 were condensed on that day; the full text is in git (`git show 2c89c78:knowledges/log.md`).

## 2027-01-02

* **Deleted**: character-hana, character-byeol, title-nib, sena, template-cartoon and template-comedy from [akbun-draw](plugins/akbun-draw.md) at the user's request: unused for a long time and not worth a skill. The prompt parts and `composition.jsonl` of template-cartoon moved to akbun-draw-template-cartoon-maru (`scripts/prompt_parts.py`), because maru, dotori, wash, moss, crumb and animation-dami still import them; copying them into each skill was rejected (single source). 결정 없음: git에서 되살릴 수 있어 되돌리기 쉬움.
* **Deleted**: topic-finder, script-builder, review-script-yuja, review-script-podo, motion-plan and video-workflow from [akbun-contentcreator](plugins/akbun-contentcreator.md) at the user's request. publish-kit stays, so the plugin stays. 결정 없음: git에서 되살릴 수 있어 되돌리기 쉬움.
* **Changed**: README example galleries are tables again, one skill per cell with its name above its images, sorted by name ([readme-index](policies/readme-index.md)). The joined images with a caption line under each row made it hard to tell which name belonged to which image. `validate_plugins.py` checks that name and images in a cell match. 결정 없음: 문서 형식이라 되돌리기 쉬움.
* **Changed**: `akbun-mascot-whale` in [akbun-draw](plugins/akbun-draw.md) now has one round body with the tail fluke showing above the head, and two sheets in `references/` (turnaround in 8 directions, four expressions) decide the shape when words are unclear. The old tail stem behind the body was hard to draw consistently and had no defined side or back view. Rejected: keeping both shapes, because other skills need one mascot. 결정 없음: 그림과 설명만 바뀌어 git에서 되돌리기 쉬움.
* **Deleted**: `akbun-davinciresolve-explainer-dark-diagram` from [akbun-editvideo](plugins/akbun-editvideo.md). Its look competed with Horong and its rules (space kept for captions, question cards, a rebuilt timeline per recording) contradicted how videos are made now. The recording steps that still hold moved to Horong's `references/timeline.md`. Rejected: restyling it with Horong, because two skills would own one look. Not re-run in Resolve. 결정 없음: git에서 되살릴 수 있어 되돌리기 쉬움.
* **Changed**: video defaults in [akbun-editvideo](plugins/akbun-editvideo.md), [akbun-youtube](plugins/akbun-youtube.md) and [akbun-contentcreator](plugins/akbun-contentcreator.md). Captions use Pretendard without a background box and go to YouTube as SRT; recordings sit on A1 `레코딩` and are fixed in the timeline they were recorded in, with one copy from before; pauses are 0.1 s inside a sentence and 0.3 s at its end; `rules.json` gains `bed` for music under continuous speech. Shorts are no longer limited to 60 seconds. Channel name, channel and blog addresses were removed because this repository is public; older commits still hold them. `--keep` and `--max-pause` of narration_cleanup.py became `--pause` and `--sentence-end`; without sentence ends every pause keeps 0.3 s, because cutting a sentence end short is the worse mistake. 결정 없음: 기본값 변경이라 되돌리기 쉬움.
* **Created**: `akbun-video-design-horong` in [akbun-editvideo](plugins/akbun-editvideo.md): Horong, a named design system for hand-drawn explainer scenes (tokens JSON, rules JSONL, drawing parts, a color check). The parts refuse colors outside the tokens and text below the minimum size. Names that read on their own are drawn as words without boxes; `akbun-davinciresolve-explainer-dark-diagram` drops its checklist cards and icon label boxes for the same reason. Rejected: adding it as a palette to akbun-davinciresolve-explainer, because that style is built and scored on boxes. Known limit: CORAL next to PAPER and TEAL next to STONE look alike to color-blind viewers, so a mark is required. The dark-diagram change was not re-run in Resolve. 결정 없음: 새 skill이라 되돌리기 쉬움.
* **Created**: `akbun-youtube-shorts-guideline` in [akbun-youtube](plugins/akbun-youtube.md) 1.0.7: Shorts layout in `layout.json`, rules in `rules.jsonl`. Overlay positions were measured on one phone; Google's vertical ad safe zone is kept beside them as the stricter official range. Editing in Resolve stays in davinciresolve-youtube-shorts ([akbun-editvideo](plugins/akbun-editvideo.md)), whose title and caption positions now point to this layout instead of the black bars. The script structure stays in akbun-contentcreator-publish-kit. The skill omits `disable-model-invocation` because other skills follow it. Rejected: a checking script, because the AI can build the overlay from the JSON. 결정 없음: 새 skill 추가라 되돌리기 쉬움.

## 2026-12-31

* **Created**: `akbun-draw-stickman` in [akbun-draw](plugins/akbun-draw.md) 1.2.5: stick figures, short bubbles and a big title for thumbnails and covers, drawn as SVG from a spec. Rejected: an image-model prompt skill, because short Korean text and equal line width must come out the same every time, and a new text-width or PNG helper, because akbun-draw-codeblock already has both. It does not copy akbun-draw-chalkboard: [0008](decisions/0008-explainer-svg-reduced-to-chalkboard.md) covers explainer pictures whose SVG the model writes, while here the script draws from a spec, like akbun-draw-codeblock. 결정 없음: 새 skill 추가라 되돌리기 쉬움.
* **Deleted**: eight single-look scene skills from [akbun-editvideo](plugins/akbun-editvideo.md) at the user's request: motion-stamp, collage, docflip, newsprint, page-tour-lilac, quote-cards-lilac, terminal-typing, year-credits. `resolve_cards.py` and `fusion-cards.md` moved to akbun-draw-code-nari, which still uses them; deleting them with page-tour was rejected because it would break that skill. Not re-run in Resolve after the move. 결정 없음: git에서 되살릴 수 있어 되돌리기 쉬움.
* **Deleted**: akbun-davinciresolve-saturation, davinciresolve-style-project and akbun-davinciresolve-prepare from [akbun-editvideo](plugins/akbun-editvideo.md). Each is one sentence to the Resolve MCP; examples are in the manual and the video workflow keeps the setup values. Keeping them as thin skills was rejected: the text to maintain was longer than the request. 결정 없음: git에서 되살릴 수 있어 되돌리기 쉬움.
* **Updated**: davinciresolve-youtube-shorts gains the summary kind, black bars instead of Smart Reframe as the default, a low-resolution check render and a before/after comparison; make-subtitle and publish-youtube gain rules found in use. The Shorts text was not re-run in Resolve after editing. 결정 없음: 스킬 문구 변경이라 되돌리기 쉬움.

## 2026-12-24

* **Updated**: repo-only commands moved from `.claude/commands/*.md` to `.agents/skills/<name>/SKILL.md` so Claude Code, Codex and Antigravity call the same skill; `.claude/skills` and `.codex/skills` are symlinks to it. `sample_palette.py` moved from `.claude/scripts/` into its skill and now runs with `--no-project`. Rule: [plugin versioning](policies/plugin-versioning.md). `.agent/` (singular) was rejected: Codex does not read it. 결정 없음: 파일 이동과 symlink라 되돌리기 쉬움.
* **Updated**: the push and commit hooks check the checkout named by the hook input's `cwd`, not always `CLAUDE_PROJECT_DIR`, which stays on the original checkout after a session enters a worktree ([verification](policies/verification.md)). Codex and Antigravity `cwd` follows their docs and was not observed live. Known gap: from a clean worktree, `git -C <original> push` now checks the worktree, not the original. 결정 없음: hook 몇 줄이라 되돌리기 쉬움.

## 2026-12-23

* **Updated**: knowledges consolidated (dreaming): this log condensed, [akbun-youtube](plugins/akbun-youtube.md) storyboard design reduced to a link plus what the skill docs lack, stale plugin descriptions and the plugin index corrected. 결정 없음: 요약·중복 제거이고 원문은 git에 남아 되돌리기 쉬움.
* **Updated**: [akbun-presentation](plugins/akbun-presentation.md) 1.3.3 runs `deck.py` with `uv run --no-project` so it no longer deletes the user's `.venv`. akbun-youtube, akbun-draw-architecture and akbun-agent-ops were checked and need no change (inline metadata runs isolated).
* **Updated**: [akbun-draw](plugins/akbun-draw.md) 1.2.3 and [akbun-editvideo](plugins/akbun-editvideo.md) 1.4.4: every drawing and Resolve skill run on a new request, then contradicting prompts, wrong checks, unbounded regeneration, ignored Resolve return values and `.venv` deletion fixed. Resolve was not installed: those parts were checked only statically and against a mock.

## 2026-12-22

* **Created**: [akbun-session-list](plugins/akbun-session-list.md) mod 0.1.0. herdr commands follow the 0.9.5 docs and were not run against herdr.

## 2026-12-20

* **Created**: akbun-analysis-review-cognitive-load (akbun-analysis 1.2.14). Rules are JSONL; measuring code is written per run, not kept.
* **Updated**: [akbun-editvideo](plugins/akbun-editvideo.md) isolates a single confirmed YouTube job and resets direct upload before rendering; collage keeps the source perspective and retimes recording drafts. [akbun-youtube](plugins/akbun-youtube.md) reuses the uploaded video ID and separates Studio verification from upload completion.
* **Created**: akbun-writing-manual-reference (akbun-writing 1.1.1), then moved from a casual senior-colleague voice to true reference-manual style with `check_manual_style.py` (1.1.2).
* **Created**: akbun-edit-year-credits. Text+ line metrics were measured in Resolve 21.2; the font check `missing_font` lives in akbun-davinciresolve-make-subtitle `textplus.py` and is shared.

## 2026-12-13

* **Updated**: akbun-edit-hanji renamed to akbun-edit-collage, now SVG cutouts timed to narration. Both older renderers (`hanji.py`, `collage.py`) stay for existing scene files.

## 2026-12-12

* **Created**: akbun-clear-workfiles (akbun-agent-ops 1.1.1). Deletion is permanent because the Trash frees no space.
* **Created**: akbun-drawio-aws (akbun-draw-architecture 1.1.2). Decision: [0014](decisions/0014-drawio-aws-layout-spec-and-renderer.md).
* **Updated**: akbun-draw-diagram-haru adds the `zones` layout, `table` shape, `role` and `muted` (akbun-draw 1.2.2). Accent-colored focus paths in the reference images were left out per [0009](decisions/0009-diagram-haru-spec-assembled-prompt-and-color-roles.md).

## 2026-12-10

* **Created**: verification ladder behind `scripts/check.sh`; CI moved to `check.yml`. On first run it found invalid YAML frontmatter hidden by a regex fallback, missing PEP 723 dependencies and dead code. Decision: [0013](decisions/0013-verification-ladder-single-check-entry.md).
* **Updated**: check.yml installs `ffmpeg`; the GitHub runner has none and the video selftests failed without it.
* **Created**: akbun-edit-terminal-typing (akbun-editvideo 1.3.19), ported from a Swift text renderer to Pillow; the selftest uses Pillow's default font offline, so it stays in the fast check.
* **Created**: akbun-edit-sound-design (akbun-editvideo 1.3.17). Layers are placed by timestamp plus async resampling because `adelay` misplaced 96 kHz sources in ffmpeg 9.
* **Updated**: akbun-edit-hanji adds cursor, count and pulse motions and a per-scene layout check (akbun-editvideo 1.3.18, akbun-contentcreator 1.0.3). Rejected by the user after comparison: dark charcoal, grid, blueprint and document backgrounds.

## 2026-12-08

* **Created**: akbun-draw-codeblock (akbun-draw 1.1.19); the architecture panel, highlight and pointer were then made optional. Rejected by the user: dark-simple and Paper pencil panel styles.
* **Updated**: akbun-draw-diagram-haru draws SVG by default with `haru_svg.py`; the image-generation prompt stays as the on-request path.
* **Updated**: akbun-writing-humanize replaced with the deleted akbun-writing-advisor-naturalize: it fixes grammar and AI-sounding wording in the author's own voice instead of rewriting in a sample's style (akbun-writing 1.1.0).

## 2026-12-07

* **Created**: akbun-edit-hanji (now akbun-edit-collage), akbun-edit-docflip and akbun-edit-newsprint (akbun-editvideo 1.3.15). hanji was written from scratch: the public collage packs read for it carry no license, so no code or text was copied.
* **Deleted**: akbun-contentcreator-motion-style merged into akbun-contentcreator-motion-plan (akbun-contentcreator 1.0.2); the fixed Lemo-Opuscar style table is gone until the style is discussed.
* **Created**: akbun-get-favorites (akbun-learning 1.2.6).
* **Created**: akbun-youtube-set-languages-with-cdp (akbun-youtube 1.0.4), a second way to run the akbun-youtube-translate-title-description workflow.
* **Updated**: README gets a table of contents, `<details>` reinstall panels and borderless example galleries instead of tables; validate_plugins.py checks the galleries.
* **Created**: akbun-drawio-elb-asg and akbun-drawio-db (akbun-draw-architecture 1.1.0). They load the akbun-drawio-vpc generator through extension points instead of copying it.
* **Updated**: akbun-drawio-aws-vpc renamed to akbun-drawio-vpc; a generator replaces hand-written coordinates and also draws services outside the VPC.

## 2026-12-06

* **Updated**: akbun-message-queue 0.1.1 clears the prompt box after queuing, since the engine puts a dropped prompt back.
* **Created**: akbun-contentcreator-review-script-podo, akbun-contentcreator-review-script-yuja, akbun-contentcreator-motion-plan, akbun-contentcreator-video-workflow and akbun-contentcreator-motion-style (akbun-contentcreator 1.0.1). Opuscar styles were referenced by name only (CC BY-NC 4.0, no docs copied).
* **Created**: akbun-davinciresolve-prepare, akbun-video-postedit and akbun-davinciresolve-publish-youtube (akbun-editvideo 1.3.12 to 1.3.14). Resolve uploads a new video instead of replacing the old one, so a re-upload is confirmed before rendering.
* **Updated**: akbun-davinciresolve-narration-cleanup gains a timeline cut mode; on a real 20 s take it matched hand cuts within 2 frames.
* **Updated**: akbun-davinciresolve-make-caption renamed to akbun-davinciresolve-make-subtitle; captions are one line because two-line captions read as noise (akbun-editvideo 1.3.11).
* **Deleted**: 16 akbun-editvideo skills: the travel vlog workflow with its sub-skills, and akbun-vlog-shotsketch. `exposure_scope.py` moved into akbun-davinciresolve-saturation. Decision [0006](decisions/0006-travel-vlog-orchestrator-is-color-workflow.md) deprecated.
* **Updated**: akbun-edit-quote-cards-lilac scenes can carry a fixed one-line source credit.

## 2026-12-03

* **Updated**: akbun-draw-diagram-haru lettering changed from uneven hand-lettering to even printed strokes (akbun-draw 1.1.18).

## 2026-12-01

* **Created**: akbun-draw-crumb (akbun-draw 1.1.17).

## 2026-11-30

* **Created**: akbun-draw-recap-nuri (akbun-draw 1.1.16), tested with two models.

## 2026-11-29

* **Updated**: akbun-presentation 1.3.0 becomes the design source. Decision: [0010](decisions/0010-presentation-is-design-source.md).
* **Updated**: akbun-davinciresolve-explainer drops its own `akbun` palette and shapes, which had drifted from akbun-presentation, and takes an external design file (akbun-editvideo 1.3.8).
* **Created**: akbun-edit-deck-motion adds only motion and timing to the exported render folder (akbun-editvideo 1.3.7).
* **Updated**: single source per role, with a commit hook. Decision: [0012](decisions/0012-single-source-checked-by-ai-hook.md).
* **Updated**: decision records merged into `knowledges/decisions/`. Decision: [0011](decisions/0011-decisions-live-in-knowledges.md).
* **Created**: [akbun-message-queue](plugins/akbun-message-queue.md) mod 0.1.0.

## 2026-11-26

* **Created**: [akbun-thinking](plugins/akbun-thinking.md) plugin 1.0.0.

## 2026-11-25

* **Updated**: bundle upgraded from OKF v0.2 to v0.3.

## 2026-11-24

* **Updated**: akbun-draw shares composition rules across the cartoon-style prompts, akbun-draw-camera becomes the only source of camera values and the agent akbun-draw-review-loupe is added (1.1.15).

## 2026-11-23

* **Created**: akbun-draw-folk (akbun-draw 1.1.14).

## 2026-11-22

* **Updated**: akbun-reflect rewritten as one short pass usable in any project; the three reviewers and synthesizer were removed (akbun-agent-ops 1.1.0).
* **Created**: akbun-agentops-cleancomment, renamed the same day to akbun-agentops-prune-comments (akbun-agent-ops 1.0.5).
* **Created**: akbun-draw-mermaid-database-garam (akbun-draw 1.1.13).
* **Updated**: akbun-draw-diagram-haru picks its layout from the relation, adds `sequence` and uses ink lines with shade chips only when comparing. Decision: [0009](decisions/0009-diagram-haru-spec-assembled-prompt-and-color-roles.md).
* **Updated**: the push hook also requires a decision or `결정 없음: <reason>` and runs from Claude Code, Codex and Antigravity. Superseded ADR 0007 deleted.

## 2026-11-21

* **Updated**: AGENTS.md requires workflow commands to run locally before a PR and all checks green before merge, including failures already on main.
* **Updated**: akbun-draw-diagram-haru moves layout routing into `layouts.jsonl` and adds `stack` and `blocked` (akbun-draw 1.1.8).

## 2026-11-18

* **Created**: [akbun-session-meter](plugins/akbun-session-meter.md) mod.

## 2026-11-16

* **Updated**: akbun-draw-diagram-haru arrows are straight by default (akbun-draw 1.1.6).

## 2026-11-15

* **Created**: akbun-youtube-storyboard-dami (akbun-youtube 1.0.2) and akbun-youtube-storyboard-dami-detail (1.0.3).
* **Updated**: knowledges must be updated before push or PR; `.claude/hooks/check-knowledges-before-push.sh` added.

## 2026-11-14

* **Created**: akbun-draw-gaon (akbun-draw 1.0.56).

## 2026-11-13

* **Created**: this bundle, filled from the codebase.
* **Updated**: the tracking-Issue step was removed from the PR flow.
