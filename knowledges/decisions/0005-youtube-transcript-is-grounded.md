---
type: Architecture Decision Record
title: "0005 YouTube output is a transcript-grounded script"
description: "Produce a chronological Markdown transcript, not a summary"
tags: [decision]
generated: { by: claude-code/claude-opus-5-5, at: 2026-11-29T18:00:00Z }
---

# YouTube Output Is Transcript Grounded

Scope: akbun-learning / akbun-describe-youtube-transcript

## Decision

Produce a chronological Markdown transcript rather than a short summary or commentary. Use cleaned captions as the primary input and raw VTT only as fallback evidence.

## Reason

Automatic captions contain rolling duplication and karaoke tags. Cleaning those artifacts preserves the spoken record without adding content that was not in the video.

