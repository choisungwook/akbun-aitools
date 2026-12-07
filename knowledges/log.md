# Update log

## 2026-12-07

* **Created**: akbun-get-favorites lists and adds YouTube channels/videos and tech blog posts akbun found impressive, kept one per line in `favorites.jsonl` (type, title, url as key, lang, tags, note, added); first entry @chi_studiojp; akbun-learning 1.2.6. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.
* **Updated**: README gets a table of contents of its `##` headers under the intro; AGENTS.md README rule says to keep it in step with `##` headers. 결정 없음: README 표시 형식 변경이고 되돌리기 쉬움.
* **Updated**: README `## 재설치` per-tool clean reinstall commands (Claude Code, Codex, Antigravity) moved into `<details>` folding panels; AGENTS.md README rule says so. 결정 없음: README 표시 형식 변경이고 되돌리기 쉬움.
* **Updated**: README `### <plugin> 예시` sections changed from `<table>` grids to a borderless gallery like lemomo-ai/lemo-opuscar: linked images `width="33.33%" align="top"` three per line, then a `<sub>` caption line naming those skills; AGENTS.md README rule rewritten to match, and validate_plugins.py `example_errors` now rejects `<table>` and images without a skill link or `width="33.33%"` in those sections (was: 1–3 cells per row). 결정 없음: README 표시 형식 변경이고 되돌리기 쉬움.

## 2026-12-06

* **Updated**: akbun-message-queue clears the prompt box after queuing a mid-turn message, since the engine puts a dropped prompt back in the box; it polls the box every 50 ms for up to 1 s and clears it only when it holds that text; akbun-message-queue 0.1.1. 결정 없음: 버그 수정이고 되돌리기 쉬움.
* **Created**: akbun-contentcreator-review-script-podo shows the script to the user and interviews in rounds over a decision tree (viewer and promise, first sentence, the one to three sentences after it, points, order, ending): each round asks every question that can be asked now with a recommended answer, and updates `01-script/script.md` and `01-script/interview.md` in the work folder right after each answer; the sentences after the first one are chosen from six methods by conditions judged only from the user's material (no method when none fits); video-workflow runs it before review-script-yuja in stage 1. 결정 없음: 기존 인터뷰 규칙을 차례 단위 인터뷰와 문서 기록으로 옮긴 새 skill 하나라 대안 비교가 없었다.
* **Created**: akbun-davinciresolve-prepare builds an empty DaVinci Resolve project before editing an explainer video: new project (stops if the name exists), 1920x1080, folder import, frame rate from the longest imported video (locked once a timeline exists, so set first), an empty timeline `<name>-v1` starting at 00:00:00:00 with five named video tracks (top one `SUBTITLE`, the name the subtitle tool looks up) and five named audio tracks, loudness meter target -14 LUFS, then save; `scripts/prepare_project.py` with `--dry-run` and `--selftest`; akbun-editvideo 1.3.14. 결정 없음: 기존 skill과 같은 스크립트 구조를 따른 새 skill 하나라 대안 비교가 없었다.
* **Created**: akbun-video-postedit reviews a hand-edited Resolve timeline before upload and reports a table (time, area, finding, suggestion, owning skill) without editing; breaths, pauses and fillers come from narration-cleanup `clean --fps`, subtitles and chapter markers from make-subtitle, and only habits with no owning skill keep values here (1 dB tolerance around the narration-cleanup loudness target, 3-frame tolerance against `frames`, 0.5 s subtitle sync, music clip volume -40 dB and its end position, cuts ending mid-word shown not fixed, on-screen secrets, timeline versions); akbun-editvideo 1.3.14. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.
* **Updated**: akbun-davinciresolve-narration-cleanup gains a timeline cut mode for hand-edited timelines: `clean --fps` reports kept source frame ranges (`frames`) that also cut out breaths left in kept air (a cut cannot mute) including breath onset and tail slivers, and list pieces under `--min-piece` 0.4 s as `short_frames` candidates for the user, with a `selftest`; clips (screen recordings stay linked when `mediaType` is omitted, `--fps` is the source clip FPS) are re-laid in a new timeline version, fillers are removed only after the user confirms transcript candidates, and loudness is matched with clip `AudioVolume`. On a real 20 s take the automatic frames matched hand cuts within 2 frames; akbun-editvideo 1.3.12. 결정 없음: 기존 skill에 옵션 추가이고 되돌리기 쉬움.
* **Created**: akbun-davinciresolve-publish-youtube: render and upload from the Resolve Deliver page (title, description with marker chapters, privacy, category via computer use; Chapters from Markers off; completion read from the render queue), and since Resolve uploads a new video instead of replacing the old one, a re-upload is confirmed before rendering; description sections follow akbun-youtube-plan-channel-settings `description_template`; akbun-editvideo 1.3.12. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.

