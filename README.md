# THE UNKNOWN FILES

**Her sırrın bir hikâyesi vardır. / Every mystery has a story.**

THE UNKNOWN FILES is an AI-assisted bilingual documentary project. The active production target is **15–25 minute long-form documentaries** for Turkish and global-English audiences.

## Current production status

The authoritative numbering is the 20-stage roadmap in [docs/LONG_FORM_MASTER_ROADMAP.md](docs/LONG_FORM_MASTER_ROADMAP.md). Do not interpret legacy filenames or earlier checklists as a different stage sequence.

| Stage | Work | Verified status |
|---:|---|---|
| 1 | Project audit and technical foundation | Project boundaries, free-first policy, manual publishing and Shorts separation documented |
| 2 | Long-form architecture | Bilingual 15–25 minute / 1080p delivery architecture documented |
| 3 | Voice selection | Turkish Kadir Kayışçı and English The Global Interpreter recorded as selected voices; commercial entitlement is not verified |
| 4 | Voice direction | TR/EN pacing, pauses, emphasis, pronunciation and continuity standards documented |
| 5 | Topic research and evidence | Three approved topic packages and evidence ledgers prepared; verify two independent sources for every material claim before release |
| 6 | Script and editorial package | Three TR/EN script packages, metadata and pronunciation guides prepared; final editorial sign-off remains |
| 7 | Voice prototype and full narration | Existing voice MP3s are outside this execution; listening approval, commercial rights and full-length access remain gates |
| 8 | Visual storyboarding and asset acquisition | 42 original 1920×1080 explanatory graphics exist (14 per topic); exact-file rights, authentic primary evidence where required and owner review remain |
| 9 | Cinematic motion and graphics | Three silent 28-second H.264 previews exist; full scene-specific motion and final transitions remain |
| 10 | Music, ambience and sound effects | Three original 60-second score loops and three 60-second ambience loops exist; SFX, exact-file rights, owner listening and final mix remain |
| 11 | Bilingual subtitle preparation | Six untimed TR/EN drafts contain 1,633 cues; translation review and timing against final narration remain |
| 12–20 | Assembly, render, QC, release and archive | Outside the current execution scope |

- **Shorts:** paused. Existing Shorts code and workflows remain separate and must not be repurposed.
- **Publishing:** manual only after owner approval. No automatic YouTube upload or publishing.
- **Cost policy:** free tools first. No paid service, model, storage or API plan without explicit approval.
- **Repository:** intentionally Public until the project is complete. Never commit credentials, API keys, tokens, personal information or audio binaries.

## Long-form delivery specification

| Property | Target |
|---|---|
| Duration | 15–25 minutes per language version |
| Frame | 16:9 landscape |
| Resolution | 1920×1080 |
| Frame rate | Constant 30 fps |
| Video | H.264, yuv420p, MP4, fast-start |
| Audio | AAC, 48 kHz, stereo |
| Narration | Selected references: Kadir Kayışçı (TR); The Global Interpreter (EN). Commercial-use entitlement remains unverified. |
| Music / ambience / SFX | Separate controllable stems |
| Subtitles | Turkish and English selectable tracks in each version |
| Publishing | Manual after owner approval |

Each language version is timed independently. Turkish and English narration durations must not be forced to match.

## Stage documents

- [Long-form master roadmap — 20 stages, start to finish](docs/LONG_FORM_MASTER_ROADMAP.md)
- [Long-form architecture](docs/LONG_FORM_ARCHITECTURE.md)
- [Stage 3 — approved voice standard](docs/STAGE_3_VOICE_STANDARD.md)
- [Stage 4 — voice direction and pronunciation standard](docs/STAGE_4_VOICE_DIRECTION.md)
- [Stage 5 — long-form script completion report](docs/STAGE_5_SCRIPT_REPORT.md)
- [Stage 6 — owner voice prototype action](docs/STAGE_6_OWNER_ACTION.md)
- [Stage 6 — audio intake record](docs/STAGE_6_AUDIO_INTAKE.md)
- [Stage 6 — audio quality-control protocol](docs/STAGE_6_QC_PROTOCOL.md)
- [Stage 7 — visual production system](docs/STAGE_7_VISUAL_PRODUCTION_SYSTEM.md)
- [Stage 7 — asset acquisition checklist](docs/STAGE_7_ASSET_ACQUISITION_CHECKLIST.md)
- [Stage 8 — cinematic motion and transitions](docs/STAGE_8_CINEMATIC_MOTION_SYSTEM.md)
- [Stage 9 — sound design and mix system](docs/STAGE_9_SOUND_DESIGN_SYSTEM.md)
- [Stage 9 — audio asset clearance checklist](docs/STAGE_9_AUDIO_ASSET_CHECKLIST.md)
- [Stage 10 — long-form renderer](docs/STAGE_10_LONG_FORM_RENDERER.md)
- [Stage 11 — bilingual subtitle system](docs/STAGE_11_SUBTITLE_SYSTEM.md)
- [Stage 11 — untimed subtitle draft workflow](docs/STAGE_11_SUBTITLE_DRAFT_WORKFLOW.md)
- [Long-form production workspace](05_VIDEO_SCRIPTS/long_form/README.md)

## Production boundaries

- Build the long-form pipeline separately under `05_VIDEO_SCRIPTS/long_form/`.
- Preserve the existing Shorts renderer and workflows while Shorts are paused.
- Keep research, scripts, storyboards, assets, rights records, narration stems, subtitles, render manifests and QC outputs in a topic-local production package.
- Require at least two independent reliable sources for material factual claims, as specified by the long-form architecture.
- Distinguish documented facts, allegations, interpretations and unresolved theories.
- Record exact asset origins, licenses and commercial-use permissions.
- Label AI-generated reconstructions when viewers could mistake them for authentic evidence.
- Never publish automatically.

## Voice and rights note

The owner has approved Kadir Kayışçı for Turkish and The Global Interpreter for English. On the ElevenLabs Free plan, API generation of these Voice Library voices returned HTTP 402 `paid_plan_required`; the audition samples were generated through the web interface. Voice selection is complete, but current plan terms, commercial-use rights, quotas and full-length generation capability must be checked before production or publication. Do not assume that sample approval grants commercial rights.

## Current execution boundary

This work is limited to Stages 1–11. Stage 7 voice MP3s are not modified, regenerated, replaced, reviewed or committed. Stages 12–20 are not started. Existing renderer code is a later-stage component and its presence does not authorize a render or assembly step.

See [the stages 1–11 execution audit](docs/STAGE_1_TO_11_EXECUTION_AUDIT_2026-12-14.md) and [the current project status](docs/PROJECT_STATUS_2026-12-14.md) for verified deliverables and unresolved owner/licensing gates.
