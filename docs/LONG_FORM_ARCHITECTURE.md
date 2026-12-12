# THE UNKNOWN FILES — Long-form documentary architecture

**Status:** Stages 2–5 complete; Stage 6 prototype files reported generated/downloaded, awaiting binary intake and owner approval; Stages 7–11 system/planning and tooling completed. Real production renders remain gated by narration and exact-file rights.  
**Scope:** 15–25 minute, 16:9 documentary production for the Turkish and Global channels  
**Compatibility rule:** The existing 45–60 second Shorts pipeline remains intact and is not repurposed as the long-form renderer.

**Compatibility rule:** The existing 45–60 second Shorts pipeline remains intact and is not repurposed as the long-form renderer.

## 1. Architecture decision

Build a separate long-form pipeline under `05_VIDEO_SCRIPTS/long_form/`. Reuse proven project components only where their assumptions are format-neutral (rights records, source registers, audio metadata, FFprobe/FFmpeg utilities and general quality checks). Do not change the Shorts renderer's 9:16 dimensions, 45–60 second limits, topic packs or workflows to make them serve long-form.

The long-form renderer consumes a validated, topic-local production package and creates two independent review exports:

- `TR.mp4`: Turkish narration; Turkish and English subtitle files.
- `EN.mp4`: English narration; English and Turkish subtitle files.

Subtitle files are delivered as separate synchronized tracks (SRT and, if needed by the final muxer, WebVTT). The final review export may also offer a configurable burned-in subtitle preview, but the master MP4 must not permanently burn both languages onto the picture.

## 2. Delivery specification

| Property | Long-form target |
|---|---|
| Duration | 15–25 minutes per language version |
| Frame | 16:9 landscape |
| Resolution | 1920×1080 (1080p) |
| Frame rate | Constant 30 fps |
| Video | H.264, yuv420p, MP4, fast-start |
| Audio | AAC, 48 kHz, stereo |
| Narration | One approved native-language voice track per version |
| Music / ambience / SFX | Separate controllable tracks, mixed under narration |
| Subtitles | Turkish and English, independently timed for each version |
| Publishing | Manual only, after owner review and approval |

4K is explicitly deferred. It must not increase the first production's cost or block the 1080p pipeline.

## 3. Proposed package layout

Each approved topic gets its own directory. Existing Shorts topic packs remain where they are.

```text
05_VIDEO_SCRIPTS/
  long_form/
    README.md
    ARCHITECTURE.md
    production_briefs/
      <topic_id>/
        brief.json
        approved_sources.md
        script_tr.md
        script_en.md
        narration/
          narration_tr.txt
          narration_en.txt
          voiceover_input.json
        audio/
          voiceover_tr.wav
          voiceover_en.wav
          music/
          ambience/
          sfx/
        storyboard/
          scenes.json
          shot_list.csv
          visual_prompts_tr.md
          visual_prompts_en.md
        assets/
          images/
          video/
          maps/
          graphics/
          rights_register.json
        subtitles/
          tr_video_tr.srt
          tr_video_en.srt
          en_video_en.srt
          en_video_tr.srt
        render/
          render_manifest.json
          previews/
          final/
        qc/
          automated_report.json
          human_review_checklist.md
```

Generated media and model weights should not be committed to Git unless there is a specific, approved reason. Store media as workflow artifacts or in an explicitly selected storage location. The repository holds scripts, manifests, prompts, metadata, rights records and tests.

## 4. Narration-led timeline and scene model

Narration is the timing authority. The Turkish and English narrations are timed independently; translated versions must not be forced onto one shared duration. The scene plan uses stable scene IDs and semantic cue markers, then resolves those cues against each language's narration timing.

Every scene record must support:

- Stable `scene_id` and ordered chapter/sequence number.
- A narration cue or explicit start/end timing for each language.
- Purpose in the story: hook, context, evidence, competing explanation, conclusion, etc.
- Visual type: generated cinematic shot, licensed footage, archival material, map, diagram, data graphic or typography.
- Shot scale and composition: establishing / wide / medium / close / macro / aerial.
- Camera instruction: static, slow push-in, pull-back, pan, tilt, tracking or parallax; no fake motion that misrepresents evidence.
- Transition in/out and optional on-screen text.
- Asset path, origin, creator, exact license/rights evidence, attribution and commercial-use status.
- Continuity keys for recurring people, locations, objects, wardrobe, lighting and color treatment.
- Disclosure flag where a generated reconstruction could be mistaken for authentic archival or documentary evidence.

