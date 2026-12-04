# Voice model licensing record — THE UNKNOWN FILES

Last checked: 2026-12-04

This is a project-level evidence record, not legal advice. Keep the exact model card next to every downloaded model. Do not treat the license of the TTS engine as the license of its voice weights.

## Turkish — FreyaTTS-small

- Model ID: `freyavoice/freya-tts`
- Upstream repository: https://github.com/freyavoiceai/FreyaTTS
- Model card: https://huggingface.co/freyavoice/Freya-TTS
- Code and weights: Apache-2.0, as stated by the upstream project.
- Intended project use: local generation of Turkish narration; no voice cloning.
- Required record: model ID, exact downloaded revision if available, Apache-2.0 license URL, provider attribution and SHA-256 of generated WAV.
- Important: the model card describes one synthetic target voice and no reference-audio voice cloning. Listen for pronunciation and disclose synthetic speech where appropriate.

## English — Piper en_US-ljspeech-high

- Voice: `en_US-ljspeech-high`
- Repository: https://huggingface.co/rhasspy/piper-voices
- Pinned revision: `v1.0.0`
- Exact model card: https://huggingface.co/rhasspy/piper-voices/blob/v1.0.0/en/en_US/ljspeech/high/MODEL_CARD
- Model card dataset license: public domain (LJ Speech).
- Training note in the model card: trained from scratch.
- Setup script downloads the ONNX model, JSON config and MODEL_CARD; it refuses to continue if the card does not identify LJ Speech and public domain.
- Keep the model card and generated download manifest beside the model.

## Piper voices not cleared by this project

Do not use `tr_TR-dfki`, `lessac`-derived voices, or another Piper voice merely because a repository page displays MIT or another permissive badge. The Piper maintainers explain that the model card's dataset license does not necessarily describe the full fine-tuning chain, and that the chain must be checked back to the base voice. Their current commercial-use list does not list a Turkish Piper voice. The project therefore uses FreyaTTS-small for Turkish instead of assuming a Turkish Piper voice is commercially cleared.

Piper runtime code is GPL-3.0-or-later. This workflow installs and runs it as a local/CI tool; it does not bundle the Piper executable with the exported videos.

## Required checks before a real release

1. Keep the model card and exact model revision used for the render.
2. Keep the voiceover manifest with model license, license URL, attribution and WAV SHA-256.
3. Do not set `commercial_use_allowed: true` unless the exact upstream license and model card have been checked.
4. Listen to the full Turkish and English tracks and check names, numbers, pronunciation, pacing and audio quality.
5. The render preflight blocks missing voice license URLs and missing explicit commercial-use permission.
6. If the model's provenance or commercial rights become unclear, stop and choose another voice model.

No voice model files are committed to this repository.
