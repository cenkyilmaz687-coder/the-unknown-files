# Stage 6 — prototype quality-control protocol

**Applies to:** Wallaby (`t92b658`) Turkish and English owner-provided audition samples, including merged multi-segment recordings.  
**Reference standards:** `docs/STAGE_3_VOICE_STANDARD.md`, `docs/STAGE_4_VOICE_DIRECTION.md`, and the topic's `pronunciation_guide.md`.

## A. File integrity and technical inspection

For each language, record the actual measured values; do not infer them from the filename.

| Check | Acceptance rule |
|---|---|
| File opens and decodes | Entire file decodes without errors |
| Duration | Record actual duration; a merged audition sample is not full episode narration |
| Codec / container | Record actual codec and container |
| Sample rate | Record actual rate; do not resample the original during intake |
| Channels | Record mono/stereo as delivered |
| Bitrate | Record actual bitrate |
| Peak / clipping | No audible clipping or clipped word onsets/endings; inspect waveform/true peak where tooling permits |
| Silence | No unexplained long gaps, truncated starts or cut-off endings |
| Integrity | Save original file size and SHA-256 hash |

Technical properties are descriptive, not automatic grounds to reject a clean TTS export unless they affect quality or downstream compatibility. Do not master, denoise, normalize or re-encode the source before the listening review.

## B. Content and pronunciation

Compare the audio against every exact text segment supplied for the audition. If several segments were concatenated, map each segment to its source text before judging fidelity.

- No omitted, repeated, substituted or improvised words.
- No changes to the approved script wording.
- Sentence endings and all words remain intelligible.
- Check Wallaby, Fordata, Elivavan, Sahul and all other names in the pronunciation guide.
- Scientific names in the guide remain flagged for review; do not mark them correct without verification.
- Record timestamps for every audible issue.

## C. Creative delivery

Evaluate each language independently against the approved voice character:

- Deep, full-bodied mid-low/baritone impression.
- Serious, calm, natural and authoritative.
- Measured pace; clear consonants and complete word endings.
- Controlled emphasis; no trailer-style gravitas, melodrama, whispering or sales/newsreader urgency.
- Explain factual claims neutrally; do not make the human-transport interpretation sound more certain than the script.
- Pauses feel intentional; no robotic punctuation gaps.
- No monotony, abrupt emotional reset or obvious chunk discontinuity.

Planning pace references (not hard pass/fail limits): Turkish 115–135 WPM; English 125–145 WPM. Measure from actual speech duration and word count, noting that pauses affect the result.

## D. Per-language review record

For each file, record:

- File name:
- SHA-256:
- Duration:
- Measured codec / sample rate / channels / bitrate:
- Actual model and UI settings (unknown if not evidenced):
- Voice identity match: pass / fail / uncertain
- Script fidelity: pass / fail
- Pronunciation: pass / fail / needs review (include timestamps)
- Pace and pauses: pass / fail
- Naturalness and documentary tone: pass / fail
- Audio defects: pass / fail (include timestamps)
- Overall result: PASS / FAIL / HOLD
- Required correction, if any:

## E. Approval gate

A technical or editorial PASS is not proof of direct listening QC or commercial rights. Record the delegated editorial decision separately from direct listening QC. The owner's delegation removes routine script-review requests; do not ask for another script approval. Full-length narration remains blocked until the actual merged samples are checked against their source text and voice rights/access are verified.

Commercial-use rights, attribution requirements, plan quota and full-length generation access are separate checks and must be verified before full narration or publication. Stage 6 sample approval does not grant a commercial licence.
