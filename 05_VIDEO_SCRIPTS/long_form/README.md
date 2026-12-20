# THE UNKNOWN FILES — long-form production workspace

**Canonical stage numbering:** `docs/LONG_FORM_MASTER_ROADMAP.md` (20 stages). This roadmap is authoritative; older component filenames such as `STAGE_7_...` do not redefine the production stage sequence.

**Format:** 15–25 minute bilingual documentaries, 16:9, 1920×1080, 30 fps.
**Delivery:** separate Turkish and English narration masters; each master carries Turkish and English subtitle tracks.
**Shorts:** existing Shorts workflow remains separate and unchanged.

## Approved topic order

1. `t92b658` — Wallaby transport evidence on Fordata Island.
2. `t4ff6b5` — ESA Hera observations following NASA's DART impact on Dimorphos.
3. `t4a109e` — CW-LRD-z10, a Little Red Dot candidate at redshift 10.36.

## Topic package structure

Each topic package contains research evidence, Turkish and English scripts, pronunciation guides, script metadata, prototype excerpt, storyboard/shot plans, sound-design cue plan, untimed subtitle drafts, generated-media inventory and exact-file rights-register templates.

Rights-register templates in `assets/rights_register.json` and `audio/audio_rights_register.json` are empty until exact assets and evidence are entered. Empty templates do not mean any asset is cleared.

## Canonical stage status

| Stage | Verified deliverable | Remaining gate |
|---:|---|---|
| 1–2 | Project foundation and bilingual long-form architecture | Routine maintenance and security review |
| 3–4 | **FINAL narrator decision: Murat (TR), Spencer (EN); voice-direction standards complete** | Exact provider IDs, commercial-use entitlement and later narration QC are technical gates only; narrator choice is locked |
| 5–6 | **Complete:** three research packages under the agreed source rule; six scripts passed delegated editorial review on 20 Dec 2026 | Source limitations are documented; voice-generation access/rights and full narration remain separate gates |
| 7 | Existing merged audition samples and technical intake report | HOLD: exact Murat/Spencer profile IDs and rights are not proven; current connected Free workspace has no speech model; no substitute voice used |
| 8 | PARTIAL: three new Runway 16:9 explanatory images are verified; the older 42-image media pack binaries are not accessible | See `docs/STAGES_7_12_EXECUTION_REPORT_2026-12-20.md`; exact-file commercial rights and remaining shot assets still need verification |
| 9 | BLOCKED: no video-generation model is available in the connected Free workspace; prior preview binaries remain unverified | Video access or an approved alternative is required; no motion clips were generated in this execution |
| 10 | BLOCKED: no music or sound-effect model is available in the connected Free workspace; prior loop binaries remain unverified | Audio generation access, exact-file rights and approved narration are required for final mix |
| 11 | PARTIAL: six untimed drafts (792 TR + 841 EN = 1,633 cues) | Translation QA and final SRT timing remain; timecodes require each language's own final narration |
| 12 | PREPARATION ONLY: FFmpeg renderer and manifest tooling exist | Actual TR/EN timelines require narration, approved visuals/motion and sound files; no final video is claimed |

## Media pack

The separate media pack contains 42 original explanatory graphics, three 28-second motion previews, three original score loops and three abstract ambience loops. Graphics are explanatory schematics, not authentic fossils, archaeological photographs, spacecraft imagery, JWST observations or measured spectra. Motion previews are not complete edits. Audio loops are source beds, not final mixes.

Media binaries are not committed to this Public repository. The per-topic `generated_media_register.json` files record the inventory and package reference. An inventory entry is not a licence clearance or owner approval.

## Rights audit

Run the visual rights audit against each topic register:

```bash
python 05_VIDEO_SCRIPTS/long_form/rights_audit.py \
  05_VIDEO_SCRIPTS/long_form/production_briefs/t92b658/assets/rights_register.json \
  05_VIDEO_SCRIPTS/long_form/production_briefs/t4ff6b5/assets/rights_register.json \
  05_VIDEO_SCRIPTS/long_form/production_briefs/t4a109e/assets/rights_register.json
```

The audit fails closed for empty asset arrays and missing topic IDs. A `cleared` record must include exact HTTPS source references, non-placeholder creator/title/licence/evidence/attribution/restrictions, a valid access date, explicit commercial and modification permissions, and an existing local file inside the topic folder. The tool validates record completeness; it does not independently grant or verify a licence.

## Subtitle draft inventory

| Topic | Turkish cues | English cues |
|---|---:|---:|
| Wallaby (`t92b658`) | 264 | 288 |
| Hera / DART (`t4ff6b5`) | 271 | 291 |
| Little Red Dot (`t4a109e`) | 257 | 262 |
| **Total** | **792** | **841** |

All six drafts deliberately keep start/end times null and mark translation review as required. They are not final SRT files. Do not infer timestamps from word counts or estimated runtime; time each language against its own final narration.

## Tooling

- `rights_audit.py` — fail-closed exact-file rights-register validation.
- `subtitle_draft.py` — creates and validates untimed phrase-sized drafts.
- `subtitles.py` — timed SRT creation and validation for when final narration exists.
- `render.py` and related render components are later-stage tooling; their existence does not authorize work on Stages 12–20.

## Delegated execution boundary

Routine editorial preparation, visual planning, subtitle QA and timeline preparation are delegated; do not request repeated owner approvals. Keep Murat (TR) and Spencer (EN) as fixed narrators. Do not fabricate missing binaries, voice IDs, licences or timecodes. No paid service or voice substitution without explicit authorization. Final public release remains subject to the owner's explicit approval.

## 20 Dec 2026 execution update

Three new Runway-generated 16:9 explanatory images have been verified (Wallaby, Hera/DART, CW-LRD-z10). They are illustrative reconstructions, not authentic evidence. See `docs/STAGES_7_12_EXECUTION_REPORT_2026-12-20.md` for exact task/asset IDs, URLs and the current Stage 7–12 gates. The connected Free workspace exposes no speech, video, music or sound-effect generation models; no voice substitution or paid generation was used. Stages 7–12 remain partial/blocked as recorded in the report.


## 20 December 2026 — Continued execution

- Nine generated 16:9 still illustrations now exist across the three topics; see topic-level rights registers and `docs/STAGES_7_12_EXECUTION_REPORT_2026-12-20.md`.
- Subtitle extraction now excludes bibliography/source sections and non-spoken visual-cue directions. Six drafts regenerated: 769 TR + 820 EN = 1,589 untimed cues. Translation QA and audio-based timing remain outstanding.
- Rights status for all generated stills remains `unverified`; no publication clearance is implied.
