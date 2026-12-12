# THE UNKNOWN FILES — Stage 10 Long-Form Renderer

**Status:** Separate long-form FFmpeg renderer, manifest validation, automated tests and manual workflow implemented. Timeline duration accounting and storyboard motion validation were corrected and covered by CI. Actual programme renders remain blocked until narration approval, exact assets and rights are supplied.
**Boundary:** This renderer lives under `05_VIDEO_SCRIPTS/long_form/`; it does not import, edit or call the Shorts renderer.

## 1. Runtime

- Python 3.12; FFmpeg and FFprobe installed on the execution host.
- No paid API, cloud rendering service or proprietary dependency.
- 1920×1080, 16:9, constant 30 fps, H.264/yuv420p MP4 fast-start.
- AAC, 48 kHz, stereo.
- TR and EN rendered as separate timelines; no forced duration matching.

## 2. Manifest contract

Each topic contains `render/long_form_manifest.json`. It declares:
- `topic_id`, `owner_final_approval` (must remain false until explicit owner approval).
- `sources_file` and a complete asset-level `rights_register_file`.
- `versions.tr` and `versions.en`: language-specific narration, two subtitle files (native and alternate), scenes and audio stems.
- Every scene has a path, duration, visual type, motion token, transition token and a matching cleared asset ID. Still-image motion is limited to implemented crop moves; complex graphic animation must be supplied as a pre-rendered video asset.
- Every audio stem has path, kind, gain dB and rights-record ID.

Preflight rejects path traversal, missing files, placeholder source/rights records, uncleared commercial use, unapproved voice status, absent subtitles, unknown motion/transition tokens and invalid durations. A design document or blank template never counts as clearance.

## 3. Render behaviour

- Stills support static hold, slow push/pull, controlled horizontal/vertical pan and the storyboard alias `SLOW_DOLLY` (normalized to slow push). `MATCH_CUT` is treated as a static hold; it remains an edit instruction rather than a fake camera effect. Video clips are normalized to 30 fps and 1080p. Complex authored reveals (map/data/timeline/orbit builds, split reveals and 2.5D parallax) must arrive as pre-rendered, rights-cleared video assets; preflight rejects these tokens on still images.
- Scene sequence is narration-led. Cut is default; cross-dissolve is used only when explicitly declared.
- Audio is mixed from separate stems. Music is sidechain-ducked under narration; output is limited and loudness-normalized.
- Both subtitle languages are muxed as selectable MP4 text tracks (`mov_text`), not burned into the master picture.
- Output is review media only; no YouTube upload/publish action exists.

## 4. Safety gates

- `owner_final_approval` must be true to render release candidates. Preview mode may be used only after all asset, voice and rights checks pass; it does not bypass those checks.
- `voice_approved` and `voice_commercial_use_allowed` must be true for each version.
- No unverified visual/audio rights, AI reconstruction disclosure gaps or fake scientific evidence.
- No binary audio/video files are committed to Git.

## 5. Tests and limits

The separate long-form test workflow completed successfully: **25 tests passed** (run 49042848892, 0.07 seconds). A later motion-plan compatibility test is being run on the current commit; update this count only after its result is confirmed. Unit tests cover audio-mix gates/ducking, SRT wrapping/overlap/CPS/round-trip, path traversal, owner approval, transition filters, selectable subtitle mapping, controlled pan, per-transition timeline accounting, storyboard motion-token compatibility and pre-rendered-graphic enforcement. A real full-length render still needs a host with FFmpeg plus the cleared media package. The render workflow is manual-only and does not publish.

- [Successful long-form test run](https://github.com/cenkyilmaz687-coder/the-unknown-files/actions/runs/49040769313)

**Completion boundary:** Code and tests are implemented; the first real render is not complete until the owner-approved narration, cleared media and a valid manifest are supplied.
