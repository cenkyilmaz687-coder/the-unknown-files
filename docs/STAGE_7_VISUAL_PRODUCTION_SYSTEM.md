# THE UNKNOWN FILES — Stage 7 Visual Production System

**Status:** VISUAL SYSTEM AND TOPIC PLANNING COMPLETE; asset acquisition/generation and exact-file rights clearance remain outstanding.  
**Scope:** 15–25 minute bilingual long-form documentaries; TR and EN versions use the same factual visual plan but independently timed edits.  
**Format:** 1920×1080, 16:9, constant 30 fps.  
**Boundary:** Shorts pipeline remains untouched. No paid image/video service or paid stock library without explicit owner approval.

## 1. Stage 7 objective

Create a repeatable, rights-safe visual production method that turns an approved script and evidence ledger into a scene-by-scene visual plan. Stage 7 defines what viewers see and how assets are sourced or created. Stage 8 will implement cinematic motion and transitions; Stage 10 will implement the editor/renderer. This document does not claim that any media asset has already been acquired or generated.

## 2. Visual source hierarchy

Use this order for each shot, choosing the most accurate and rights-clear source:

1. **Original explanatory graphics** — maps, timelines, diagrams, charts and typographic cards built from verified data. Prefer these when a graphic communicates the evidence more clearly than illustrative footage.
2. **Primary-source media with explicit reuse rights** — institutional images, research figures, mission imagery or archival material only after the exact file's licence/terms and attribution are recorded.
3. **Public-domain media** — only after verifying the specific asset's public-domain status and any third-party components or restrictions.
4. **Free stock media with a documented licence** — use only the exact asset page and licence applicable at acquisition time; save evidence.
5. **AI-generated illustrative/reconstruction visuals** — for scenes where no authentic image exists, with a disclosure decision recorded. Never generate fake evidence, real-looking fabricated documents, quotations, photographs, fossils, spectra or eyewitness material.
6. **Neutral abstract visualisation** — use when a literal depiction would imply facts not established by the evidence.

A search result, thumbnail, social post, or an institution's general homepage is not proof of permission. Rights are assessed per exact downloaded asset, not per website or provider.

## 3. Required asset record

Every media item must have a record in the topic's `assets/rights_register.json` (or a reviewed equivalent) containing:

- `asset_id`, topic ID, scene IDs and exact local path.
- Asset type: still, video, map, diagram, chart, archival, audio-independent graphic.
- Exact source page and direct asset URL; creator/rights holder; original title/caption.
- Licence name and version, source evidence/screenshot or archived text, access date.
- Commercial-use permission, modification permission, attribution text and any restrictions.
- Whether the asset is authentic evidence, illustrative stock, or AI-generated reconstruction.
- Required on-screen credit and end-credit entry.
- Review status: `unverified`, `cleared`, `restricted`, or `rejected`.

Unknown rights are not treated as cleared. No placeholder, missing source URL or vague “free to use” note may pass the rights gate.

## 4. Scene and shot planning rules

- One scene communicates one narrative purpose; it may contain multiple shots.
- Every shot has a stable ID, script cue, factual purpose, visual description, source class, movement intention, duration estimate, transition intention and disclosure/rights status.
- Change visual information when the narration changes its evidence, location, scale or question. Do not force arbitrary cuts every few seconds.
- Avoid holding one still image across a long paragraph. Break it with relevant details, maps, labels, diagrams or purposeful cutaways.
- Prefer legible maps and evidence graphics over cinematic but geographically misleading imagery.
- Never imply an exact route, person, vessel, tool, date, scale or causal relationship unless the sources establish it.
- Keep recurring subjects, places, props, colour treatment and graphic language consistent across the Turkish and English versions.
- Text on screen must be concise, correctly spelled and independently checked. Do not place long narration paragraphs on screen.
- The visual plan is shared across languages; shot timings are resolved separately against each approved narration in later stages.

## 5. Visual categories and labels

