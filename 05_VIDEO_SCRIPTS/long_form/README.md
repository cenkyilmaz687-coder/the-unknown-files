> **Status correction — 2026-12-14:** This README contains earlier stage notes that are now superseded in places. The canonical current status is [docs/PROJECT_STATUS_2026-12-14.md](../../../docs/PROJECT_STATUS_2026-12-14.md). In particular, 42 visuals, three motion previews, and six original music/ambience source loops have since been created and technically checked; final owner review, full edits/mixes, narration sync and final SRT timing remain open. The two Wallaby prototype MP3s have now been attached and technically inspected; see [Stage 6 audio intake](../../../docs/STAGE_6_AUDIO_INTAKE.md). Do not use older pending-upload statements below as current status.

# Long-form production workspace

**Active format:** 15–25 minute bilingual documentaries  
**Status:** Stage 5 script packages complete. Stage 6 Wallaby TR/EN prototype MP3s are reported generated and downloaded; upload, technical review, listening review and owner approval are pending.  
**Shorts boundary:** The existing Shorts pipeline remains in its original folders and is not used here.

## Approved topic order
1. `t92b658` — 42,000-year-old wallaby transport evidence.
2. `t4ff6b5` — Hera's observations of the DART impact aftermath on Dimorphos.
3. `t4a109e` — CW-LRD-z10, a Little Red Dot candidate at redshift 10.36.

This order follows the exact joint-consensus record. No topic has been substituted.

## Topic package contents
Each topic directory contains:
- `research_evidence.md` — claim-to-source ledger, source independence, caveats and excluded claims.
- `script_tr.md` / `script_en.md` — separate full-length language scripts.
- `pronunciation_guide.md` — terms to verify during prototype listening.
- `script_metadata.json` — measured word counts, pace-based runtime estimates and release gates.
- `stage6_voice_prototype.md` — short bilingual sample excerpt for the owner-approved voice test.

## Current script lengths
| Topic | Turkish words | English words |
|---|---:|---:|
| Wallaby (`t92b658`) | 1,921 | 2,697 |
| Hera / DART (`t4ff6b5`) | 1,888 | 2,582 |
| JWST Little Red Dot (`t4a109e`) | 1,893 | 2,368 |

Word counts exclude headings, source markers and visual cues. At Stage 4 planning speeds, each Turkish script reaches at least 15 minutes when narrated in the lower, measured part of the approved pace range; English scripts have additional runtime margin. Actual generated audio duration must be measured before full narration.

## Stage 6 — current gate

The owner reports that both Wallaby prototype MP3s have been generated and downloaded. Their exact filenames and intake status are recorded in [Stage 6 audio intake](../../../docs/STAGE_6_AUDIO_INTAKE.md).

Approved voices:
- Turkish: Kadir Kayışçı — `j82ax9yhzfYwq9lDvRWL`
- English: The Global Interpreter — `GxCDrXpL3fXbGD8904td`

The ElevenLabs Free-plan API restriction for Voice Library voices remains in force (HTTP 402 `paid_plan_required`). No paid plan or voice substitution is authorized. No regeneration is currently requested.

Remaining steps:
1. Receive both original MP3 files when conversation attachment is available.
2. Inspect technical metadata and file integrity.
3. Compare each full sample with the exact prototype script and Stage 3/4 standards.
4. Present separate TR and EN pass/fail findings.
5. Obtain the owner's explicit approval for both samples.

Detailed references:
- [Owner action and review gate](../../../docs/STAGE_6_OWNER_ACTION.md)
- [Audio intake record](../../../docs/STAGE_6_AUDIO_INTAKE.md)
- [Quality-control protocol](../../../docs/STAGE_6_QC_PROTOCOL.md)

Full-length narration remains blocked until both samples pass review and the owner explicitly approves them. Commercial-use rights, attribution, quota and full-length generation access are separate pre-production checks.

## Audio storage boundary

The Stage 3 voice standard prohibits committing audio binaries to the Git repository. Keep original MP3s unchanged in approved media/artifact storage; record metadata, hashes, review findings and storage references in Git.

## Stage 7 — visual production system

**Status:** Visual system and three topic-specific visual plans are documented. Media acquisition/generation, asset-level rights clearance and owner visual review remain pending.

Shared standard: [Stage 7 visual production system](../../../docs/STAGE_7_VISUAL_PRODUCTION_SYSTEM.md)

Each topic now has:
- `storyboard/visual_plan.md` — scene-by-scene visual intent and factual guardrails.
- `storyboard/shot_list.csv` — stable shot IDs, visual category, movement intent and rights status.
- `storyboard/visual_prompts_tr.md` and `visual_prompts_en.md` — language-specific production instructions.
- `assets/rights_register.json` — empty asset-level rights register template; no asset is currently marked cleared.