A scene may contain several shots. A single still image must not be stretched across a long narration section merely to fill time. The storyboard should use shot changes, purposeful motion, graphics and cutaways at narration beats.

## 5. Audio architecture

Keep audio as separate stems until final mix:

1. Narration (primary; language-specific).
2. Music bed (chapter/scene-specific).
3. Ambience (location/setting-specific).
4. Sound effects and transition accents.

The mix stage must support narration ducking, fades, gain automation, silence detection, clipping/true-peak checks and final loudness measurement. Music and effects must never obscure speech. Every audio asset needs a source/license record and commercial-use clearance. Keep the selected voice tracks language-specific. Stage 3 selected and human-approved the two narration voices; Stage 4 now defines delivery modes, pace, pauses, emphasis, pronunciation dictionaries and chunk continuity. Production generation, commercial-use clearance and final mix remain separate checks. See `docs/STAGE_3_VOICE_STANDARD.md` and `docs/STAGE_4_VOICE_DIRECTION.md`.

## 6. Visual production and cinematic treatment

The long-form visual pipeline must accept both still images and video clips, plus maps, diagrams and evidence graphics. Prompts are shot-specific and describe lens/shot scale, subject, setting, lighting, atmosphere, composition, motion and continuity. Use reference/continuity IDs for recurring subjects and locations.

The renderer applies movement to stills only where it serves the shot (subtle push, pull, pan or parallax). Video clips retain intentional motion and are normalized to the target frame rate and aspect ratio. Transitions are selected per story beat (cut, dissolve, dip-to-black, match cut or designed transition); avoid applying one flashy transition to every scene.

AI-generated reconstructions must be labeled or otherwise clearly contextualized when a reasonable viewer could confuse them with genuine archival footage, real evidence, or an actual photograph. Never fabricate a document, quotation, photograph, witness or source and present it as authentic.

## 7. Research, evidence and rights gates

The long-form package inherits the project's stronger editorial requirement: at least two independent, reliable sources for material factual claims. Source independence and direct claim support must be recorded; two pages repeating the same press release do not count as independent confirmation. Facts, allegations, interpretations and unresolved theories must be visibly distinguished in the script and evidence plan.

A render is blocked if:
- A required source or asset-rights record is missing or still contains a placeholder.
- A commercial-use permission is unknown or not explicitly cleared.
- An asset path escapes the topic directory.
- A required narration, subtitle, scene or audio stem is missing.
- A scene timeline has gaps, overlaps or invalid duration.
- A generated reconstruction is presented as authentic evidence without disclosure.
- The owner has not approved the final video for publication.

## 8. Rendering and validation design

Create a new long-form renderer and manifest validator. Do not add long-form exceptions to `render_short.py` or `build_render_manifest.py`.

The renderer should:
1. Validate the topic package and rights register.
2. Probe all media with FFprobe.
3. Resolve the Turkish and English timelines independently.
4. Build the visual sequence and motion/transition filters.
5. Mix narration, music, ambience and effects for the selected language.
6. attach the two subtitle files as selectable tracks; optionally create a separate burned-caption review copy.
7. Render 1080p MP4 and run post-render checks.

Automated checks must verify duration (900–1500 seconds), 1920×1080, 16:9, 30 fps, H.264, yuv420p, AAC stereo/48 kHz, audio peak/loudness, subtitle presence and monotonic timing, media integrity, rights completeness and no unintended black/silent gaps. Tests must include short synthetic fixtures; do not render a 25-minute file in every unit-test run.

## 9. Workflow boundaries

- Keep the existing Shorts GitHub Actions workflows available and unchanged by the long-form implementation.
- Add a separate manually triggered long-form workflow after the renderer and tests exist.
- The workflow accepts an approved topic ID, validates the package, generates only assets for which an approved engine and rights path exist, renders TR and EN review exports, and uploads artifacts.
- No workflow may publish to YouTube or bypass the owner's final approval.
- Paid services, paid models, paid storage or paid APIs require the owner's explicit approval before use.

## 10. Implementation sequence after this architecture stage

