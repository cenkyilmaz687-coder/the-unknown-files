# THE UNKNOWN FILES — Stage 3 Voice Standard

**Status:** COMPLETE — voice character selection and human audition approval  
**Date:** 2026-12-12  
**Scope:** 15–25 minute bilingual long-form documentaries  
**Production focus:** Long-form only. The Shorts pipeline is paused and retained in the repository unchanged.

## 1. Approved narration voices

| Language | Voice | ElevenLabs Voice ID | Owner decision |
|---|---|---|---|
| Turkish | Kadir Kayışçı | `j82ax9yhzfYwq9lDvRWL` | Approved |
| English | The Global Interpreter | `GxCDrXpL3fXbGD8904td` | Approved |

The owner listened to the Turkish and English audition samples and explicitly approved both voices on 2026-12-12. These are the project's fixed narrator choices; do not silently substitute another voice.

## 2. Approved voice character

- Deep, full-bodied mid-low/baritone character.
- Serious, natural, authoritative documentary delivery.
- Measured pace, clear pronunciation and controlled emphasis.
- No exaggerated theatrical delivery.
- Narration must remain intelligible above music, ambience and sound effects.

The English and Turkish samples were auditioned separately. The final long-form scripts must be tested for pronunciation of names, dates, specialist terms and abbreviations before full narration is generated.

## 3. Free-plan/API limitation

The audition notebook can list the two voices through the ElevenLabs API, but attempting API text-to-speech generation for these Voice Library voices on a Free account returns HTTP 402 `paid_plan_required`. This is a plan restriction, not evidence of an invalid API key or an incorrect voice ID.

Both audition samples were therefore generated through the ElevenLabs web interface and approved by the owner. Do not repeatedly retry API generation for these Voice Library IDs on the same Free plan. Do not switch to another voice merely to make the API call succeed.

## 4. Rights and production gates — still required

Stage 3 completion means **voice selection and sample approval**, not blanket clearance for commercial publication or proof that full-length generation is available at no cost.

Before generating full documentary narration or publishing:
- Verify the current ElevenLabs plan's commercial-use rights and attribution requirements for the account and the exact generation method.
- Confirm that the selected voices can be used for the intended YouTube use.
- Confirm available character quota, generation limits and practical full-length export capability.
- Keep paid services disabled unless the owner explicitly approves a paid plan.
- Retain the original approved audition files as production references; do not commit audio binaries to GitHub.

If free-plan terms do not grant the required publication rights, the project must not publish voice-generated material under an assumed license. This does not revoke the owner's voice selection.

## 5. Production implementation

- Turkish narration uses Kadir Kayışçı.
- English narration uses The Global Interpreter.
- Keep the two language narrations independently timed; do not force translations to share the same duration.
- Generate narration in manageable script sections, then assemble and quality-check the complete language-specific track.
- Keep narration, music, ambience and SFX as separate stems until final mix.
- Run pronunciation, pacing, clipping, loudness, silence and synchronization checks on the complete tracks.
- Do not use the Shorts voice pipeline as the long-form renderer.

## 6. Acceptance

Stage 3 is accepted because:
1. A Turkish audition sample was generated, listened to and approved by the owner.
2. An English audition sample was generated, listened to and approved by the owner.
3. The exact voice names and IDs are recorded above.
4. The API Free-plan limitation and remaining rights/production checks are documented.

**Next stage:** Stage 4 — detailed voice style and pronunciation rules, followed by Stage 5 — the 15–25 minute documentary script structure.
