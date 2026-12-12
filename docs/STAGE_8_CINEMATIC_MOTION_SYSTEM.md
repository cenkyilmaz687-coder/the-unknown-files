# THE UNKNOWN FILES — Stage 8 Cinematic Motion & Transition System

**Status:** MOTION LANGUAGE, TRANSITION RULES AND THREE TOPIC MOTION PLANS COMPLETE. Basic still-image camera moves and renderer-side motion validation are implemented. Complex authored graphic/video assets remain pending.  
**Target:** 1920×1080, 16:9, constant 30 fps; Turkish and English edits timed independently.  
**Boundary:** No changes to the Shorts pipeline. No paid tools or services without explicit owner approval.

## 1. Purpose and boundary

Stage 8 converts each Stage 7 still/graphic/footage shot into a restrained, repeatable camera and transition instruction. It defines *how a shot moves*, not how the final video is rendered. No animation, footage, or licensed asset is claimed to have been created here. Stage 10 will implement these instructions in the separate long-form renderer.

## 2. Motion principles

1. **Narration leads.** Motion begins on the relevant spoken cue and settles before the next important fact; Turkish and English timings are resolved separately.
2. **One dominant movement per shot.** Do not combine push, pan, rotation and parallax merely because they are available.
3. **Slow, purposeful movement.** Default still-image move: 4–8% scale change over the shot; default graphic reveal: 0.6–1.2 seconds. These are starting ranges, not mandatory values.
4. **Evidence is not embellished.** Never animate a real photograph, fossil, spectrum, chart or mission image in a way that adds, removes, relocates or implies motion of evidence. Use a gentle crop/scale move only; preserve source content and labels.
5. **Readability wins.** Data labels, map names, credits and uncertainty notes remain inside safe margins and readable for the full narration beat. Pause motion while a dense value or caveat is being read.
6. **No fake camera claims.** A 2.5D move is a graphic treatment, not real camera footage. Do not simulate an unobserved event as documentary recording.
7. **Continuity over novelty.** Recurring locations, objects, diagrams, typography and motion direction remain consistent.
8. **No motion for motion's sake.** Static is a valid instruction when it protects evidence or comprehension.

## 3. Approved motion vocabulary

| Token | Definition | Use / guardrail |
|---|---|---|
| `STATIC_HOLD` | Locked frame | Evidence, dense charts, key facts |
| `SLOW_PUSH` | Smooth 4–8% scale-in | Establishing image, conceptual illustration |
| `SLOW_PULL` | Smooth 4–8% scale-out | Reveal context / closing |
| `CONTROLLED_PAN_LR` / `CONTROLLED_PAN_RL` | Horizontal crop travel | Wide stills; never move off important subject |
| `CONTROLLED_TILT` | Small vertical crop travel | Tall structures / layered diagrams |
| `PARALLAX_2P5D` | 2–3 depth planes with subtle differential movement | Only assets designed as separable layers; no invented depth in evidence |
| `MAP_REVEAL` | Geographic labels/regions appear in a defined order | Map; no unsupported route/path |
| `ROUTE_TRACE` | A sourced route line draws progressively | Only a documented route; hypothetical routes must be dashed and labelled |
| `ORBIT_TRACE` | Orbital path/relationship is revealed | Diagram only; values and geometry sourced, schematic label as needed |
| `DATA_BUILD` | Chart/axis/series/highlight appear sequentially | Preserve exact data, axes, units and uncertainty |
| `TIMELINE_BUILD` | Dated events reveal in chronological order | Do not imply unverified dates or equal spacing |
| `LAYER_REVEAL` | Diagram/evidence-status layers appear one at a time | Distinguish observed, inferred, modelled, planned |
| `SPLIT_COMPARE` | Two panels reveal for comparison | Balanced competing interpretations |
| `FOCUS_HIGHLIGHT` | Static image with restrained outline/spotlight | Only when highlight does not alter the source meaning |
| `PARTICLE_DRIFT_SCHEMATIC` | Sparse vector particles move on a designed diagram | Conceptual only; never claim direct tracking |
| `FADE_TO_BLACK` | Picture fades to black | Chapter break / serious pause |

## 4. 2.5D and parallax safety

