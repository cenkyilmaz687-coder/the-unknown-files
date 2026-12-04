# THE UNKNOWN FILES

**Her sırrın bir hikâyesi vardır. / Every mystery has a story.**

THE UNKNOWN FILES is an AI-assisted, human-approved YouTube Shorts research and production project. It operates separate Turkish and global-English publishing tracks.

## Project status

- Candidate discovery, source-candidate search, evaluation, and consensus tooling: implemented.
- ChatGPT candidate shortlist and evaluation package: prepared for the current cycle.
- Independent Claude evaluation: **the only pending model stage**.
- Human source approval, owner topic approval, and final video approval: deliberately remain mandatory after model consensus.
- Automatic YouTube upload or publishing: **disabled**. The owner uploads approved videos manually.

The project never treats an RSS item, search result, accessible URL, or model score as editorial proof.

## Channel format

| Track | Narration | Captions |
|---|---|---|
| Türkiye | Turkish | English optional |
| Global | English | Turkish optional |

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

The main GitHub Actions workflow installs FFmpeg, runs the complete tests, then prepares or validates the current model-evaluation handoff. A separate test workflow also runs on relevant pushes.

## Research and evaluation flow

1. RSS feeds discover possible topics. These are unverified leads only.
2. Source search discovers candidate publications and checks URL reachability. It does not verify claims or editorial independence.
3. Candidate pool and ChatGPT shortlist are pinned for one evaluation cycle.
4. The exact package hash binds the shared topic set and rubric.
5. ChatGPT and Claude evaluate the same package independently.
6. The consensus tools validate both evaluations, apply vetoes and thresholds, and select up to three eligible topics. They do not pad the list.
7. A human editor checks source reliability, ownership, independence, and direct support for each factual claim.
8. The owner approves the topic. Scripts, storyboard, voice, captions and licensed visuals are prepared.
9. The owner reviews the final preview and explicitly approves the final render.
10. The owner manually uploads the approved MP4.

Detailed sequence: [Post-Claude execution runbook](docs/POST_CLAUDE_EXECUTION_RUNBOOK.md).

## Build a bilingual production pack

Only after a topic has passed human source review and topic approval, complete a copy of `05_VIDEO_SCRIPTS/production_brief.example.json` with real source notes, approved scripts and licensed asset records.

```bash
python 05_VIDEO_SCRIPTS/build_production_pack.py --input path/to/approved_brief.json --out production_output
```

This creates Turkish and English scripts and narration text, scene-plan CSV, approved-source register, visual-generation prompts, quality checklist and packet metadata. It requires at least two editor-approved independent source domains and blocks incomplete or unapproved source records.

## Render a preview

Prepare a render manifest from `05_VIDEO_SCRIPTS/render_manifest.example.json`. Keep all referenced files in the manifest folder. Confirm that both voice tracks, SRT files and commercial-use voice licenses are recorded.

```bash
python 05_VIDEO_SCRIPTS/render_short.py --manifest path/to/render_manifest.json --out rendered_videos --preview
```

The preview still requires human source approval and owner topic approval. Final render additionally requires `owner_video_approval=true`. Use `generate_voiceovers.py` with locally installed Piper and individually licensed models to create Turkish/English WAVs; use `prepare_captions.py` to create SRT files from human-reviewed timings. FFprobe verifies each output (1080×1920, 30 FPS, H.264/AAC, 45–60 sec). Complete `05_VIDEO_SCRIPTS/PUBLISHING_CHECKLIST.md` and upload manually. No upload is performed.

## Analyze channel performance

Export real metrics from YouTube Studio into `08_ANALYTICS/performance_template.csv`, then run:

```bash
python 08_ANALYTICS/analyze_performance.py --input 08_ANALYTICS/performance_template.csv --out 08_ANALYTICS/performance_report.md
```

Türkiye and Global results are summarized separately. The tool does not invent missing metrics or connect to a YouTube account.

## Non-negotiable safeguards

- Never invent Claude results or consensus.
- Never treat a model score or link check as human source approval.
- Never use unlicensed or unclear-rights assets, music, or voices.
- Never present AI-generated imagery as authentic documentary evidence.
- Never publish automatically.
- Keep the owner as the final release authority.