* **Updated**: akbun-davinciresolve-make-caption renamed to akbun-davinciresolve-make-subtitle so the name reads as subtitles (old name listed in manual_editvideo.md); captions are one line (about 32 chars, two-line captions read as noise), keep the spoken tense instead of paraphrasing, and restore key words the transcript dropped; dialogue cues show 3 to 5 s and close gaps under 8 frames; subtitle track mode moves SRT items appended at the track end with `Timeline.MoveItems` (21.2.1), places the caption center 10 to 15% above the bottom (Y ≈ 134 at size 58, 1080p), drag-scrubs number fields that ignore typing, and retimes after a recut by remapping word transcripts through clip source ranges; akbun-editvideo 1.3.11. 결정 없음: 기존 문장 수정과 이름 변경이고 되돌리기 쉬움.

* **Deleted**: 16 akbun-editvideo skills removed — the travel vlog workflow and its sub-skills (akbun-davinciresolve-workflow, timeline-chrono, davinciresolve-cut-travelflow, cut-new-york, logconvert, exposure, whitebalance, contrast, sky, four looks, davinciresolve-face-privacy, davinciresolve-face-mosaic) and akbun-vlog-shotsketch; `exposure_scope.py` moved into akbun-davinciresolve-saturation, which imported it; ADR 0006 marked deprecated; akbun-editvideo 1.3.14. 결정 없음: skill 삭제는 git으로 되돌릴 수 있고 트레이드오프가 없음.
* **Updated**: akbun-edit-quote-cards-lilac scenes now carry a one-line source credit fixed to the bottom-left (default) or top-left corner; plan key `source` in the shared `resolve_cards.py` adds a Text+ `SOURCE_TEXT` after `CAMERA` so it does not move with the camera, and title mode exposes `Source Text/Position`; SKILL.md lists what to write per source kind (web, news, book, paper, talk, post). Plans without `source` build as before. 결정 없음: opt-in plan key on an existing skill, reversible by removing the key.
* **Created**: akbun-contentcreator-motion-style fixes one Lemo-Opuscar style per chosen segment from a fixed table (telestrator for overlays, dataviz, marker-paper, visual-investigation, whiteboard as default) and writes the request text; styles referenced by folder name only, no Opuscar docs copied (CC BY-NC 4.0), credited in README. akbun-contentcreator-video-workflow only runs five stages in order: review-script-yuja, motion-plan, motion-style, one edit stage (akbun-davinciresolve-prepare, stop for the user to edit, then narration-cleanup in timeline cut mode, make-subtitle and akbun-video-postedit review) and a separate upload stage (publish-youtube, only when the user says so); it (it pauses only when the user asks for a confirmation), creates the work folder `$HOME/Downloads/<YYYYMMDD>-<topic>/{01-script,02-motion-plan,03-motion-style}` before the first step, saves each step result there, and restates none of their rules; akbun-contentcreator 1.0.1. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.
* **Created**: akbun-contentcreator-motion-plan reads a finished script without changing it and decides only which segments become motion graphics: it splits the script into segments (explanation, hands-on, reference, mechanism), writes what the viewer newly learns in each, judges each as motion graphic, overlay on footage, or as-is by whether a picture explains better than words (statistics, time-series comparison, hidden flows, relations), states what to show and ranks them with interest as a tiebreaker; no art style, layout or tool; akbun-contentcreator 1.0.1. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.
* **Created**: akbun-contentcreator-review-script-yuja writes a YouTube script or critiques an existing one against a single test (does reality beat the expectation the title set) through five ordered steps: packaging, outline, intro, body, outro; critique output quotes the failing line, says why the viewer leaves and gives the fixed line, then the full fixed script; every sentence must open a question, answer one, or move forward, with an unanswered question always left open; it interviews the user one question at a time at every step to pull out their own experience, opinions and numbers instead of inventing them; no invented facts; akbun-contentcreator 1.0.1. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.

