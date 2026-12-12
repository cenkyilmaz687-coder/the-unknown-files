# THE UNKNOWN FILES

**Her sırrın bir hikâyesi vardır. / Every mystery has a story.**

THE UNKNOWN FILES is an AI-assisted bilingual documentary project. The active production target is **15–25 minute long-form documentaries** for Turkish and global-English audiences.

## Current production status

- **Active format:** 15–25 minute, 16:9, 1920×1080, 30 fps long-form documentaries.
- **Stage 2 — Long-form architecture:** documented and accepted.
- **Stage 3 — Voice selection:** complete. Turkish: Kadir Kayışçı. English: The Global Interpreter. Both audition samples were approved by the owner.
- **Stage 4 — Voice direction:** complete. Delivery modes, pacing, pauses, emphasis, pronunciation and chunk-continuity standards are documented.
- **Stage 5 — Long-form scripts:** complete. Three jointly selected topics now have full Turkish and English script drafts, research evidence ledgers, pronunciation guides and Stage 6 prototype excerpts.
- **Stage 6 — prototype audio:** the owner reports that the Wallaby Turkish and English MP3 samples have been generated and downloaded; binary intake, technical/listening review and explicit approval are pending.
- **Shorts:** paused for now. Existing Shorts code, workflows and assets remain in the repository; they are not the active production target and must not be deleted or repurposed as the long-form renderer.
- **Publishing:** manual only after owner review. No automatic YouTube upload or publishing.
- **Cost policy:** free tools first. No paid service, model, storage or API plan without the owner's explicit approval.


- **Stage 7 — visual production system:** complete. Reusable visual rules and three 14-scene topic plans, shot lists, TR/EN illustration briefs and rights-register templates are documented. Asset acquisition and exact-file rights checks remain pending.
- **Stage 8 — cinematic motion and transitions:** planning complete for all three topics.
- **Stage 9 — sound design:** complete at system/cue-plan level. Music, ambience, SFX, mix targets and per-topic cue maps are documented; no audio assets have been cleared.
- **Stage 10 — long-form renderer:** separate FFmpeg renderer, manifest/rights/voice gates, transitions, two selectable subtitle tracks, output QC, tests and manual-only workflow are implemented. Its 12 unit tests passed in GitHub Actions. Real renders are blocked pending approved narration and cleared assets.
- **Stage 11 — subtitles:** bilingual SRT authoring/validation tools and track-muxing standard are implemented. Final timed subtitle files remain pending final narration.

## Long-form delivery specification

| Property | Target |
|---|---|
| Duration | 15–25 minutes per language version |
| Frame | 16:9 landscape |
| Resolution | 1920×1080 |
| Frame rate | Constant 30 fps |
| Video | H.264, yuv420p, MP4, fast-start |
| Audio | AAC, 48 kHz, stereo |
| Narration | Kadir Kayışçı (TR); The Global Interpreter (EN) |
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

## Next work

Stage 12 — first long-form test production, once the Stage 6 and asset-rights gates are cleared. Stages 6, 7, 9 and 11 now also include preflight automation/checklists; real media intake, asset clearance and final timing remain gated. Stage 6 remains an independent release gate: the two already-generated Wallaby prototype MP3s still require binary intake, technical/listening QC and explicit owner approval before full-length narration. Before full generation, verify commercial-use rights, attribution requirements, account quota and full-length generation access. The first complete pilot must be tested before scaling production. The long-form preflight suite now has 18 passing unit tests; this validates tooling only, not a completed render or cleared media.


## Stages 8–11 execution report

See [the current execution report](docs/STAGE_8_TO_11_EXECUTION_REPORT.md) for completed engineering work, verified tests and remaining asset/audio gates.
