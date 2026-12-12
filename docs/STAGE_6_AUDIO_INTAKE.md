# Stage 6 — prototype audio intake record

**Project:** THE UNKNOWN FILES  
**Pilot topic:** Wallaby (`t92b658`)  
**Status:** Owner reports that both prototype MP3s have been generated and downloaded. The binary files have not yet been attached to this workspace, so their contents and technical properties are not yet verified.  
**Full narration gate:** BLOCKED until both prototype files are inspected and the owner explicitly approves both.

## Owner-reported files

| Language | Exact local filename | Approved voice | Voice ID | Intake status |
|---|---|---|---|---|
| Turkish | `ElevenLabs_2026-12-12T09_30_31_Kadir Kayışçı - Deep, Mature and Soft_pvc_s50_sim75_v4.mp3` | Kadir Kayışçı | `j82ax9yhzfYwq9lDvRWL` | Reported downloaded; binary upload pending |
| English | `ElevenLabs_2026-12-12T09_51_18_mw_multilingual_The Global Interpreter_gen_s50_sim75_v4.mp3` | The Global Interpreter | `GxCDrXpL3fXbGD8904td` | Reported downloaded; binary upload pending |

The filenames are owner-provided and are not proof of the actual embedded voice identity, model, duration, codec or settings. Do not infer settings from filename suffixes or from the historical API notebook.

## Pending metadata (record only what the ElevenLabs UI actually displayed)

- Generation date/time shown by the UI:
- Model:
- Voice name and selected voice entry:
- Voice ID (if displayed):
- Stability:
- Similarity:
- Style:
- Speed:
- Speaker boost:
- Other visible settings:
- Export format / sample rate (if displayed):
- Commercial-use / plan entitlement verified: **No — separate pre-production rights check remains required.**

Unknown values must remain `unknown`; do not backfill guesses.

## Intake and review sequence

1. Receive both original MP3 files without re-encoding or normalization.
2. Match each file to the owner-reported filename and language.
3. Record file size and SHA-256 hash; retain originals unchanged.
4. Inspect technical metadata: duration, codec, sample rate, channel count, bitrate and file integrity.
5. Listen to each complete sample against the exact approved prototype text and the Stage 3/4 voice standards.
6. Record pronunciation findings, delivery findings and any technical defects separately for TR and EN.
7. Give each language a pass/fail result and list any corrections required.
8. Ask the owner for explicit approval of both samples. Do not begin full narration before that approval.

## Binary storage rule

The existing Stage 3 voice standard says original audio binaries must **not** be committed to the Git repository. Therefore this repository records filenames, metadata, hashes, review findings and storage references only. The original MP3s must remain in an approved media/artifact storage location; do not add them to a normal Git commit or silently introduce Git LFS.

## Current gate

- [ ] Turkish MP3 received and integrity checked.
- [ ] English MP3 received and integrity checked.
- [ ] Metadata recorded from actual UI evidence.
- [ ] Technical inspection completed.
- [ ] Turkish listening review completed.
- [ ] English listening review completed.
- [ ] Owner explicitly approved Turkish prototype.
- [ ] Owner explicitly approved English prototype.
- [ ] Commercial-use rights and full-length generation capability checked before full narration.

**Current stop point:** waiting only for the two MP3 binaries to become attachable in the conversation. No regeneration is requested unless inspection identifies a defect.


## Automated preflight

The non-destructive `05_VIDEO_SCRIPTS/long_form/audio_intake.py` tool now records SHA-256, file size, container, duration, codec, sample rate, channels, bitrate and full-decode status. See [Stage 6 media intake guide](STAGE_6_MEDIA_INTAKE_TOOL.md). This does not replace listening, script comparison, voice identity review or commercial-rights checks.