## 2026-12-03

* **Updated**: akbun-draw-diagram-haru lettering changed from rounded uneven hand-lettering to clean upright even-weight printed strokes without stroke-end hooks like a report or presentation slide, with Korean hangul in the same even strokes as English and slightly heavier shape names; outlines stay hand-drawn; no font name in the prompt (image model draws the letters); akbun-draw 1.1.18. 결정 없음: style.jsonl 한 줄 변경이고 되돌리기 쉬움.

## 2026-12-01

* **Created**: akbun-draw-crumb builds crayon-doodle prompts (crumbly outline, eyes without whites, per-character expression from `expressions.jsonl`, two-heads-tall bodies, plain white background, no comic marks) from a spec via `crumb_prompt.py`; one palette, canvas `square`/`portrait`/`wide`, optional hand-lettered caption; camera values and lettering text come from akbun-draw-camera and akbun-draw-template-cartoon; akbun-draw 1.1.17. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.

## 2026-11-30

* **Created**: akbun-draw-recap-nuri builds image-generation prompts for a calm, readable summary card: fixed layout (type scale and gaps as a share of the short side, shared edges, numbered sections, pale-fill emphasis) plus per-card variation from 4 color families (by topic) and 3 shape sets (by title length); lettering is drawn by the image model; akbun-draw 1.1.16. Tables and icons only when the content needs them. Shape-set phrases are fixed English, pasted verbatim. Tested with two models. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.

## 2026-11-29

* **Updated**: akbun-editvideo 1.3.8 removes the `akbun` palette and `akbun` shape style from akbun-davinciresolve-explainer (they had drifted from akbun-presentation: black background and orange accent vs `#252525` and yellow) and lets specs take an external design file via `theme.design`; `scene.py design-from-tokens` builds one from a design source tokens.json (role mapping only, values stay in the source; arrowhead angle and cross stroke moved into akbun-presentation 1.3.2 `tokens.json` geometry so render.html, pptx and the explainer share them). Also fixes `lane: below` reply arrows bulging upward when they run right to left, and adds a vLLM queueing example (`references/example/ex3`). 결정 없음: 역할마다 원천 한 곳 규칙(AGENTS.md)과 ADR 0010을 적용한 것이고 라이브러리 줄 복원으로 되돌릴 수 있음.
* **Updated**: AGENTS.md plugin rules gain one line: each role a skill plays (design values, render, motion, timing, rule text) has one source in the repo; `.claude/hooks/check-single-source-before-commit.sh` (with `--selftest`) blocks AI `git commit` touching `plugins/*/skills/` until rerun with `SINGLE_SOURCE_CHECKED=1`, registered in `.claude/settings.json`, `.codex/hooks.json`, `.agents/hooks.json`; new policy [single-source](policies/single-source.md), verification policy updated. Decision: [0012](decisions/0012-single-source-checked-by-ai-hook.md).
* **Updated**: decision records merged into `knowledges/decisions/` (original ADR bodies moved under the existing OKF frontmatter, `resource`/`sources` to the old ADR files dropped) and the old ADR directory removed; AGENTS.md reading order, session start/end, PR rule and decision-record format, push hook path, PR template, policies and bundle index and docs/README.md point to `knowledges/decisions/`; the validate_editvideo repository test now copies `knowledges/` so that link resolves. Decision: [0011](decisions/0011-decisions-live-in-knowledges.md).
* **Created**: akbun-editvideo 1.3.7 adds akbun-edit-deck-motion: it only adds motion and timing to a render folder exported by a design source (akbun-presentation). `scripts/motion.py` owns timing (plan, check, srt, build, sheet, selftest) and `scripts/motion.js` owns interpolation (same-id position/size easing, cross-fade for appearing or restyled elements, fade through the background between slides); the export app opens the built `video.html` and calls `window.akbunScene` (duration, captions, ready, seek) instead of interpolating itself; akbun-presentation 1.3.1 documents the renderer hooks motion.js relies on in `deck-spec.md`. 결정 없음: ADR 0010의 렌더 폴더 계약을 그대로 쓰는 새 skill이고 삭제로 되돌릴 수 있음.
* **Created**: akbun-message-queue mod 0.1.0 keeps prompts typed while Claude works in its own queue above the prompt with clickable Send now, Edit and Cancel buttons (3-cell gaps), sending the first queued prompt when the main turn ends unaborted; the mod API cannot edit Claude Code's own queue, so it drops mid-turn composer text prompts and resubmits them. 결정 없음: 새 mod 추가뿐이고 삭제로 되돌릴 수 있음.
* **Updated**: akbun-presentation 1.3.0 makes the akbun-presentation skill the design source: `references/tokens.json` (all design values), `references/deck-spec.md` (deck.json format), `scripts/render.html` (only renderer + numeric checks incl. text crossing box borders), `scripts/deck.py` (check, png, pptx with East Asian font set and `--preview` via LibreOffice PDF + font-substitution check, export, selftest), vLLM batching example; SKILL.md rewritten around judgment rules (whitespace, bold only for emphasis, 1–2 message lines, screen text never repeats the script, cell gaps ≤10% of the cell width). Decision: [0010](decisions/0010-presentation-is-design-source.md).

