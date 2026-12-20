# Stage 6 — prototype audio intake record

**Project:** THE UNKNOWN FILES  
**Pilot topic:** Wallaby (`t92b658`)  
**Updated:** 2026-12-14  
**Status:** The owner selected Murat (TR) and Spencer (EN). The current merged audition files are reference samples, not full narration. Their latest Auphonic report is available in the conversation history; the binary samples were not available for direct playback during the 20 Dec repository review. Full narration remains blocked pending exact voice IDs, rights/quota verification and complete-track QC.

## Owner-selected voices and received files

| Language | Voice | Voice ID | Received file |
|---|---|---|---|
| Turkish | Murat | Not evidenced | Current merged audition sample; exact filename not verified here |
| English | Spencer | Not evidenced | Current merged audition sample; exact filename not verified here |

The filenames and report labels are not proof of embedded voice identity, provider profile ID, model or generation settings. Exact Murat and Spencer IDs/settings are not recorded in this intake; record them only from the actual provider profile/export details.

## Previous technical intake — 2026-12-14 (legacy files; do not attribute these measurements to the new Murat/Spencer samples)

| Check | Turkish | English |
|---|---:|---:|
| File size | 466,661 bytes | 880,440 bytes |
| Duration | 28.108 sec | 53.969 sec |
| Container / codec | MP3 / MPEG Layer III | MP3 / MPEG Layer III |
| Sample rate | 44,100 Hz | 44,100 Hz |
| Channels | Mono | Mono |
| Audio bitrate | 128,000 bps | 128,000 bps |
| Peak sample | 0.898 | 0.812 |
| Samples at or above 0.999 | 0 | 0 |
| Full decode | PASS | PASS |
| SHA-256 | `ec55d1a609757bb4110a2e70dbe28853391c74bd285ce42338f48804aa02b678` | `df0bc8deeabff267ae4f760406d43ded8b9a3e49e28fd46ae06e525ee1e43916` |

No decode failure or sample clipping was detected. The original files were not modified, normalized or re-encoded.

## Legacy editorial timing finding (applies only to the 14 Dec legacy files)

The approved Wallaby prototype text in `production_briefs/t92b658/stage6_voice_prototype.md` contains 95 Turkish words and 116 English words.

- Turkish: 28.108 seconds would equal approximately 203 words/minute **if** the audio matches the complete approved text. This is materially faster than the Stage 4 target of 115–135 WPM and requires a slower re-recording or a confirmed longer source.
- English: 53.969 seconds would equal approximately 129 words/minute **if** the audio matches the complete approved text. This is within the Stage 4 target of 125–145 WPM, but is slightly below the 60–90 second prototype duration target.

The audio-to-script comparison has not been machine-transcribed; exact wording, omissions, additions and pronunciation are therefore **not verified**. Voice identity cannot be proven from MP3 metadata alone.

## Current remaining gates

- [x] Turkish and English MP3 files received.
- [x] File size and SHA-256 recorded.
- [x] Codec, sample rate, channels, bitrate and duration recorded.
- [x] Full-file decode passed.
- [ ] Exact script fidelity and word-by-word comparison.
- [ ] Human listening review for pronunciation, pacing, tone and artefacts.
- [ ] Turkish prototype corrected if the 28-second duration reflects the full approved text.
- [ ] Direct script-fidelity and listening QC of each merged audition sample (delegated; do not request another script approval).
- [ ] ElevenLabs commercial-use rights, attribution conditions, quota and full-length export capability verified.

**Current decision:** retain both files as the chosen voice-reference samples. Do not mark the Stage 6 production gate complete and do not generate full-length narration until the remaining gates are resolved.

## Storage rule

The repository's existing policy prohibits committing original audio binaries. The repository is currently public, so these MP3s have **not** been added as public Git objects. This record stores only filenames, technical metadata, hashes and review status. Keep the unchanged originals in approved private media storage. Do not introduce Git LFS or publish the samples without a separate project decision.

The automated intake tool is `05_VIDEO_SCRIPTS/long_form/audio_intake.py`. Technical intake does not replace listening review, script comparison, voice identity confirmation or commercial-rights verification.