Topic plans:
- [Wallaby visual plan](production_briefs/t92b658/storyboard/visual_plan.md)
- [Hera / DART visual plan](production_briefs/t4ff6b5/storyboard/visual_plan.md)
- [JWST Little Red Dot visual plan](production_briefs/t4a109e/storyboard/visual_plan.md)

Stage 7 planning does not mean visuals have been generated or licensed. Every asset must pass exact-source rights review. Stage 8 handles cinematic motion and transitions; the Shorts pipeline remains untouched.


## Stage 8 — cinematic motion and transitions

**Status:** Motion language, transition grammar, timing/safety rules and all three topic-specific 14-shot motion plans are documented. Actual animation and rendering are not claimed; those are implemented in Stage 10.

Shared standard: [Stage 8 cinematic motion system](../../../docs/STAGE_8_CINEMATIC_MOTION_SYSTEM.md)

Topic plans:
- [Wallaby motion plan](production_briefs/t92b658/storyboard/motion_plan.md)
- [Hera / DART motion plan](production_briefs/t4ff6b5/storyboard/motion_plan.md)
- [JWST Little Red Dot motion plan](production_briefs/t4a109e/storyboard/motion_plan.md)

The plans define movement, intensity, transition in/out, parallax policy and factual guardrails per shot. Turkish and English timings remain independent. The existing Shorts pipeline is unchanged.


## Stage 9 — sound design and mix system

**Status:** Shared sound palette, rights/provenance rules, mix targets, ducking workflow and topic-specific cue maps are documented. No score, ambience or SFX asset is marked cleared.

Shared standard: [Stage 9 sound design system](../../../docs/STAGE_9_SOUND_DESIGN_SYSTEM.md)

Topic cue plans:
- [Wallaby sound cue plan](production_briefs/t92b658/audio/sound_design.md)
- [Hera / DART sound cue plan](production_briefs/t4ff6b5/audio/sound_design.md)
- [JWST Little Red Dot sound cue plan](production_briefs/t4a109e/audio/sound_design.md)

## Stage 10 — long-form renderer

**Status:** Separate FFmpeg renderer, manifest validation, rights/voice/owner gates, 1080p output, supported still motion, cut/dissolve/dip-to-black transitions, audio ducking/mix, selectable subtitle muxing, post-render QC and manual workflow are implemented. All 18 long-form unit tests passed in GitHub Actions. No real long-form MP4 has been rendered.

- [Stage 10 renderer specification](../../../docs/STAGE_10_LONG_FORM_RENDERER.md)
- [Renderer source](../../long_form/render.py)
- [Audio mixer source](../../long_form/audio_mix.py)
- [Manual GitHub Actions workflow](../../../.github/workflows/long-form-render.yml)

Each topic has a `render/long_form_manifest.example.json` template. Copy it to `render/long_form_manifest.json` only after the real narration, cleared visual/audio assets, exact rights records, subtitles and approvals are available. The example is deliberately blocked by placeholder values.

## Stage 11 — bilingual subtitle system

**Status:** SRT generation/validation, reading-speed and line-length checks, timing checks and selectable-track muxing are implemented. Final cue timing is pending measured final narration and translation review.

- [Stage 11 subtitle system](../../../docs/STAGE_11_SUBTITLE_SYSTEM.md)
- [Subtitle tool](../../long_form/subtitles.py)
- [Long-form tests](../../long_form/test_long_form_tools.py)

Every TR and EN master carries both language tracks. Keep the separate UTF-8 SRT files for YouTube upload and corrections. The Shorts caption tools remain unchanged.

**Next:** Stage 12 — first pilot production, after Stage 6 voice approval and exact-file media rights clearance.


## Additional preflight tools (Stages 6, 7, 9 and 11)

- Stage 6: `audio_intake.py` records original-file metadata, SHA-256 and full-decode status without modifying the MP3. It cannot replace listening review or rights verification. See [audio intake guide](../../../docs/STAGE_6_MEDIA_INTAKE_TOOL.md).
- Stage 7/9: `rights_audit.py` checks exact-file visual/audio register completeness and blocks structurally incomplete `cleared` records. It does not grant or independently verify licences. See [visual asset checklist](../../../docs/STAGE_7_ASSET_ACQUISITION_CHECKLIST.md) and [audio asset checklist](../../../docs/STAGE_9_AUDIO_ASSET_CHECKLIST.md). Each topic now has an audio rights register template.
- Stage 11: `subtitle_draft.py` creates phrase-sized, untimed text drafts from scripts. Start/end times remain null until final narration exists; output is not an SRT. Drafts now exist for all three topics in both languages (Wallaby: 267 TR / 291 EN cues; Hera/DART: 274 TR / 294 EN; JWST: 260 TR / 265 EN). See [subtitle draft workflow](../../../docs/STAGE_11_SUBTITLE_DRAFT_WORKFLOW.md).
- New automated tests cover these preflight tools. No media binaries are stored in Git; Shorts tooling remains unchanged.