## 2026-11-26

* **Created**: akbun-thinking plugin 1.0.0 collects short thinking principles as `akbun-thinking-<proper noun>` skills: akbun-thinking-holmes (evidence leads the conclusion, not the other way) and akbun-thinking-dennett (principle of charity before judging). 결정 없음: 새 plugin 추가뿐이고 삭제로 되돌릴 수 있음.

## 2026-11-25

* **Updated**: bundle upgraded from OKF v0.2 to v0.3 (`okf_version: "0.3"`, root `title`/`description`, spec link moved to open-knowledge-format; How to read notes file-relative paths, current-only `verified` and `superseded_by`); existing paths were already file-relative; `../../` repo paths stay external under OKF and are opened from the checkout; akbun-draw actor and 0009 index entry fixed. 결정 없음: 스펙 버전 추종이고 index.md 한 줄로 되돌릴 수 있음.

## 2026-11-24

* **Updated**: akbun-draw gains shared composition rules (`akbun-draw-template-cartoon/references/composition.jsonl`: focal, depth, lines, room, bubble, camera) assembled into the cartoon, maru, comedy, dotori and wash prompts; new reference skill `akbun-draw-camera` is the single source of camera values; cartoon panels require `camera` and the other four accept it, placed right after FORMAT as FRAMING (inside each PANEL on multi-panel sheets); maru, cartoon and dotori no longer draw short straight lines around faces; new agent `akbun-draw-review-loupe` judges composition from result images; akbun-draw 1.1.15. 결정 없음: 프롬프트 문장과 검사 추가뿐이고 되돌리기 쉬움.

## 2026-11-23

* **Created**: akbun-draw-folk builds naive folk-art painting prompts (thick impasto relief, even near-black outline around every shape and every repeated dab, flat frontal shapes without perspective, one local color per shape, no people) from a spec via `folk_prompt.py`; palettes `cobalt`/`terracotta`/`dusk`, canvas `16:9`/`3:4`; akbun-draw 1.1.14. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.

## 2026-11-22

