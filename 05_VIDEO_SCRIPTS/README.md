# THE UNKNOWN FILES — Bilingual Shorts production

## Fixed format
- 45–60 seconds, vertical 1080×1920, 30 FPS.
- Türkiye version: Turkish narration and Turkish captions.
- Global version: English narration and English captions.
- Scripts are audience-adapted, not mechanically translated.
- No automatic YouTube upload or publishing.

## 1. Build production packs after two-model consensus

Place each completed bilingual production brief at `05_VIDEO_SCRIPTS/production_briefs/<topic_id>.json`. The automation workflow checks that each brief belongs to the current ChatGPT+Claude consensus queue, then creates the bilingual pack in `05_VIDEO_SCRIPTS/production_briefs/<topic_id>/`.

Run the same step locally:

```bash
python 05_VIDEO_SCRIPTS/build_selected_production_packs.py \
  --queue topic_selection/manual_evaluations/production_queue/production_queue.json \
  --brief-dir 05_VIDEO_SCRIPTS/production_briefs \
  --out 05_VIDEO_SCRIPTS/production_briefs
```

The pack contains Turkish and English scripts, narration text, source register, scene plan, visual prompts and a quality checklist. A topic outside the two-model consensus queue is rejected. The automation run includes the generated pack in its artifact.

## 2. Generate Turkish and English voiceovers

Current voice pair:
- Turkish: FreyaTTS-small, code and weights published under Apache-2.0.
- English: Piper `en_US-ljspeech-high`, pinned to Piper voices revision `v1.0.0`; its model card identifies the LJ Speech dataset as public domain and says the voice was trained from scratch.

Install FreyaTTS, Piper CLI and FFmpeg/FFprobe:

```bash
git clone https://github.com/freyavoiceai/FreyaTTS.git FreyaTTS
python -m pip install -r FreyaTTS/requirements.txt
python -m pip install piper-tts
```

Download the pinned English model, config and exact model card into the selected topic folder:

```bash
python 05_VIDEO_SCRIPTS/download_voice_models.py \
  --out 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/models
```

Copy `VOICEOVER_INPUT.example.json` to `voiceover_input.json` in that topic folder. Paste the final Turkish and English narration into the `text` fields. Then run:

```bash
python 05_VIDEO_SCRIPTS/generate_mixed_voiceovers.py \
  --input 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/voiceover_input.json \
  --out 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/audio \
  --freyatts-path FreyaTTS
```

The script creates two WAV files and a manifest with model license details and SHA-256 hashes. Both tracks must be 45–60 seconds. Listen to the full tracks and check names, numbers, pronunciation, pacing and audio quality.

See [VOICE_MODEL_LICENSING.md](VOICE_MODEL_LICENSING.md). Do not assume all Piper voices are commercially cleared: check the exact model card and training chain. No model weights are committed to this repository.

## 3. Generate and review synchronized captions

After both final WAV files exist, install faster-whisper and generate timed SRT drafts from the actual speech:

```bash
python -m pip install faster-whisper
python 05_VIDEO_SCRIPTS/transcribe_captions.py \
  --tr-audio 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/audio/voiceover_tr.wav \
  --en-audio 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/audio/voiceover_en.wav \
  --out 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/captions \
  --model small --device cpu --compute-type int8
```

This creates `captions_tr.srt`, `captions_en.srt` and a transcription manifest. Automatic recognition can mishear proper nouns, numbers and technical terms: listen to both tracks and correct every SRT before rendering. The manual timing-based `prepare_captions.py` route remains available.

## 4. Record visual assets and rights

Use the generated `VIDEO_ASSET_PLAN.md` and `visual_prompts.md` as the storyboard. Copy `SCENE_ASSETS.example.json` to `scene_assets.json` in the topic folder. For every scene, fill:
- Actual image path relative to the topic folder
- Start/end seconds (continuous timeline)
- Real source URL or explicit `original:` / `ai_generated:` record
- Creator, exact license URL, attribution
- Explicit `commercial_use_allowed: true`

Keep every image inside the topic folder. AI-generated visuals must not be presented as authentic archival evidence. The builder rejects missing files, placeholders, path traversal, gaps in the timeline and unconfirmed commercial-use rights.

The source register `approved_sources.md` must contain the real URLs supporting the factual claims.

## 5. Build and check the render manifest

Build the manifest from the scene rights register:

```bash
python 05_VIDEO_SCRIPTS/build_render_manifest.py \
  --input 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/scene_assets.json \
  --out 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/render_manifest.json
```

The workflow copies the exact voice provider, license URL, attribution and commercial-use flag from `audio/voiceover_manifest.json` into the render manifest.

Run a no-render preflight:

```bash
python 05_VIDEO_SCRIPTS/render_short.py \
  --manifest 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/render_manifest.json \
  --check-only
```

This checks both audio tracks, SRT files, source URLs, image files, creator/attribution records, voice and visual licenses, commercial-use flags, path containment and duration alignment. Missing or placeholder rights records block rendering.

## 6. Render both videos

Preview:

```bash
python 05_VIDEO_SCRIPTS/render_short.py \
  --manifest 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/render_manifest.json \
  --out 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/rendered --preview
```

Final render:

```bash
python 05_VIDEO_SCRIPTS/render_short.py \
  --manifest 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/render_manifest.json \
  --out 05_VIDEO_SCRIPTS/production_briefs/<topic_id>/rendered
```

FFprobe verifies H.264 High / Level 4.1, AAC, 1080×1920, 30 FPS, yuv420p and 45–60 seconds. Both completed MP4s are delivered for owner review. The owner chooses which videos to publish.

## 7. Run the GitHub production workflow

After the selected topic folder contains `voiceover_input.json`, `scene_assets.json`, `approved_sources.md` and every licensed image, open GitHub Actions → **THE UNKNOWN FILES — Render bilingual Shorts** → **Run workflow**. Enter the exact topic ID.

The workflow installs the tools, generates both voiceovers, creates and checks captions, builds the render manifest, validates all rights, renders both MP4s and uploads them as a downloadable artifact. It does not publish to YouTube.

Use `PUBLISHING_CHECKLIST.md` for the final factual, rights, audio and mobile-readability review. Upload manually in YouTube Studio.
