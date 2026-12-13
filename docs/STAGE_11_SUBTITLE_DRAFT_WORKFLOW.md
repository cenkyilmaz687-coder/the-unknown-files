# Stage 11 — script-based subtitle text drafts

The final SRT files cannot be timed until the final Turkish and English narration recordings exist. To remove avoidable work later, `subtitle_draft.py` now creates phrase-sized, untimed text drafts from each approved script.

## Example

```bash
python 05_VIDEO_SCRIPTS/long_form/subtitle_draft.py --input 05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/script_tr.md --language tr --out 05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/subtitles/draft_tr.json

python 05_VIDEO_SCRIPTS/long_form/subtitle_draft.py --input 05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/script_en.md --language en --out 05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/subtitles/draft_en.json
```

The initial untimed drafts have already been generated and committed for all three approved topics:

| Topic | Turkish draft | English draft |
|---|---:|---:|
| Wallaby (`t92b658`) | 264 cues | 288 cues |
| Hera / DART (`t4ff6b5`) | 271 cues | 291 cues |
| JWST Little Red Dot (`t4a109e`) | 257 cues | 262 cues |

These are draft text segments only; the cue counts are not timing or approval metrics.

Direct draft files:
- Wallaby: [TR](../05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/subtitles/draft_tr.json) · [EN](../05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/subtitles/draft_en.json)
- Hera / DART: [TR](../05_VIDEO_SCRIPTS/long_form/production_briefs/t4ff6b5/subtitles/draft_tr.json) · [EN](../05_VIDEO_SCRIPTS/long_form/production_briefs/t4ff6b5/subtitles/draft_en.json)
- JWST Little Red Dot: [TR](../05_VIDEO_SCRIPTS/long_form/production_briefs/t4a109e/subtitles/draft_tr.json) · [EN](../05_VIDEO_SCRIPTS/long_form/production_briefs/t4a109e/subtitles/draft_en.json)

## Important limitations

- The output is a text segmentation draft, not an SRT and not renderable.
- Start/end times deliberately remain null; no timing is fabricated from word counts.
- Each language is segmented independently.
- Every cue still requires human phrase-boundary, translation, names/numbers and factual-caveat review.
- Once final narration is available, resolve each cue against the audio waveform and use `subtitles.py` to generate and validate timed SRT files.
- Keep both language tracks for each video version; the Shorts caption workflow is untouched.


## Structural validation (added)

Each existing untimed draft can now be checked without narration using:

```bash
python 05_VIDEO_SCRIPTS/long_form/subtitle_draft.py --validate-draft 05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/subtitles/draft_tr.json
```

The validator checks language and draft type, non-empty cues, unique stable cue IDs, the 82-character segmentation limit, cue-count consistency, translation-review flags and unresolved timing metadata. It rejects timestamps added before final narration is available. It does not replace human translation/factual review and does not generate timed SRT files.


The six drafts were regenerated after the extractor was updated to remove source URLs from spoken text. Current cue counts above reflect the cleaned drafts; URLs remain in the research/source records, not subtitle text.
