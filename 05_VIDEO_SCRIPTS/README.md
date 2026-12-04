# THE UNKNOWN FILES — Video production system

## Fixed format
- 45–60 seconds, vertical 1080×1920, 30 FPS.
- Türkiye track: Turkish narration and Turkish captions.
- Global track: English narration and English captions.
- Scripts are adapted for each audience, not mechanically translated.
- No automatic YouTube upload or publishing.

## 1. Build the bilingual script pack
After the two-model consensus selects a topic, complete a copy of `production_brief.example.json` and run:

```bash
python 05_VIDEO_SCRIPTS/build_production_pack.py --input approved_brief.json --out production_output
```

Outputs include `script_tr.md`, `script_en.md`, `narration_tr.txt`, `narration_en.txt`, a scene-plan CSV, approved source register and quality checklist.

## 2. Build packs only for two-model consensus topics

Place each completed bilingual production brief at `05_VIDEO_SCRIPTS/production_briefs/<topic_id>.json`. The automation workflow checks that the topic is in the current ChatGPT+Claude consensus queue before building its production pack. You can also run it locally:

```bash
python 05_VIDEO_SCRIPTS/build_selected_production_packs.py --queue topic_selection/manual_evaluations/production_queue/production_queue.json --brief-dir 05_VIDEO_SCRIPTS/production_briefs --out 05_VIDEO_SCRIPTS/production_briefs
```

A brief outside the consensus queue is rejected. Generated packs are saved inside the `production_briefs/<topic_id>/` folders and included in the automation artifact. Add the real scene images, `scene_assets.json` and `voiceover_input.json` to that folder before running the separate render workflow.

## 3. Generate bilingual voiceovers locally\n\nThe current candidate pair is FreyaTTS-small for Turkish and Piper `en_US-ljspeech-high` for English. FreyaTTS-small is published under Apache-2.0; the English LJ Speech voice's model card identifies the source dataset as public domain. Piper voice licensing is model-specific: never use Lessac-derived voices without a separate rights review.\n\nInstall FreyaTTS from its official repository and its listed requirements, install Piper CLI, and download the pinned English voice model files with the project's setup script:\n\n```bash\ngit clone https://github.com/freyavoiceai/FreyaTTS.git FreyaTTS\npython -m pip install -r FreyaTTS/requirements.txt\npython -m pip install piper-tts\npython 05_VIDEO_SCRIPTS/download_voice_models.py --out models\n```\n\nDownload the English model files from the official `rhasspy/piper-voices` repository. Copy `VOICEOVER_INPUT.example.json`, paste the final narration texts and run:\n\n```bash\npython 05_VIDEO_SCRIPTS/generate_mixed_voiceovers.py --input voiceover_input.json --out audio --freyatts-path FreyaTTS\n```\n\nBoth tracks must be 45–60 seconds. The script records model licenses and hashes. Model license metadata is not a substitute for checking the exact model card and training chain.\n\nThe older all-Piper adapter remains available only for models whose exact commercial-use rights have been confirmed. See [VOICE_MODEL_LICENSING.md](VOICE_MODEL_LICENSING.md) for the current model evidence and excluded voice families.\n\n## 5. Generate and review synchronized captions
Install Piper and FFprobe on the production computer. Download only voice models whose exact model license permits the intended commercial use. Model licenses differ; do not assume the Piper engine license covers each voice model.

Copy `VOICEOVER_INPUT.example.json` to a working folder, add the actual model files, paste the approved narration text, and record the model's exact license URL and attribution. Set `commercial_use_allowed` to `true` only after verifying the model's license.

```bash
python 05_VIDEO_SCRIPTS/generate_voiceovers.py --input voiceover_input.json --out audio
```

The adapter creates separate Turkish and English WAV files plus a hash-and-license manifest. It calls a local Piper executable; it does not send scripts to a cloud API. Both tracks must be 45–60 seconds. If a model's commercial rights cannot be confirmed, this step stops.

