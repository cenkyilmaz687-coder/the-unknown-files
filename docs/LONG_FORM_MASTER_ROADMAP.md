# THE UNKNOWN FILES — Long-form Production Master Roadmap

**Scope:** End-to-end production of 15–25 minute, 16:9, 1080p bilingual documentaries for the Turkish and English channels.
**Delivery:** Two independent masters (TR narration and EN narration); each master has selectable Turkish and English subtitle tracks.
**Publishing:** Manual only, after explicit owner approval.
**Cost:** Free-first. No paid plan, model, media library, API or storage without explicit owner approval.
**Boundary:** The existing Shorts pipeline remains separate and unchanged.

## Definition of completion

A stage is complete only when its acceptance criteria are met. A plan, prompt, code file or passing unit test does not by itself mean a real asset, finished video or publication is complete.

## 20-stage master plan

| # | Stage | Required work | Acceptance / exit gate |
|---:|---|---|---|
| 1 | Project audit and technical foundation | Audit repository, Shorts boundary, tools, dependencies, source controls, file layout, security and free/paid constraints. | Baseline documented; long-form changes isolated; no destructive Shorts changes. |
| 2 | Long-form architecture | Define output specifications, topic package, bilingual timeline, separate stems, assets, subtitles, render manifests, QC and approval gates. | Architecture and folder contracts documented. |
| 3 | Voice selection | Audition and select Turkish and English voices; record IDs and constraints. | Owner-approved voice identity for each language. |
| 4 | Voice direction and narration standard | Define tone, pace, pauses, emphasis, pronunciation, chunking and continuity per language. | Voice direction standards and pronunciation guides ready. |
| 5 | Topic research and evidence | Score topic candidates; prefer two independent reliable sources for material claims; when a second genuinely independent source is unavailable, use one authoritative, directly relevant and verifiable source with the limitation explicitly recorded; distinguish fact, interpretation and unresolved theory. | Topic approved; evidence ledger records source quality and independence; single-source claims are narrowly attributed and uncertainty is explicit; unsupported claims are removed. |
| 6 | Script and editorial package | Write and review full TR/EN scripts, hook, chapter structure, transitions, conclusion, metadata and prototype excerpts. | Both language scripts fact-checked and editorially approved; target runtime plausible. |
| 7 | Voice prototype and full narration | Intake existing prototypes; check file integrity, technical metadata, script fidelity, pronunciation, pace, naturalness and voice match; obtain owner approval; verify commercial rights, quota and full-length access; generate full language-specific narration. | TR and EN prototype approvals recorded; full narration files pass QC; separate voice stems stored safely. |
| 8 | Visual storyboarding and asset acquisition | Create scene/shot plans, prompts and continuity rules; acquire or create visuals; verify each exact file's source, licence, commercial use, modification and attribution; disclose AI reconstructions. | Every planned shot has a usable asset or approved graphic treatment and exact-file rights record. |
| 9 | Cinematic motion and graphics | Implement shot movement, maps, diagrams, data/timeline/orbit builds, transitions and continuity; distinguish genuine source imagery from illustration/reconstruction. | Visual sequence is complete, legible, consistent and factually non-misleading. |
| 10 | Music, ambience and sound effects | Prepare separate music/ambience/SFX stems; record exact-file rights; create topic cue maps; mix under narration with ducking and loudness/true-peak controls. | Every sound asset cleared; TR/EN mixes pass listening and technical QC. |
| 11 | Bilingual subtitle preparation | Prepare TR/EN text drafts, review translation and names/numbers, time each language against its own final narration, validate reading speed and overlap, export separate SRTs. | Both subtitle tracks are synchronized for each language master and pass validation. |
| 12 | Editing and timeline assembly | Assemble narration-led scenes, visuals, motion, transitions, sound stems and language-specific timing in the long-form pipeline. | Complete TR and EN review timelines; no placeholders or missing media. |
| 13 | Render and technical validation | Render 1920×1080, 16:9, 30 fps H.264/yuv420p MP4 fast-start, AAC 48 kHz stereo; probe codec, dimensions, duration, audio, subtitles and integrity. | Both masters render successfully and meet delivery specification. |
| 14 | Editorial and audience QC | Review full videos end-to-end for factual accuracy, pacing, retention, pronunciation, subtitle readability, visual continuity, audio balance, black/silent gaps and disclosure. | Issues logged, corrected and rechecked; independent language reviews complete. |
| 15 | Copyright, source and compliance audit | Recheck every visual/audio asset, licences, attribution, source citations, AI disclosures, music rights, voice commercial terms and platform policy risks. | No unresolved rights or material source issue; evidence archived. |
| 16 | Publishing package | Prepare TR/EN titles, descriptions, chapters, thumbnails, tags, subtitles, credits, source notes, pinned comment and upload checklist. | Two complete, internally consistent upload packages ready. |
| 17 | Owner final approval | Present both full masters, QC reports, rights report and publishing packages to the owner. | Explicit approval for each language version. Rejection returns to the relevant correction stage. |
| 18 | Manual YouTube publication | Owner uploads each approved version, attaches both subtitle tracks, checks language/visibility/thumbnail/description and publishes or schedules manually. | Public/unlisted video links and publication metadata recorded; no automation bypasses approval. |
| 19 | Post-publication monitoring | Check processing, subtitles, playback, copyright claims, restrictions, comments and early audience signals; fix errors with controlled revisions. | No unresolved publication defect; changes and outcomes recorded. |
| 20 | Archive, learn and scale | Archive final masters, source files, hashes, licences, prompts, scripts, subtitles, QC and analytics; update templates and lessons learned before the next topic. | Reproducible production archive and approved improvements; next episode enters Stage 5. |