- Separate foreground/midground/background only when each plane can be isolated without inventing missing pixels or factual content.
- Never generatively fill a missing area of an authentic research image, historical photo, map, fossil, spacecraft image or scientific figure and then present it as original.
- Do not rotate or tilt evidence images in ways that crop labels, credits, scale bars or context.
- Keep parallax amplitude subtle: target 1–2% frame travel per plane, with no edge exposure. If a clean crop cannot be guaranteed, use a simple push or static hold.
- AI-generated environments may have depth layers, but remain disclosed where photorealism could mislead.

## 5. Transition grammar

| Transition | Default duration at 30 fps | Appropriate use |
|---|---:|---|
| `CUT` | 0 frames | New evidence, new shot, pace change |
| `MATCH_CUT` | 0–6 frames overlap only if supported by edit | Shape/scale/idea continuity; never imply false physical continuity |
| `DISSOLVE` | 12–18 frames | Time passage, location/era change, reflective bridge |
| `DIP_TO_BLACK` | 8–12 frames each way | Chapter boundary, major uncertainty, emotional pause |
| `GRAPHIC_WIPE` | 8–12 frames | Map/data panel transition when the wipe is part of the graphic |
| `MORPH` | Not a default; avoid | Prohibited for evidence/data; only use between two authored abstract graphic states with no implied physical transformation |

Avoid repeated dissolves, flashy zoom transitions, whip pans, glitch effects, lens flares and impact shakes. Do not add sound accents until Stage 9; transition audio is not part of this stage.

## 6. Timing and motion envelope

- All motion is expressed in frames or seconds at 30 fps; the renderer must convert consistently.
- For a typical 4–8 second shot, use one slow move or one short graphic build. For longer narration, change information with a new shot/graphic beat rather than endlessly moving one still.
- Start a move after the narration cue introduces the subject; complete it before a key label/value must be read.
- Hold a final data state for at least 1.5 seconds after the last element appears, unless the narration requires longer.
- Transition duration is included in timeline accounting; no unintended gaps, overlaps or black frames.
- TR and EN versions share visual intent, not fixed durations. Re-time all moves and transitions against each language's approved narration.

## 7. Screen and motion safety

- Keep essential text, credits and chart labels within a 5% title-safe margin.
- Avoid rapid flashes, strobing, repeated high-frequency movement and sudden full-frame luminance changes.
- No simulated handheld shake for scientific, archaeological or historical evidence.
- Keep movement smooth with ease-in/ease-out; avoid abrupt speed ramps unless narratively necessary.
- A static frame is mandatory when motion would compromise legibility, factual accuracy or rights attribution.

## 8. Shot instruction schema

Each shot's Stage 8 motion plan records:
- `shot_id`, `motion_token`, `intensity`, `duration_rule`, `transition_in`, `transition_out`.
- `narration_sync`: semantic cue; actual timecodes resolved independently per language.
- `layer_policy`: `none`, `authored_layers_only`, or `no_parallax_evidence`.
- `hold_rule`, `factual_guardrail`, and `rights_dependency`.

The topic-specific files in each `storyboard/motion_plan.md` map all 14 Stage 7 shots to this schema. They do not supersede the visual plan, evidence ledger or rights register.

## 9. Renderer integration (implemented safeguards)

The long-form renderer now:
- Reads motion tokens from a validated manifest and rejects unknown tokens; all shot tokens in the three topic plans are checked by CI.
- Renders deterministic 30 fps output; TR/EN scene durations are independently declared and checked against measured narration duration.
- Preserve original image geometry, labels, credits, data and aspect ratio.
- Implements still-image push/pull and controlled pan/tilt moves; complex graphic tokens are rejected on stills and require pre-rendered video assets.
- Apply transitions only where explicitly specified.
- Applies explicitly declared cut/dissolve/dip-to-black transitions. Full motion QC preview and actual graphic assets remain to be completed with the visual media package.
- Leave the existing Shorts renderer/workflows untouched.

## 10. Stage 8 completion

The shared motion language, transition grammar, safety/timing rules and shot-by-shot motion plans for Wallaby, Hera/DART and JWST Little Red Dots are documented. Actual animation and render implementation is deliberately deferred to Stage 10. No owner decision or paid service is required to complete this planning stage.

**Next:** Stage 9 — music, ambience, sound effects and audio mix design.
