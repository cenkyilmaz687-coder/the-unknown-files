# THE UNKNOWN FILES — Stage 9 Sound Design & Mix System

**Status:** Sound-design rules, cue vocabulary, topic sound maps and mix/QC specification complete. No music, ambience or SFX asset is acquired, licensed or approved by this document.
**Boundary:** Free/original/verified assets only; no paid libraries or services without explicit owner approval. Shorts audio workflow remains unchanged.

## 1. Mix philosophy

Narration is the primary signal. Music supports structure and emotional continuity without telling the viewer what to believe. Ambience establishes place only when appropriate. Sound effects clarify transitions or a real process; they must not fabricate evidence, impacts, alarms, distress, voices or historical sounds.

Keep four independent stem classes until final mix:
- `narration`: approved language-specific voice track.
- `music`: original or rights-cleared score.
- `ambience`: subtle environmental bed.
- `sfx`: discrete effects with cue IDs.

Do not commit audio binaries to Git. Record metadata, hashes, exact source/license evidence and storage references only.

## 2. Sound palette

| Category | Palette | Restriction |
|---|---|---|
| Documentary bed | restrained low strings, soft pulses, sparse piano/synth texture | No trailer risers or constant suspense |
| Discovery | subtle tonal lift, restrained texture change | Never imply proof beyond evidence |
| Science/explanation | clean, minimal electronic textures | No fake telemetry/beeps presented as real |
| Place | natural wind/water/forest/room tone | Exact location recording only if source is verified; otherwise generic ambience labelled illustrative |
| Transition | short soft whoosh, tonal bridge, low-impact swell | No jump-scare, weapon, explosion or catastrophe accents |
| Silence | intentional negative space | Preserve natural narration pauses; no artificial dead air |

## 3. Loudness and headroom targets

These are project mix targets, not claims about platform normalization:
- Narration: intelligibility first; set narration as reference at unity before final gain staging.
- Integrated programme loudness target: -16 LUFS-I stereo, with a practical tolerance of ±1 LU.
- True peak ceiling: -1.5 dBTP.
- Music under speech: begin around -24 to -30 LUFS short-term relative to programme context; adjust by listening, never by fixed number alone.
- Ambience: normally 6–12 dB below the music bed; lower during dense explanation.
- SFX: brief, controlled and never louder than narration; no clipping.
- Duck music from narration with gentle attack/release; restore between phrases without audible pumping.
- Keep source stems unmodified; apply gain, ducking, fades and limiting only in the mix/render stage.

A loudness meter must report measured integrated LUFS, true peak and loudness range. If the installed FFmpeg build lacks the required measurement filter, report the metric as unavailable rather than inventing it.

## 4. Rights and provenance

Every audio asset record must include:
- Stable `audio_asset_id`, type, exact local path, exact source page/direct URL, creator/rights holder and title.
- Licence name/version, proof captured at acquisition, access date, commercial-use permission, modification permission, attribution and restrictions.
- Authentic recording vs generic stock vs original composition vs AI-generated audio.
- Review status: `unverified`, `cleared`, `restricted`, `rejected`.
- Required on-screen/end credit if any.

Unknown or ambiguous rights block use. A provider's general terms or a search result is not exact-file clearance. No sampled music, recognisable copyrighted melodies, soundalikes or unlicensed stems.

## 5. Topic sound maps

### Wallaby — Fordata / Sahul
- Opening: restrained low tonal bed; let the initial question breathe.
- Island/geography: generic, low-level coastal wind/water ambience only if licensed and not represented as a field recording from the exact site.
- Archaeology/evidence: reduce music; use near-silence under dates, taxa and stratigraphy.
- Competing interpretation: neutral tonal shift, equal treatment for both positions.
- Human transport hypothesis: no fabricated rowing, boat, animal-capture or human activity sound.
- Closing: sparse reflective bed; do not turn the hypothesis into a triumphant conclusion.

### Hera / DART
- Opening: restrained pulse, not a disaster-film countdown.
- Orbital diagrams: subtle synthetic tonal texture; no fake mission telemetry.
- Impact/ejecta explanation: clean, soft transient only if clearly illustrative; no explosion or catastrophic impact sound.
- Measurements and preliminary Hera observations: music reduced or absent while values and caveats are read.
- Closing: calm, measured resolution; never imply Dimorphos was destroyed or Earth was under threat.

### JWST Little Red Dots
- Cosmic scale/context: restrained airy texture, no generic "space laser" clichés.
- Spectra/redshift: clean tonal bed; keep data reading clear.
- Competing black-hole/alternative models: neutral and balanced, no ominous cue that privileges one.
- Unresolved classification: lower the score and leave space for uncertainty.
- Closing: quiet curiosity, not a false scientific reveal.

## 6. Mix workflow

1. Confirm Stage 6 voice sample gate and current commercial-use entitlement before full narration.
2. Acquire/create each score, ambience and effect individually; verify exact-file rights.
3. Build a cue sheet keyed to topic, language-neutral scene ID, asset ID, in/out semantic cue and intended level.
4. Keep TR/EN narration separate; reuse music/ambience only when editorially suitable.
5. Apply music ducking from narration; use fades at scene boundaries and preserve stem alignment.
6. Render a review mix and a stem archive; never overwrite source files.
7. Measure loudness/true peak, inspect clipping/silence, and listen on headphones and phone speaker.
8. Record findings in the topic QC report; owner approval remains mandatory before release.

## 7. Acceptance

Stage 9 planning is complete when the shared rules, topic cue maps, rights schema, mixing targets and QC gates exist. Actual audio asset acquisition, licensing, mix rendering and listening approval remain production tasks. No paid service or owner decision was required for this design work.


## Audio asset intake registers

Each topic now has `audio/audio_rights_register.json`, initially empty and explicitly marked as no assets cleared. Follow the [Stage 9 audio asset clearance checklist](STAGE_9_AUDIO_ASSET_CHECKLIST.md) and run `05_VIDEO_SCRIPTS/long_form/rights_audit.py` against the register before any audio asset is considered for the mix.