| Code | Category | Use |
|---|---|---|
| `MAP` | Original map / geography graphic | Location, distance, changing coastlines; show uncertainty explicitly |
| `EVIDENCE` | Authentic research image or object | Only exact, rights-cleared source material |
| `DIAGRAM` | Original explanatory diagram | Process, anatomy, orbital geometry, instrument layout |
| `DATA` | Chart, spectrum, timeline or measured values | Preserve labels, units, axes and source |
| `ARCHIVE` | Historical/archival footage or photo | Must be authentic and rights-cleared |
| `STOCK` | Licensed illustrative footage/still | Must not masquerade as evidence |
| `AI-ILLUSTRATION` | Generated conceptual visual | Clearly label/contextualise where confusion is plausible |
| `TYPOGRAPHY` | Title, date, key term, question | Minimal and readable |
| `NEUTRAL` | Abstract texture/light/shape | Use when literal depiction would overstate knowledge |

## 6. AI reconstruction and factual integrity

AI visuals may illustrate an unknown environment, broad historical setting or conceptual process. They must not:
- Depict a specific real person as if their identity or appearance is known.
- Invent an archaeological artefact, fossil, document, photograph, mission photograph, scientific spectrum or data point.
- Add unverified clothing, technology, architecture, vessel design or exact geography as historical fact.
- Reconstruct an event in a way that could be mistaken for genuine archival footage.
- Alter a real source image or research figure in a way that changes its evidentiary meaning.

Where a viewer could reasonably mistake an AI scene for authentic footage, include a clear on-screen label such as **“AI-generated illustration” / “Yapay zekâ ile oluşturulmuş temsili görsel”** and an appropriate description/credit. A disclosure label does not cure a misleading factual depiction; the shot itself must still be defensible.

## 7. Original graphics standards

- Maps: cite the geographic dataset/source; distinguish modern coastlines from palaeogeographic reconstructions; label approximate distances; use dashed/uncertain paths only when a route is hypothetical.
- Timelines: show date ranges as ranges, not falsely precise points.
- Scientific graphics: reproduce only values and axes supported by the cited paper or mission data; label any simplification as schematic.
- Comparative diagrams: keep scale honest or mark “not to scale”.
- All graphic source data and the editable source file must be retained in the topic package.

## 8. Naming and package structure

For each topic:

```text
production_briefs/<topic_id>/
  storyboard/
    visual_plan.md
    shot_list.csv
    visual_prompts_tr.md
    visual_prompts_en.md
  assets/
    images/
    video/
    maps/
    graphics/
    rights_register.json
```

Use stable IDs such as `WAL-S001`, `HER-S001`, and `LRD-S001`; shot IDs append `-SH01`, `-SH02`. Never rename an asset silently after it is referenced in a manifest.

## 9. Acceptance gates

A topic's Stage 7 visual plan passes only when:
- Every script chapter and major claim has a visual treatment or a deliberate neutral/no-literal-visual decision.
- Every proposed authentic evidence image has a source and rights-verification task.
- Every AI illustration has a prompt brief, factual constraints and disclosure decision.
- Maps, diagrams and data graphics identify their underlying sources.
- Unknowns and competing interpretations are visually distinguished from established facts.
- No visual implies a claim stronger than the evidence ledger.
- The owner can review the plan before any expensive or irreversible asset production.

**Important:** Stage 7 planning completion does not mean all assets are licensed, generated or approved. Asset-level rights checks and owner review remain mandatory.

## 10. Stage 7 completion

The reusable visual system and topic-specific visual plans for the three approved topics are documented. Actual media sourcing/generation, per-asset clearance and final visual approval are not yet complete.

**Next:** Stage 8 — implement cinematic movement, camera simulation, shot continuity and transitions without changing the Shorts pipeline.


## Asset acquisition execution checklist

The scene-by-scene acquisition and exact-file review procedure is in [Stage 7 asset acquisition checklist](STAGE_7_ASSET_ACQUISITION_CHECKLIST.md). The shared `05_VIDEO_SCRIPTS/long_form/rights_audit.py` tool checks the structure of each topic's rights register and prevents incomplete records from being represented as cleared. Structural success is not a licence verification.