## Current project status (verified against the repository)

| Stage | Status | What is true now |
|---:|---|---|
| 1 | Complete | Technical baseline and separation from Shorts established. |
| 2 | Complete | Long-form architecture and delivery contract documented. |
| 3 | **FINAL — LOCKED** | The owner-selected narrators are Murat (TR) and Spencer (EN). This voice-selection decision is final and is not open for reconsideration. Exact provider profile IDs and usage entitlements are separate technical checks; they do not reopen voice selection. |
| 4 | Complete as standard | Language-specific voice direction and pronunciation standards documented; application requires later narration review. |
| 5 | **COMPLETE — with recorded source limitation** | The three approved topic research packages and evidence ledgers are complete under the agreed rule: two independent sources where available; otherwise one authoritative, directly relevant, verifiable source with the limitation recorded and cautious attribution. Unsupported claims were narrowed or removed. |
| 6 | **Delegated editorial review complete** | All six TR/EN scripts and three evidence ledgers passed delegated editorial structure review on 20 Dec 2026; source limitations and runtime cautions are recorded. No further routine script approval is requested from the owner. |
| 7 | **BLOCKED — exact profiles, rights and generation access** | Murat (TR) and Spencer (EN) remain fixed. Voice search returned multiple possible matches, none proven to be the auditioned profiles. Connected Free workspace exposes no speech model. No substitute or paid generation was used; full narration and listening QC remain open. |
| 8 | **PARTIAL — nine explanatory images generated** | Three 16:9 AI stills per topic (Wallaby, Hera/DART and CW-LRD-z10) are recorded with task/asset IDs. All are illustrative, not authentic evidence. Exact-file commercial-use rights, local copies, remaining shot coverage and authentic primary-source visuals remain open. See `docs/STAGES_7_12_EXECUTION_REPORT_2026-12-20.md`. |
| 9 | **BLOCKED — video generation unavailable** | Connected Free workspace exposes no video-generation model; documented preview binaries remain unverified and no new motion clip was generated. |
| 10 | **BLOCKED — music/SFX generation unavailable** | Connected Free workspace exposes no music or sound-effect model. No new audio stems were generated; prior loop binaries remain unverified and final mix requires approved narration. |
| 11 | **PARTIAL — six untimed drafts exist** | 769 Turkish + 820 English cues (1,589 total), regenerated without source lists or visual directions. Translation QA and final SRT timecodes remain; timecodes must follow each language's own final narration. |
| 12 | **PREPARATION ONLY** | FFmpeg renderer and manifest tooling exist, but real TR/EN timelines require narration, approved visuals/motion and sound stems. No final long-form master has been rendered. |
| 13 | Not started | Full rendered-video technical validation awaits Stage 12. |
| 14 | Not started | End-to-end editorial QC awaits rendered masters. |
| 15 | Not started | Final exact-file rights audit awaits acquired assets and full narration. |
| 16 | Not started | Upload packages await approved final masters. |
| 17 | Not started | Owner approval of finished videos is mandatory. |
| 18 | Not started | Manual upload only. |
| 19 | Not started | Monitoring begins after publication. |
| 20 | Not started | Archive and improvement cycle follows first release. |

