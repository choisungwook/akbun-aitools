---
name: davinciresolve-youtube-shorts
description: Create vertical YouTube Shorts from the selected DaVinci Resolve timeline, either cut out as candidates or re-edited into one short summary. Keep the whole wide picture between black bars by default, preserve the source timeline, and publish the approved exports.
disable-model-invocation: true
---

# DaVinci Resolve YouTube Shorts

Use the currently selected timeline as the source. Before editing, record its name, start/end frames, frame rate, video/audio track counts, per-track item counts, and resolution. Do not modify the source timeline.

## Choose the kind

- **Candidates**: one continuous stretch of the source per Short. Use this when the user asks to pull Shorts out of a finished video. Follow [Candidates](#candidates).
- **Summary**: one Short re-edited from many places in the source. Use this when the user asks for a Short of the whole video or gives a length longer than one stretch holds. Follow [Summary](#summary).

Both share [Framing](#framing) and [Render and upload](#render-and-upload). A Short is at most 3 minutes; a longer vertical video is published as an ordinary video, so report it instead of rendering.

## Framing

- Default: fit the whole wide picture to the width and leave black bars above and below. Set `timelineInputResMismatchBehavior` to `"scaleToFit"`. Place the picture, title and caption by [layout.json](../../../akbun-youtube/skills/akbun-youtube-shorts-guideline/references/layout.json) of `akbun-youtube-shorts-guideline`, which owns the areas the phone covers. The title goes above the picture and the caption below it, inside `content`; its `black_bars` stay empty. If that plugin is not installed, say so and check the areas with the user.
- Fill the screen only when the user asks for it: `"scaleToCrop"`, then Smart Reframe on the video clips in the Short. Check each call result and wait until it finishes. A successful call is not proof that framing is acceptable; inspect frames for clipped or misplaced subjects.
- Photos stay still. Do not add zoom, pan or other effects the user did not ask for.
- Captions follow the wording and timing rules of [akbun-davinciresolve-make-subtitle](../akbun-davinciresolve-make-subtitle/SKILL.md). The title above the picture may state the hook or the point and may stay for the whole Short; it is not a question.
- A duplicated timeline may already carry subtitles. Move those to the `caption` position instead of adding a second set.

## Candidates

Create a candidate list first, with the number the user asked for (default 5). Get timed words from the source clips' transcription (`TranscribeAudio`, then `GetTranscription`) or a transcript the user supplies. `TranscribeAudio` may return before it finishes, so read `GetTranscription` until the words appear, and map source times to timeline times through each clip's source start and timeline start. Each candidate needs a distinct hook and exact in/out timecodes that start and end on sentence boundaries. Candidates may overlap; do not imply they are independent sections when they reuse footage. Convert seconds to frames using the source frame rate and compute `short duration + pre-handle + post-handle` before creating anything. Check each candidate against the timeline start/end bounds. Handles default to 15 seconds on each side: a 60-second short then needs 90 seconds of usable timeline. If the source is shorter, report the maximum feasible short duration and handle lengths, and ask which constraint to relax before creating candidate timelines. Do not pad with black, silently shorten the short, or claim unavailable handles.

For each feasible candidate, make the source current with `SetCurrentTimeline(source)` (a duplicate can become the current timeline), then duplicate it into a uniquely named timeline. Confirm the duplicate retains the original audio track count, per-track item counts, and processing before changing settings. Set `useCustomSettings` to `"1"` first, then `timelineResolutionWidth` `"2160"`, `timelineResolutionHeight` `"3840"`, `timelinePixelAspectRatio` `"square"`, and `timelineInputResMismatchBehavior` to the value chosen in [Framing](#framing). Check every API return value and re-read settings to confirm the applied dimensions, frame rate, and scaling. If a duplicate, setting, or re-read check fails, stop and report the completed candidates; do not silently continue with a partial batch.

Inspect representative frames at full size. Preserve source audio tracks and processing. Add a duration marker spanning only the suggested short. `Timeline.AddMarker` counts from the timeline start: use `seconds × fps` and do not add `GetStartFrame()`; the duration is in frames. Verify the marker stays within the duplicate's bounds and has the intended duration.

## Summary

1. Write the shot list before editing: source range, length in frames, title, caption. Say what the Short answers and what it leaves for the full video.
2. Use few shots and let each one be read. When the total runs over, remove shots instead of shortening all of them.
3. Build it in a new vertical timeline with the settings above. The source timeline is only read.
4. End with one line that points to the full video. The link itself is a Studio field, not part of the picture.
5. `AppendToTimeline` treats `endFrame` as exclusive. When the clip and timeline frame rates differ, read the placed clip's `GetEnd()` and close any one-frame gap before placing the next one.
6. Never write over a media file a timeline uses; Resolve keeps reading the old one and the render fails. Save the new version under a new name, import it as a new media pool item and place that in the Short. Do not call `MediaPoolItem.ReplaceClip`: it changes the item, so the source timeline changes with it.

## Render and upload

Before queueing any render, including a local check, follow the start conditions of [akbun-davinciresolve-publish-youtube](../akbun-davinciresolve-publish-youtube/SKILL.md) so that **Upload directly to YouTube** is off. A setting left on from an earlier video would publish the check render.

Before a full-size render, render once at low resolution to a local file and watch it: text, cuts, missing media, music tail. When only part of a finished Short changed, compare the new render with the previous one frame by frame (for example ffmpeg `psnr`) and by audio hash, and confirm that only the intended range differs.

Render only the requested Shorts, and only the Short itself: `SetRenderSettings` with `SelectAllFrames` False, `MarkIn` = `GetStartFrame()` + in, `MarkOut` = `GetStartFrame()` + out − 1 (these are absolute frames), `FormatWidth` 2160, `FormatHeight` 3840, `ExportVideo` and `ExportAudio` True. Handles stay in the timeline and are not rendered. Confirm the range and size in `GetRenderJobList()` before starting; a preset named `YouTube - 2160p` may be landscape. Before upload, inspect the rendered dimensions, duration, audio, title, description, category, location, thumbnail, and visibility. Upload only when explicitly requested, one export at a time, with [akbun-davinciresolve-publish-youtube](../akbun-davinciresolve-publish-youtube/SKILL.md). That skill renders again as part of the upload: pass the short's absolute `(MarkIn, MarkOut)` as its `span` so the handles stay out; default visibility to Private. The Related video link and a changed thumbnail are set in YouTube Studio after processing finishes; before that the field may be missing or the thumbnail may not save. Reload the page and read them back. Report each timeline name, marker range, render path, and upload status.

After the batch, compare the source timeline's name, bounds, settings, and track counts with the preflight record. Report any mismatch instead of claiming the source was preserved.