## 4. Generate and review synchronized captions
After both final voice tracks exist, generate draft captions locally with faster-whisper (CPU mode works; the first run downloads the selected model):

```bash
python -m pip install faster-whisper
python 05_VIDEO_SCRIPTS/transcribe_captions.py --tr-audio audio/voiceover_tr.wav --en-audio audio/voiceover_en.wav --out captions --model small --device cpu --compute-type int8
```

This creates `captions_tr.srt`, `captions_en.srt` and a transcription manifest containing audio hashes. The tool uses speech recognition on the actual final audio, so timing is generated from speech rather than guessed manually. Automatic recognition can mishear names, numbers and technical terms: listen to both tracks and correct every SRT before rendering. The manual timing-based `prepare_captions.py` path remains available.

```bash
python 05_VIDEO_SCRIPTS/prepare_captions.py --input caption_timings.json --out captions
```

This writes `captions_tr.srt` and `captions_en.srt`. Timing generation is not automatic speech recognition; a human must synchronize and proofread the captions.

## 6. Prepare visual assets
Use the production queue's `VIDEO_ASSET_PLAN.md` as the scene brief. Copy `SCENE_ASSETS.example.json` to the topic folder as `scene_assets.json`; add each real image path, start/end time, source, creator, exact license URL, attribution and explicit commercial-use permission. The `build_render_manifest.py` script creates the FFmpeg manifest from this register. Keep all images in the topic folder. AI-generated visuals must not be presented as authentic archival evidence. Missing rights, placeholder values, unverified source URLs and paths outside the folder are rejected.

## 7. Render and verify both MP4s
Create `scene_assets.json` from `SCENE_ASSETS.example.json`, record every scene's actual image path, timing, creator, source, exact license URL, attribution and explicit commercial-use permission. Then build the render manifest automatically with `python 05_VIDEO_SCRIPTS/build_render_manifest.py --input scene_assets.json --out render_manifest.json`. `original:` and `ai_generated:` sources require an internal creation/rights record; a blank, guessed or placeholder license is rejected. The voice license fields are filled automatically from the generated voice manifest.

Ön kontrol (video oluşturmadan):

```bash
python 05_VIDEO_SCRIPTS/render_short.py --manifest work/render_manifest.json --check-only
```

Bu kontrol her sahnenin dosyasını, ticari kullanım hakkını, kaynak/yaratıcı/atıf bilgilerini, ses lisanslarını, SRT zaman kodlarını ve süre uyumunu denetler. Eksik hak kaydı varsa render başlamaz.

Preview:

```bash
python 05_VIDEO_SCRIPTS/render_short.py --manifest work/render_manifest.json --out rendered --preview
```

Render both complete language versions before asking the owner to decide. No pre-production source or topic approval is required.

```bash
python 05_VIDEO_SCRIPTS/render_short.py --manifest work/render_manifest.json --out rendered
```

After rendering, FFprobe checks both outputs for H.264 High / Level 4.1, AAC, 1080×1920, 30 FPS, yuv420p and 45–60 seconds. A failed check blocks successful completion.

## 8. Final quality and manual upload
Deliver both complete MP4s to the owner. The owner watches them and selects which versions to publish. Use `PUBLISHING_CHECKLIST.md` to verify factual accuracy, rights, audio, captions, mobile readability, title, description and channel before manual upload. Upload manually in YouTube Studio. No publishing API is used.


## 9. Run the production workflow on GitHub

After the consensus topic folder contains `voiceover_input.json`, `render_manifest.json`, the approved source register and every licensed scene image, open GitHub Actions → **THE UNKNOWN FILES — Render bilingual Shorts** → Run workflow. Enter the exact topic ID. The workflow generates both voiceovers, transcribes both tracks, validates every source and commercial-use record, renders both MP4s and stores them as a downloadable artifact. It never publishes to YouTube.


The production workflow copies the exact voice model license, URL and attribution from `voiceover_manifest.json` into the render manifest automatically before its rights preflight.
