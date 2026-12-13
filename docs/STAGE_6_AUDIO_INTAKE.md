# Stage 6 — prototype audio intake record

**Project:** THE UNKNOWN FILES  
**Pilot topic:** Wallaby (`t92b658`)  
**Updated:** 2026-12-14  
**Status:** Both original MP3 attachments have now been received and passed technical file-integrity inspection. The owner's message identifies these as the project's chosen Turkish and English voice samples. Full narration remains blocked pending the unresolved editorial checks and commercial-use entitlement check.

## Owner-selected voices and received files

| Language | Voice | Voice ID | Received file |
|---|---|---|---|
| Turkish | Kadir Kayışçı | `j82ax9yhzfYwq9lDvRWL` | `ElevenLabs_2026-12-12T09_30_31_Kadir Kayışçı - Deep, Mature and Soft_pvc_s50_sim75_v4.mp3` |
| English | The Global Interpreter | `GxCDrXpL3fXbGD8904td` | `ElevenLabs_2026-12-12T09_51_18_mw_multilingual_The Global Interpreter_gen_s50_sim75_v4.mp3` |

The filename is not proof of embedded voice identity, model or generation settings. Actual UI settings remain unknown unless supplied from the ElevenLabs generation screen.

## Technical intake — 2026-12-14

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

## Editorial timing finding

The approved Wallaby prototype text in `production_briefs/t92b658/stage6_voice_prototype.md` contains 95 Turkish words and 116 English words.

- Turkish: 28.108 seconds would equal approximately 203 words/minute **if** the audio matches the complete approved text. This is materially faster than the Stage 4 target of 115–135 WPM and requires a slower re-recording or a confirmed longer source.
- English: 53.969 seconds would equal approximately 129 words/minute **if** the audio matches the complete approved text. This is within the Stage 4 target of 125–145 WPM, but is slightly below the 60–90 second prototype duration target.

The audio-to-script comparison has not been machine-transcribed; exact wording, omissions, additions and pronunciation are therefore **not verified**. Voice identity cannot be proven from MP3 metadata alone.

## Remaining gates

- [x] Turkish and English MP3 files received.
- [x] File size and SHA-256 recorded.
- [x] Codec, sample rate, channels, bitrate and duration recorded.
- [x] Full-file decode passed.
- [ ] Exact script fidelity and word-by-word comparison.
- [ ] Human listening review for pronunciation, pacing, tone and artefacts.
- [ ] Turkish prototype corrected if the 28-second duration reflects the full approved text.
- [ ] Final owner approval of each prototype after the review findings.
- [ ] ElevenLabs commercial-use rights, attribution conditions, quota and full-length export capability verified.

**Current decision:** retain both files as the chosen voice-reference samples. Do not mark the Stage 6 production gate complete and do not generate full-length narration until the remaining gates are resolved.

## Storage rule

The repository's existing policy prohibits committing original audio binaries. The repository is currently public, so these MP3s have **not** been added as public Git objects. This record stores only filenames, technical metadata, hashes and review status. Keep the unchanged originals in approved private media storage. Do not introduce Git LFS or publish the samples without a separate project decision.

The automated intake tool is `05_VIDEO_SCRIPTS/long_form/audio_intake.py`. Technical intake does not replace listening review, script comparison, voice identity confirmation or commercial-rights verification.
