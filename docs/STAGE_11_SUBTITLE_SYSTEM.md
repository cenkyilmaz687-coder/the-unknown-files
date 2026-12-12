# THE UNKNOWN FILES — Stage 11 Bilingual Subtitle System

**Status:** SRT validation/generation, timing rules, selectable-track muxing and tests implemented for long-form. Actual final subtitle files require measured final narration and reviewed translations.
**Boundary:** The Shorts caption tools remain unchanged.

## 1. Deliverables

Each video has two selectable subtitle tracks:
- TR video: Turkish (default) + English (alternate).
- EN video: English (default) + Turkish (alternate).

Master MP4 keeps both as selectable text tracks (`mov_text`). Also retain separate UTF-8 SRT files for upload to YouTube and editorial correction. Burned-in captions are optional review-only exports, never the sole subtitle deliverable.

## 2. Timing authority

- Narration waveform/audio is the timing authority, not word-count estimates or translated text length.
- TR and EN subtitle timing is created and reviewed independently for each version.
- Use human-reviewed word/phrase timing; automatic speech recognition may provide a draft only, never final authority.
- Every cue has start/end time, language, text, scene/chapter ID and optional speaker.
- No overlapping cues; no cue outside narration duration.

## 3. Readability rules

- Maximum 2 lines per cue.
- Aim for 32–42 characters per line; hard cap 44 characters per line.
- Target reading speed 12–17 characters/second for dense factual material; hard cap 20 CPS.
- Typical display duration 1.0–6.0 seconds; extend for names, dates and technical terms.
- Prefer phrase/sentence boundaries; avoid orphaned one-word lines.
- Preserve Turkish characters and punctuation; use Unicode UTF-8.
- Do not paraphrase scientific caveats or turn hypotheses into facts.
- Keep subtitles inside title-safe region; do not cover essential data labels or credits.

## 4. Validation and authoring

`subtitles.py` accepts a JSON timing file with `tr` and `en` arrays. It validates time ordering, duration, line count, line length and CPS, then writes language-specific SRT. It can also validate existing SRT files and produce a machine-readable report.

Human editor must compare every cue to the final audio and approved script, correct proper names/numbers, check both language tracks and sign off before release. Translation review is separate from timing review.

## 5. Completion boundary

Stage 11 tooling and standards are complete. Topic subtitle content and final timecodes are not approved until generated narration exists, final timing is reviewed and the owner approves the finished video.


## Untimed text-draft preparation

`05_VIDEO_SCRIPTS/long_form/subtitle_draft.py` can prepare phrase-sized draft cues from each language's script before narration exists. It deliberately leaves all cue times null and marks translation review as required. These drafts are not final subtitles and cannot be muxed. See [Stage 11 subtitle draft workflow](STAGE_11_SUBTITLE_DRAFT_WORKFLOW.md).