* **Updated**: akbun-reflect rewritten as one short list-based pass usable in any project (three reviewers, synthesizer and `references/` removed); approval table `번호 | local repo | remote repo | 수정 내용`, installed plugin caches edited only as copies, no PR or push, Backlog stays in the report and asks where to record it; akbun-agent-ops 1.1.0. 결정 없음: skill 문구 재작성이고 되돌리기 쉬움.
* **Updated**: akbun-agentops-cleancomment renamed to akbun-agentops-prune-comments (verb-first, natural English); akbun-agent-ops 1.0.5. 결정 없음: 이름 변경뿐이고 되돌리기 쉬움.
* **Updated**: akbun-agentops-cleancomment no longer names this repo's doc paths; it finds design docs and decision records through the target project's AGENTS.md or README; akbun-agent-ops 1.0.4. 결정 없음: 문구 일반화뿐이고 되돌리기 쉬움.
* **Updated**: akbun-agent-ops gains akbun-agentops-cleancomment (fresh-context subagent finds comments that conflict with design docs, decision records or the code; parent verifies and deletes, offers encodings for constraint comments); akbun-agent-ops 1.0.3. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.
* **Updated**: akbun-draw-mermaid-database-garam wraps GRANT SQL labels in `<code>` so the theme draws them as plain text above the arrow (Mermaid leaves no edge id on labels); akbun-draw 1.1.13. 결정 없음: 테마 CSS 조정이고 되돌리기 쉬움.
* **Created**: akbun-draw-mermaid-database-garam draws DB permission labs as Mermaid `flowchart LR` (DB subgraph, schema.table + owner nodes, real GRANT SQL on solid arrows, SQL to verify on dotted arrows, results left blank, fixed frontmatter theme); akbun-draw 1.1.12. 결정 없음: 새 skill 추가뿐이고 삭제로 되돌릴 수 있음.
* **Updated**: akbun-draw-diagram-haru uses no shade color by default; label chips only when the figure compares roles or cases, and a single chip color fails the check; ADR 0009 updated; akbun-draw 1.1.11.
* **Updated**: akbun-draw-diagram-haru starts from the relation to show and maps it to a layout, adds `sequence` (lifelines, `wait`, `spans`, edge notes), lets the work folder define shapes/palettes, and replaces accent/focus colors with ink lines plus role label chips (`pastel`); ADR 0009 rewritten; akbun-draw 1.1.10.
* **Updated**: push/PR hook now also requires a decision in `knowledges/decisions/` (or `결정 없음: <reason>` in the log) and runs from Claude Code, Codex (`.codex/hooks.json`) and Antigravity (`.agents/hooks.json`); decision 0009 records diagram-haru's spec-assembled prompt and color roles.
* **Updated**: akbun-draw-diagram-haru writes all text in ink (accent only on arrow lines, heads, step circles) and `mono-yellow` uses one yellow for every focus shape; superseded ADR 0007 deleted and 0008 stands alone; akbun-draw 1.1.9.

## 2026-11-21

* **Updated**: AGENTS.md requires running triggered workflow commands locally before a PR and all `gh pr checks` green before merge, including pre-existing main failures; editvideo test fixture now copies `mods/`.
* **Updated**: akbun-draw-diagram-haru moves layout routing into `layouts.jsonl` fields, adds `stack` layout and `mono-yellow` palette (`focus`, `same`, per-panel steps); README gets a haru layout section; akbun-draw 1.1.8.
* **Updated**: akbun-draw-diagram-haru adds `blocked` edge, `split` gap has no divider, group names get top padding and arrows avoid text; akbun-draw 1.1.7.

## 2026-11-18

* **Created**: akbun-session-meter mod concept (mods/ folder, Claude marketplace only, git diff pane, folder install guide).

## 2026-11-16

* **Updated**: akbun-draw-diagram-haru arrows straight by default, `split` layout gets per-half top-left `titles`; akbun-draw 1.1.6.

## 2026-11-15

* **Updated**: akbun-youtube gains akbun-youtube-storyboard-dami-detail (detail mode: per-cut beats, recording steps and AI video prompts on the summary spec, one slide per cut); summary skill now offers it after a run; manifest version 1.0.3.
* **Updated**: akbun-youtube gains akbun-youtube-storyboard-dami (idea → editable pptx storyboard with a Resolve-style timeline, plus script.md); design decisions recorded in the plugin concept; manifest version 1.0.2.
* **Updated**: akbun-youtube-storyboard-dami keeps its philosophy in `references/philosophy.md` (three owner-given drop-off principles first) and real outputs as PNGs in `examples/` for before/after; pptx is gitignored (`*.pptx`, `storyboard-output/`); timeline splits into 120-second slides.
* **Updated**: knowledges must be updated before push/PR. AGENTS.md reading-order item 5 rewritten and `.claude/hooks/check-knowledges-before-push.sh` added (PreToolUse on `git push` / `gh pr create` only); verification policy and AGENTS.md `last_modified` refreshed.

## 2026-11-14

* **Updated**: akbun-draw gains akbun-draw-gaon (fine-line street drawing prompts with a day/night inversion); manifest version 1.0.56.

## 2026-11-13

* **Updated**: tracking-Issue step removed; pull-request policy rewritten, AGENTS.md/template/check_pr_body.py `last_modified` refreshed.
* **Updated**: AGENTS.md line 38 rewritten for ADR 0008 (chalkboard skill); refreshed AGENTS.md `last_modified` in policies.
* **Created**: bundle with 11 plugins, 6 policies, 6 decisions (0007 deprecated), 3 checks, filled from the codebase.
