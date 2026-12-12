# Stage 11 — script-based subtitle text drafts

The final SRT files cannot be timed until the final Turkish and English narration recordings exist. To remove avoidable work later, `subtitle_draft.py` now creates phrase-sized, untimed text drafts from each approved script.

## Example

```bash
python 05_VIDEO_SCRIPTS/long_form/subtitle_draft.py --input 05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/script_tr.md --language tr --out 05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/subtitles/draft_tr.json

python 05_VIDEO_SCRIPTS/long_form/subtitle_draft.py --input 05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/script_en.md --language en --out 05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/subtitles/draft_en.json
```

Repeat for the other topic IDs when their narration is ready.

## Important limitations

- The output is a text segmentation draft, not an SRT and not renderable.
- Start/end times deliberately remain null; no timing is fabricated from word counts.
- Each language is segmented independently.
- Every cue still requires human phrase-boundary, translation, names/numbers and factual-caveat review.
- Once final narration is available, resolve each cue against the audio waveform and use `subtitles.py` to generate and validate timed SRT files.
- Keep both language tracks for each video version; the Shorts caption workflow is untouched.
