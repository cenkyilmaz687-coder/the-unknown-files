# Stage 6 — automated audio intake

The existing Turkish and English prototype MP3s must be attached before their contents can be reviewed. Do not regenerate them solely to satisfy this step.

## New tool

Run from the repository root:

```bash
python 05_VIDEO_SCRIPTS/long_form/audio_intake.py "/path/to/original-prototype.mp3" --out "audio_intake_report_tr.json"
```

The tool is non-destructive. It records file size, SHA-256, container, duration, codec, sample rate, channels and bitrate, then decodes the complete audio stream with FFmpeg. It does not modify or re-encode the source.

## What the report does not prove

Automated metadata cannot establish the selected voice identity, pronunciation, script fidelity, naturalness, clipping perception, narration quality or commercial-use rights. These remain separate technical/editorial/listening/legal checks under `STAGE_6_QC_PROTOCOL.md`.

## Gate

Both original files must pass integrity/decode checks, receive separate Turkish and English listening reviews, and obtain explicit owner approval before full narration. Voice commercial-use entitlement and full-length generation access must be checked independently.
