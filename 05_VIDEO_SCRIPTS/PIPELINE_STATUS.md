# Pipeline status and execution boundaries

## Automated and testable
- Bilingual script pack generation (build_production_pack.py).
- At least one AI-checked reliable source directly supporting a key claim; no second independent source requirement.
- Plain narration text export for both languages.
- Scene-level visual prompt generation (visual_prompts.md).
- Mixed Turkish FreyaTTS-small / English Piper LJ Speech high adapter with per-model commercial-use/license metadata (generate_mixed_voiceovers.py); pinned English model downloader and rights manifest sync added. No actual model files/audio generated yet.
- Turkish and English SRT creation from human-reviewed timing data (prepare_captions.py).
- Optional local faster-whisper transcription of the final Turkish and English voice tracks into timed SRT drafts (transcribe_captions.py); human proofreading remains mandatory.
- Render manifest generation from a checked scene rights register (build_render_manifest.py), strict validation and path containment.
- FFmpeg MP4 rendering for both language tracks.
- Post-render FFprobe verification of dimensions, codecs, profile, frame rate, pixel format and duration.
- Automated unit and synthetic render integration tests in GitHub Actions.

## Human/local prerequisites
- AI research checks source reliability and direct support for important factual claims. Unsupported claims are omitted or clearly labelled uncertain.
- No separate human source approval or owner topic approval is required.
- The GitHub production workflow downloads the pinned English Piper model and loads FreyaTTS-small. The exact model cards and licenses must remain with each output; no voice weights are stored in the repository.
- Voice text must be reviewed and each generated voice track listened to.
- Automatically generated caption text and timings must be listened to and proofread against the actual speech; speech recognition can mishear proper nouns, numbers and technical terms.
- Visual assets must be created or obtained, with real source, creator, exact license URL, attribution and explicit commercial-use permission. The renderer now rejects incomplete visual and voice rights records. Visual prompts are generated, but assets are not downloaded automatically.
- A manual GitHub Actions production workflow is prepared to install FreyaTTS/Piper/Whisper, generate both voiceovers and captions, build the render manifest from `scene_assets.json`, sync voice rights, run the rights preflight, render both MP4s and upload them as an artifact. It requires a completed consensus topic folder with `voiceover_input.json`, `scene_assets.json`, the source register and all licensed images.
- Both complete MP4s are rendered and delivered to the owner. The owner watches and selects which videos to publish.
- YouTube upload remains manual.

## Release gate
A successful CI run proves code and synthetic media tests pass; it does not verify real-world claims or grant asset/voice licenses. The owner makes the publication choice only after receiving and watching completed videos.