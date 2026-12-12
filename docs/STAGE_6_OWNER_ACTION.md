# Stage 6 — Owner action required: prototype audio review

**Current status:** The owner reports that both Wallaby prototype MP3s have already been generated and downloaded. Their filenames are recorded in `docs/STAGE_6_AUDIO_INTAKE.md`. The binary files have not yet been attached here, so technical inspection and listening review are pending.  
**Pilot topic:** Wallaby (`t92b658`), first in the joint-consensus order.  
**Do not proceed to full narration until both samples are inspected and explicitly approved.**

## Approved voices and exact source text

Open `05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/stage6_voice_prototype.md`.

- Turkish voice: **Kadir Kayışçı** — `j82ax9yhzfYwq9lDvRWL`
- English voice: **The Global Interpreter** — `GxCDrXpL3fXbGD8904td`

The owner has reported these local files:

- TR: `ElevenLabs_2026-12-12T09_30_31_Kadir Kayışçı - Deep, Mature and Soft_pvc_s50_sim75_v4.mp3`
- EN: `ElevenLabs_2026-12-12T09_51_18_mw_multilingual_The Global Interpreter_gen_s50_sim75_v4.mp3`

These names are owner-reported; they do not verify embedded voice identity, model, settings or file integrity.

## Remaining owner action

1. When file attachments are available, attach both original MP3 files in this conversation. Do not regenerate them unless inspection later identifies a defect.
2. If you still have the ElevenLabs generation screen or its visible settings, share those details or a screenshot; unknown settings will remain marked unknown.
3. Listen to both complete files and wait for the separate technical/editorial review.
4. Explicitly approve or reject each language sample after reviewing the findings.

No further generation step is currently requested. If a voice, model or setting is not visible in the UI record, it must not be guessed.

## Review performed after upload

Each sample will be checked separately for:
- File integrity, duration, codec, sample rate, channels, bitrate and clipping.
- Match to the approved audition voice identity.
- Exact script fidelity; no omissions, additions or repeated words.
- Turkish/English pronunciation, pacing and natural pauses.
- Documentary authority, restraint and emotional consistency.
- Unnatural gaps, cut-off endings, artefacts and other audible defects.

The detailed review rubric is `docs/STAGE_6_QC_PROTOCOL.md`; intake status and metadata are tracked in `docs/STAGE_6_AUDIO_INTAKE.md`.

## Important project storage rule

The Stage 3 voice standard says audio binaries must not be committed to the Git repository. Keep the original MP3s unchanged in an approved media/artifact storage location; the repository records metadata, hashes, review results and storage references only. Do not add MP3s to a normal Git commit or introduce Git LFS without a separate project decision.

## Separate production rights gate

Stage 6 sample approval does not establish commercial-use rights, attribution requirements, quota availability or full-length generation access. These must be verified before full narration or publication. No paid plan or voice substitution is authorized.


## Automated file intake is ready

After attaching the two existing original MP3s to the conversation, their technical metadata and full-decode integrity can be recorded with `05_VIDEO_SCRIPTS/long_form/audio_intake.py`. See [Stage 6 automated audio intake](STAGE_6_MEDIA_INTAKE_TOOL.md). Do not upload these binaries to the Git repository and do not regenerate them unless review identifies a defect.
