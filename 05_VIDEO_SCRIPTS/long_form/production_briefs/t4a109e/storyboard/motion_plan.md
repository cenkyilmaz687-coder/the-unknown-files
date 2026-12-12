# JWST Little Red Dot — Stage 8 Motion Plan

**Topic:** `t4a109e` | **Prefix:** `LRD`  
**Rule:** Separate the 2025 photometric candidate from the 2026 spectroscopic redshift measurement of 10.36. The LRD classification and black-hole interpretation remain unresolved.

| Shot ID | Motion token | Intensity / timing | Transition in → out | Layer policy | Shot-specific guardrail |
|---|---|---|---|---|---|
| LRD-S001-SH01 | SLOW_PUSH | low; 4–6% on conceptual/deep-field image | DISSOLVE → CUT | no_parallax_evidence | Exact JWST target only if verified; no fabricated telescope image |
| LRD-S002-SH01 | TIMELINE_BUILD | low; early universe to present | CUT → CUT | authored_layers_only | Source-backed age/lookback labels; simplified diagram marked |
| LRD-S003-SH01 | FOCUS_HIGHLIGHT | low; locator inset then verified target | CUT → CUT | no_parallax_evidence | Coordinates and target identification must be verified |
| LRD-S004-SH01 | TIMELINE_BUILD | medium; 2025 candidate card | CUT → CUT | authored_layers_only | Photometric candidate, not spectroscopic confirmation |
| LRD-S005-SH01 | LAYER_REVEAL | low; NIRSpec light dispersion schematic | CUT → CUT | authored_layers_only | No fake instrument UI or fabricated raw data |
| LRD-S006-SH01 | DATA_BUILD | medium; axes → source-backed spectrum → z=10.36 | CUT → CUT | no_parallax_evidence | Preserve original axes, uncertainties and figure meaning; hold final result |
| LRD-S007-SH01 | SPLIT_COMPARE | low; emitted vs observed wavelength | CUT → CUT | authored_layers_only | Conceptual explanation, not measured spectrum |
| LRD-S008-SH01 | TRACE_REVEAL | low; highlight sourced spectral feature | CUT → CUT | no_parallax_evidence | Do not invent or smooth spectral points |
| LRD-S009-SH01 | LAYER_REVEAL | low; characteristics appear as checklist | CUT → CUT | authored_layers_only | Classification remains provisional |
| LRD-S010-SH01 | SPLIT_COMPARE | medium; competing models reveal side-by-side | CUT → DISSOLVE | authored_layers_only | Neither interpretation presented as confirmed |
| LRD-S011-SH01 | RANGE_HIGHLIGHT | low; wavelength coverage range | CUT → CUT | authored_layers_only | Preserve actual coverage and missing-line caveat |
| LRD-S012-SH01 | TIMELINE_BUILD | medium; completed vs planned observations | CUT → CUT | authored_layers_only | Planned observations never styled as completed |
| LRD-S013-SH01 | SLOW_PULL | low; single object to broader research question | DISSOLVE → CUT | authored_layers_only | No unsupported population counts |
| LRD-S014-SH01 | SLOW_PULL | low; return to verified field and redshift label | DISSOLVE → DIP_TO_BLACK | no_parallax_evidence | Measurement does not establish source identity |

**Language timing:** Spectrum labels and redshift value remain on screen long enough to read in both languages. Re-time all builds independently; do not animate the spectrum itself or distort its axes.

**Continuity:** Keep the same redshift typography, wavelength colour convention and evidence-status labels throughout. The cosmic setting may be cinematic; scientific data remains static and source-faithful.