1. Stage 3: **complete** — the owner auditioned and approved Kadir Kayışçı (Turkish) and The Global Interpreter (English). See `docs/STAGE_3_VOICE_STANDARD.md`.
2. Stage 4: **complete** — language-specific voice direction, pacing, pause, emphasis, pronunciation and chunk-continuity rules are documented in `docs/STAGE_4_VOICE_DIRECTION.md`.
3. Stage 5: **complete** — full Turkish and English long-form script drafts, claim-to-source ledgers, pronunciation guides, metadata and prototype excerpts are prepared for all three jointly selected topics. See `docs/STAGE_5_SCRIPT_REPORT.md` and `05_VIDEO_SCRIPTS/long_form/README.md`.
4. Stage 6: **prepared; owner action pending** — the first Wallaby prototype texts and recording instructions are ready in `docs/STAGE_6_OWNER_ACTION.md` and the topic package. Listen to both approved voices and obtain explicit owner approval before full narration.
5. Stages 7–8: **planning complete** — visual system and motion/transition plans are documented; asset acquisition and rights clearance remain open.
6. Stage 9: **system complete** — sound palette, cue plans, mix/ducking targets and rights/QC rules are documented; no audio asset is yet cleared.
7. Stage 10: **renderer implemented** — separate FFmpeg renderer, manifest/rights gates, motion and transition filters, multi-stem mix, two selectable subtitle tracks, post-render QC, tests and manual workflow are present. Real render awaits cleared media and approved narration.
8. Stage 11: **tooling implemented** — bilingual SRT generation/validation and selectable subtitle muxing are present. Final subtitle cues await measured narration and human review.
9. Stage 12 onward: produce one complete TR/EN pilot, perform QC, rights review and owner approval.

## 12. Stage 2 acceptance criteria

Stage 2 is complete when the architecture is documented, the existing Shorts renderer is explicitly protected, the long-form package/timeline/audio/visual/subtitle/render boundaries are defined, and no voice engine or paid service is prematurely selected. This document is a design specification, not a claim that the long-form renderer has already been implemented.


## Stage 7 — visual production system

The visual production rules and first three topic packages are documented in [Stage 7 visual production system](STAGE_7_VISUAL_PRODUCTION_SYSTEM.md). Each topic includes a 14-scene visual plan, shot list, Turkish and English visual-generation briefs, and an asset-rights register template. The plans distinguish authentic evidence from stock, original graphics and AI-generated illustration.

No media asset is presumed licensed or cleared by the existence of a plan. Exact-file sourcing, licence/attribution verification and final visual approval remain required before an asset enters a release edit. No paid asset source is authorized.


## 11. Stage 8 — cinematic motion and transitions

The shared motion vocabulary, 2.5D/parallax restrictions, transition grammar, timing and accessibility rules are defined in [Stage 8 cinematic motion system](STAGE_8_CINEMATIC_MOTION_SYSTEM.md). Each of the three approved topics has a shot-by-shot `storyboard/motion_plan.md` mapping its 14 shots to motion, transition and factual-safety instructions.

Stage 8 is a design/planning completion only. Actual filters, animation, transition rendering, frame-boundary checks and motion QC are implemented and tested in Stage 10. TR and EN edits are timed independently. The Shorts renderer and workflows remain untouched.

**Next stage:** Stage 9 — music, ambience, sound effects and audio mix design.


## Stage 9 — sound design

See [Stage 9 sound design system](STAGE_9_SOUND_DESIGN_SYSTEM.md) and the three topic-local `audio/sound_design.md` cue maps. The separate `audio_mix.py` utility supports stem gain, narration-sidechain music ducking, limiting and loudness normalization. No audio asset is cleared by the cue plan.

## Stage 10 — long-form renderer implementation

The separate renderer is `05_VIDEO_SCRIPTS/long_form/render.py`; it does not import or modify `render_short.py`. It validates path containment, narration length, owner/voice approval, source and asset-level rights, shot timeline, motion/transition tokens, both SRT tracks and audio-stem rights. It produces independent TR and EN 1080p review MP4s with two selectable subtitle tracks. The manual workflow is `.github/workflows/long-form-render.yml`; it has no publishing step. Tests are in `test_long_form_tools.py`.

The three `render/long_form_manifest.example.json` files are intentionally incomplete templates. A real manifest must not be enabled until Stage 6 voice approval, commercial-use entitlement and exact-file visual/audio rights are documented. No real render is claimed.

## Stage 11 — subtitle implementation

`05_VIDEO_SCRIPTS/long_form/subtitles.py` writes and validates UTF-8 SRT from measured timecoded cues, checking overlap, duration, line count, line length and reading speed. The renderer muxes native and alternate tracks as selectable MP4 text tracks. Final subtitle timing and translation review remain editorial gates.
