# Pipeline status and execution boundaries

## Automated and testable
- Bilingual script pack generation (build_production_pack.py).
- Two distinct human-approved independent source domains required by the production pack.
- Plain narration text export for both languages.
- Scene-level visual prompt generation (visual_prompts.md).
- Local Piper adapter with per-model commercial-use/license metadata (generate_voiceovers.py).
- Turkish and English SRT creation from human-reviewed timing data (prepare_captions.py).
- Render manifest validation and path containment.
- FFmpeg MP4 rendering for both language tracks.
- Post-render FFprobe verification of dimensions, codecs, profile, frame rate, pixel format and duration.
- Automated unit and synthetic render integration tests in GitHub Actions.

## Human/local prerequisites
- A human editor must verify source independence and claim support and approve the source register.
- The owner must approve the topic before production packaging/render preview.
- Actual Piper model files must be installed locally; each model's license must permit commercial use.
- Voice text must be reviewed and each generated voice track listened to.
- Caption timings must be reviewed against the actual speech; the SRT generator does not perform speech recognition.
- Visual assets must be created or obtained, with real source and license details. Visual prompts are generated, but assets are not downloaded automatically.
- The owner must review both complete MP4s and explicitly approve final rendering.
- YouTube upload remains manual.

## Release gate
A successful CI run proves code and synthetic media tests pass. It does not approve a topic, verify a real-world source, grant an asset/voice license, or approve a finished video for publication.