# Long-form production workspace

**Active format:** 15–25 minute bilingual documentaries  
**Status:** Stage 5 script packages prepared; Stage 6 short voice prototype is the next owner-approval gate.  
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
- `stage6_voice_prototype.md` — short bilingual sample excerpt for the next owner approval step.

## Current script lengths
| Topic | Turkish words | English words |
|---|---:|---:|
| Wallaby (`t92b658`) | 1,921 | 2,697 |
| Hera / DART (`t4ff6b5`) | 1,888 | 2,582 |
| JWST Little Red Dot (`t4a109e`) | 1,893 | 2,368 |

Word counts exclude headings, source markers and visual cues. At Stage 4 planning speeds, each Turkish script reaches at least 15 minutes when narrated in the lower, measured part of the approved pace range; English scripts have additional runtime margin. Actual generated audio duration must be measured in Stage 6.

## Stage 6 gate

Owner action checklist: `docs/STAGE_6_OWNER_ACTION.md`.
The first prototype is prepared for the first topic in the approved order: Wallaby (`t92b658`). Use the exact approved voices:
- Turkish: Kadir Kayışçı — `j82ax9yhzfYwq9lDvRWL`
- English: The Global Interpreter — `GxCDrXpL3fXbGD8904td`

The ElevenLabs Free-plan API restriction for Voice Library voices remains in force (HTTP 402 `paid_plan_required`). Do not upgrade or substitute voices. Generate the short samples through the web interface using the approved voice entries, if the account's current UI access permits it. Save the model/settings shown by the interface and retain clean, separate TR and EN audio files.

The owner must listen and explicitly approve both samples. Full-length narration remains blocked until that approval. If the account UI no longer allows the approved voices, stop and report the exact restriction; do not purchase a plan or change voices.
