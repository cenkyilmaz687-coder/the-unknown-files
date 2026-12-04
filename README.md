# THE UNKNOWN FILES

**Her sırrın bir hikâyesi vardır. / Every mystery has a story.**

THE UNKNOWN FILES is an AI-assisted YouTube Shorts research and production project. It operates separate Turkish and global-English publishing tracks.

## Project status

- Candidate discovery, source-candidate search, evaluation, and consensus tooling: implemented.
- ChatGPT candidate shortlist and evaluation package: prepared for the current cycle.
- Independent Claude evaluation: **the only pending model stage**.
- One reliable, directly relevant source is sufficient for each key claim; a second independent source is not mandatory.
- Separate human source approval and topic approval gates: removed. The owner only reviews completed videos and selects which to publish.
- Automatic YouTube upload or publishing: **disabled**. The owner uploads approved videos manually.

The project never treats an RSS item, search result, accessible URL, or model score as proof by itself. Each important factual claim needs at least one reliable source that directly supports it.

## Channel format

| Track | Narration | Captions |
|---|---|---|
| Türkiye | Turkish | English (required) |
| Global | English | Turkish (optional; off by default) |

Target format: 45–60 seconds, 9:16 vertical, strong opening hook, original/adapted narration, synchronized captions, and visuals with documented sources and licenses.

## Repository map

- `00_MASTER_PLAN.md` — project purpose and operating principles
- `01_BRAND_GUIDE.md` — identity and creative direction
- `02_CHANNEL_STRATEGY.md` — Turkish and global channel strategy
- `04_CONTENT_IDEAS.md` — initial topic directions
- `05_VIDEO_SCRIPTS/` — bilingual scripts, visual prompts, local Piper voice generation, SRT preparation, FFmpeg renderer, post-render QC and manual publishing checklist
- `06_VISUAL_ASSETS/` — visual sourcing and licensing rules
- `07_AUTOMATION/` — discovery, source-candidate search and research reports
- `08_ANALYTICS/` — YouTube Studio CSV analysis
- `topic_selection/` — topic schema, scoring, independent evaluations, consensus and production queue
- `docs/` — editorial standards, audit notes and post-Claude runbook
- `.github/workflows/` — automation and test workflows

## Requirements

- Python 3.12
- Python packages: `feedparser`, `pytest` (pytest is for tests)
- FFmpeg and FFprobe for real MP4 rendering and render integration tests
- Internet access for RSS discovery and source-candidate search

Install the Python dependencies:

```bash
python -m pip install feedparser pytest
```

## Run the project checks

Run the complete test suite from the repository root:

```bash
PYTHONPATH=topic_selection python -m pytest -v --import-mode=importlib
```

The dedicated test-suite workflow installs FFmpeg and runs the complete test suite. The main automation workflow focuses on discovery/evaluation packaging and production preparation.

## Research and evaluation flow

1. RSS feeds discover possible topics. These are unverified leads only.
2. Source search discovers candidate publications and checks URL reachability. ChatGPT then checks whether at least one reliable source directly supports each key claim; a second independent source is not mandatory.
3. Candidate pool and ChatGPT shortlist are pinned for one evaluation cycle.
4. The exact package hash binds the shared topic set and rubric.
5. ChatGPT and Claude evaluate the same package independently.
6. The consensus tools validate both evaluations, apply vetoes and thresholds, and select up to three eligible topics. They do not pad the list.
7. The production workflow checks that at least one reliable source directly supports each important factual claim; unsupported details are omitted or labelled uncertain.
8. After the two-model consensus selects up to three topics, Turkish and English scripts, storyboard, voice, captions and licensed visuals are prepared automatically where technically possible.
9. Both complete videos are rendered and delivered to the owner. The owner watches them and chooses which to publish; there is no separate source or topic approval step.
10. The owner manually uploads the selected MP4s.

Detailed sequence: [Post-Claude execution runbook](docs/POST_CLAUDE_EXECUTION_RUNBOOK.md).

## Build a bilingual production pack

For each topic selected by model consensus, complete a copy of `05_VIDEO_SCRIPTS/production_brief.example.json` with real source notes, drafted scripts and licensed asset records.

```bash
python 05_VIDEO_SCRIPTS/build_production_pack.py --input path/to/approved_brief.json --out production_output
```

This creates Turkish and English scripts and narration text, a prefilled voiceover_input.json, a scene_assets.json draft with scene timings, an assets folder guide, scene-plan CSV, approved-source register, visual-generation prompts, quality checklist and packet metadata. It requires at least one AI-checked reliable source that directly supports a key claim. A second independent source and separate human source approval are not required.

## Render a preview

Prepare a render manifest from `05_VIDEO_SCRIPTS/render_manifest.example.json`. Keep all referenced files in the manifest folder. Confirm that both voice tracks and commercial-use voice licenses are recorded. The Türkiye video requires English subtitles; the Global video has no subtitles by default, with Turkish subtitles optional.

```bash
python 05_VIDEO_SCRIPTS/render_short.py --manifest path/to/render_manifest.json --out rendered_videos --preview
```

Render both complete language versions before asking the owner to decide. No pre-production source or topic approval is required. Use `generate_voiceovers.py` with locally installed Piper and individually licensed models to create Turkish/English WAVs; use `prepare_captions.py` to create SRT files from human-reviewed timings. FFprobe verifies each output (1080×1920, 30 FPS, H.264/AAC, 45–60 sec). Complete `05_VIDEO_SCRIPTS/PUBLISHING_CHECKLIST.md` and upload manually. No upload is performed.

## Analyze channel performance

Export real metrics from YouTube Studio into `08_ANALYTICS/performance_template.csv`, then run:

```bash
python 08_ANALYTICS/analyze_performance.py --input 08_ANALYTICS/performance_template.csv --out 08_ANALYTICS/performance_report.md
```

Türkiye and Global results are summarized separately. The tool does not invent missing metrics or connect to a YouTube account.

## Non-negotiable safeguards

- Never invent Claude results or consensus.
- Never invent sources or factual claims; one reliable source must directly support each important claim.
- Never use unlicensed or unclear-rights assets, music, or voices.
- Never present AI-generated imagery as authentic documentary evidence.
- Never publish automatically.
- The owner only makes the publication choice after watching completed videos.