## Current approved topic order

1. Wallaby — `t92b658`
2. Hera / DART — `t4ff6b5`
3. JWST Little Red Dot — `t4a109e`

The first pilot should be Wallaby unless the owner changes the approved order.

## Work separation and execution boundary

The owner has delegated routine editorial, visual-preparation, subtitle-review and timeline-preparation work. Do not request routine stage-by-stage approvals. Keep Murat (TR) and Spencer (EN) as the fixed narrators. Do not invent provider IDs, rights, narration files, asset files, timecodes or finished renders. Final narration-dependent work, final audio mixing and subtitle timecodes require the actual approved audio tracks. Exact-file rights and final public-release approval remain mandatory. Binary media stays outside this Public repository.

## Remaining gates inside Stages 1–11 (excluding audio files)

1. The narrator decision is final: Murat (TR) and Spencer (EN). Verify their exact provider profile IDs, current commercial-use terms, attribution, free quota and full-length access before generating full narration. Never substitute another voice. Keep original audition samples unchanged.
2. Complete exact-file provenance and rights evidence for every visual asset; obtain owner review and source imagery where a schematic is not sufficient.
3. Expand the three motion previews into complete scene-specific visual sequences; previews alone do not pass Stage 9.
4. Complete non-audio sound-design documentation and rights records without modifying or evaluating audio binaries. Final sound mixing remains outside this audio-file-excluded cleanup.
5. Review all six subtitle drafts for translation, names and numbers. Timecodes remain blocked until approved narration is available; do not fabricate timings.
6. Six scripts have passed delegated editorial structure review; no routine owner script approval is required. Prefer two independent reliable sources per material claim; where unavailable, use one authoritative source with a documented limitation and cautious attribution.

These are genuine external-account, source-media and asset-availability gates, not code defects. Complete all independent review, preparation and code work without waiting for routine owner approval; only account access, exact source files, licensing evidence and final release approval remain external gates.

## Existing implementation and test boundary

The long-form renderer, audio mix helper, subtitle generator/validator, audio intake, rights-register audit and subtitle-draft helper are separate from Shorts. Verified on commit 2cbc9cf2bdf6a669f2b5a9d7533ef1392fbd5b51: long-form tooling tests passed 28/28, the full repository test suite passed 288/288, and the automation workflow succeeded. Tests validate code paths and data structures only; they do not certify a finished video, asset licence, voice performance or publication. These tests validate code paths and data structures only; they do not certify a finished video, asset licence, voice performance or publication.

## Project-wide non-negotiable rules

- Never publish automatically.
- Never use paid services without explicit owner permission.
- Never treat a source thumbnail, general website licence or “free download” label as clearance for an exact asset.
- Never present AI reconstructions as authentic evidence.
- Never fabricate documents, data, quotes, scientific imagery or recordings.
- Keep TR and EN narration/subtitle timings independent.
- Keep media binaries out of Git unless a specific storage decision is approved.
- Keep the Shorts pipeline untouched.


## 20 December 2026 — Stages 7–12 execution update

The execution report `docs/STAGES_7_12_EXECUTION_REPORT_2026-12-20.md` records the verified Runway availability check, exact task/asset IDs for three newly generated illustrative stills, ambiguous voice-profile search results, and all remaining gates. The connected Free workspace currently exposes no speech, video-generation, music or sound-effect models. No paid operation or voice substitution was initiated. Do not mark Stages 7–12 complete on the basis of these partial deliverables.


**Additional execution note (20 Dec 2026):** Six more 16:9 conceptual illustrations were generated, bringing the verified still-image total to nine. All nine are entered in the topic-level rights registers as `unverified` pending exact file paths and commercial-use terms. Six subtitle drafts were regenerated after correcting source-list/visual-cue leakage; total 1,589 cues, all still untimed and awaiting translation review. See `docs/STAGES_7_12_EXECUTION_REPORT_2026-12-20.md`.
