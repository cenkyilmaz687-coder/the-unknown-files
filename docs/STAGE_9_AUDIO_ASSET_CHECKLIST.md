# Stage 9 — audio asset acquisition and clearance

**Current status:** Sound maps and mix targets are complete. No score, ambience or SFX file is currently cleared.

Each topic now has `audio/audio_rights_register.json`. Use it for music, ambience and effects; keep narration intake and voice commercial-use records separate.

## Required procedure

1. Keep narration, music, ambience and SFX as separate stems.
2. Prefer original audio created for the project or exact files whose licence explicitly permits the intended commercial use and modifications.
3. Record the exact source page, direct asset URL, creator, title, licence/version, captured evidence, access date, commercial-use permission, modification permission, attribution and restrictions.
4. Check the licence for the exact file, not just the provider's homepage or general free-download claim.
5. Keep source audio unchanged; apply gain, ducking, fades and limiting only in the mix stage.
6. Run the register audit:

   ```bash
   python 05_VIDEO_SCRIPTS/long_form/rights_audit.py 05_VIDEO_SCRIPTS/long_form/production_briefs/<topic_id>/audio/audio_rights_register.json
   ```

7. Listen to the actual mix on headphones and a phone speaker; automated loudness results do not replace listening review.

## Factual sound policy

Do not add fabricated historical activity, animal capture, rowing, spacecraft telemetry, alarms, explosions, distress or other effects that imply an event was recorded. Generic ambience must not be represented as a field recording from the exact location. Music must not make a disputed interpretation sound established.

## Release gate

Only exact-file cleared audio assets may enter the release mix. No paid sound library or subscription is authorized. A passing register audit checks structure only; it does not independently verify the licence.
