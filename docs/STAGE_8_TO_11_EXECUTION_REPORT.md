# THE UNKNOWN FILES — Stages 8–11 execution report

**Updated:** 2026-12-13
**Scope:** All work that can be completed without the Stage 7 narration MP3s or actual music/ambience/SFX files.

## Work completed and verified

### Stage 8 — visual planning and asset preparation
- Three topic visual plans, each with 14 scenes, are present.
- Shot lists and bilingual visual prompts are present for Wallaby, Hera/DART and JWST Little Red Dot.
- Exact-file rights-register templates and asset-acquisition checklist are present.
- CI now reads all three topic motion plans and verifies every shot motion token against the renderer vocabulary.
- **Not complete:** actual visual image/video assets have not been acquired or created, exact-file licences are not cleared, and a media storage location has not been approved. This is a separate non-audio blocker.

### Stage 9 — cinematic motion and graphics
- Shared motion vocabulary, transitions, timing rules, evidence safeguards and topic-specific shot motion plans are documented.
- Still-image camera moves are implemented in the long-form renderer.
- Storyboard token aliases are handled: `SLOW_DOLLY` maps to `SLOW_PUSH`; `MATCH_CUT` is treated as a static hold/edit instruction.
- Complex map/data/timeline/orbit/split/layer/parallax reveals are explicitly required to be pre-rendered video assets. The renderer now rejects these tokens on still images instead of silently showing a static frame.
- **Not complete:** actual animated graphic/video assets still need to be created and rights-cleared.

### Stage 10 — sound design and audio
- Topic-specific sound-design cue maps, mix specification, separate stem model, music sidechain ducking, loudness/true-peak checks and audio rights-register templates are present.
- The actual mixer is implemented.
- **Not complete by design:** no music, ambience or SFX file is marked cleared; no final audio mix can be made until exact audio files and their licences exist. This work is isolated from the visual and subtitle tooling.

### Stage 11 — bilingual subtitles
- Six untimed draft files exist: TR and EN for all three approved topics.
- A structural validator now checks language, draft type, unique cue IDs, cue count, non-empty text, 82-character limit, review flags and unresolved timing.
- The validator rejects timestamps before final narration exists.
- The final SRT generator validates cue duration, overlap, line wrapping and reading speed.
- **Not complete by design:** translation/factual review and final timestamps must be checked against the approved narration independently for TR and EN.

## Engineering corrections made in this pass

- Fixed the renderer's missing scene-duration accounting; timeline totals now include every scene and subtract each dissolve overlap separately.
- Added strict motion/media compatibility validation so complex graphic animation cannot be misrepresented as an image pan or static hold.
- Added compatibility handling for motion names already used in the three storyboards.
- Added CI tests for timeline arithmetic, storyboard motion-token compatibility and pre-rendered graphic requirements.
- Added structural validation for untimed subtitle drafts.

## Verification

- GitHub Actions long-form tooling workflow: **26 tests passed**. All six committed subtitle drafts passed the new structural validator after source URLs were removed from spoken text.
- Run: https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/49043446310
- This verifies code and metadata only. It does not certify actual visual assets, licences, narration, sound files or a finished MP4.

## Remaining gates

1. Stage 7: inspect the two already-generated Wallaby prototype MP3s, complete listening/technical QC and obtain owner approval.
2. Stage 8/9: acquire/create actual visual assets and exact-file rights records; choose an approved place to store media outside the Git source repository.
3. Stage 10: acquire and clear exact music/ambience/SFX files before final mixes.
4. Stage 11: complete human translation/factual review and time both subtitle languages against their own approved final narration.
5. Only after these gates: assemble and render the real bilingual Wallaby pilot.

**Important:** Stage 7 audio waiting must not block work on visual assets, renderer code, subtitle draft validation or other independent tasks. No automatic publishing is enabled.