# THE UNKNOWN FILES — Stage 4 Voice Direction & Pronunciation Standard

**Status:** COMPLETE — production voice character and language-specific delivery rules documented  
**Date:** 2026-12-12  
**Scope:** 15–25 minute bilingual long-form documentaries  
**Approved voices:** Turkish — Kadir Kayışçı (`j82ax9yhzfYwq9lDvRWL`); English — The Global Interpreter (`GxCDrXpL3fXbGD8904td`)  
**Precedence:** This document extends, but does not replace, the approved voice choices in [Stage 3](STAGE_3_VOICE_STANDARD.md).

## 1. Creative direction

The narration should feel like a premium investigative documentary: composed, intelligent, credible and quietly compelling. The narrator guides the viewer through evidence rather than performing a dramatic story.

The uploaded Göktürkler documentary is a **creative reference for documentary delivery only**. Its narrator's identity, exact voice, phrasing, signature cadence and any recording characteristics must not be copied or cloned.

### Fixed character
- Deep, full-bodied mid-low/baritone impression, as heard and approved in the audition samples.
- Serious, calm, natural and authoritative.
- Warm enough to remain approachable; never cold, robotic or artificially ominous.
- Controlled curiosity and restrained dramatic emphasis.
- Clear consonants and complete word endings.
- Consistent identity across chapters and regenerated chunks.

### Never use
- Trailer voice, shouting, exaggerated gravitas or melodramatic whispers.
- Artificially low pitch, forced rasp, theatrical menace or constant suspense.
- Sales-presentation enthusiasm, newsreader urgency or conversational slang.
- A monotonous delivery in which every sentence has the same pitch and stress.
- Dramatic emphasis that makes an allegation or theory sound proven.

## 2. Narrative delivery modes

The script must mark the intended delivery mode at paragraph or scene level. These are performance directions, not new voices.

| Mode | Delivery | Use |
|---|---|---|
| HOOK | Focused, quietly intriguing; slightly firmer emphasis on the central question | Opening question and first promise to the viewer |
| FACT | Neutral, steady, precise; no emotional colouring that changes the claim's meaning | Dates, records, measurements, established facts |
| EXPLAIN | Patient and clear; slightly more space around complex ideas | Context, science, chronology and technical explanations |
| TENSION | Restrained, slower only where the evidence or narrative genuinely warrants it | Unresolved contradiction, discovery or meaningful uncertainty |
| CONTRAST | Distinguish competing accounts through phrasing and pauses, not character acting | Witness account versus official record; theory versus evidence |
| RESOLVE | Calm, deliberate and conclusive without pretending uncertainty has disappeared | Findings, limits of evidence and closing reflection |

A delivery-mode change must be motivated by the content. Do not label every paragraph TENSION.

## 3. Pace and pause standard

These are initial editorial targets for script timing, not claims about the measured speed of either approved sample and not locked provider/API slider settings.

| Language | Planning pace |
|---|---:|
| Turkish | 115–135 words per minute |
| English | 125–145 words per minute |

Rules:
- Prefer the lower half of the range for dense evidence, unfamiliar names and technical explanations.
- Use the upper half only for simple connective narration; never rush to hit a duration.
- Let Turkish and English versions find their own natural duration. Never speed up one language to force matching runtimes.
- Recalculate timing from the generated audio in Stage 6; actual speech duration overrides word-count estimates.

Suggested pause defaults:
- Comma / short clause boundary: 0.20–0.35 seconds.
- Full stop / completed thought: 0.45–0.70 seconds.
- Paragraph or scene transition: 0.70–1.10 seconds.
- Major reveal or deliberate evidence contrast: 1.00–1.60 seconds, used sparingly.

These are editing intentions. The final pause must sound natural in the generated sample; do not insert silence mechanically after every punctuation mark.

## 4. Emphasis, pitch and emotional control

- Emphasize meaning-bearing words, not every noun, adjective or sentence ending.
- Usually one primary emphasis per sentence is enough; a second is allowed only for a clear contrast.
- Use a modest pitch contour to distinguish questions, explanations and conclusions.
- Keep the baseline composed. The narration should not sound excited simply because the subject is mysterious.
- Slow down slightly before a genuinely important fact, then leave room after it.
- Do not use a dramatic pause to imply a causal link that the sources do not establish.
- Avoid repeated downward sentence endings that make the entire programme sound artificially grave.
- Never dramatize victims' suffering, speculate about a real person's thoughts, or turn uncertainty into insinuation.

## 5. Turkish pronunciation and text preparation

- Use standard, contemporary Turkish pronunciation and natural Turkish word stress.
- Preserve Turkish characters (ç, ğ, ı, İ, ö, ş, ü) in the source script.
- Write dates, times, decimals, percentages, measurements and large numbers in the form that should be spoken whenever digit reading could be ambiguous.
- Expand an abbreviation at first mention; use the spoken form consistently thereafter.
- For foreign names and specialist terms, add a pronunciation entry before voice generation. Do not rely on a guessed Turkish phonetic spelling.
- Keep sentence structure natural for spoken Turkish. Avoid long chains of subordinate clauses and literal English syntax.
- Do not add phonetic spellings to the visible subtitle/script. Store them only in the pronunciation guide or provider-specific speech input.

## 6. English pronunciation and text preparation

- Preserve the accent and pronunciation character of the approved English audition sample. Do not impose an American or British accent unless the sample itself clearly establishes one.
- Use consistent English spelling conventions within a script; do not mix variants without a reason.
- Write dates, times, decimals, percentages, measurements and large numbers unambiguously for speech.
- Expand abbreviations at first mention and keep the spoken form consistent.
- Add pronunciation entries for personal names, place names, historical terms, scientific vocabulary and non-English words.
- Prefer natural spoken English over literal translation from Turkish. Keep sentence length comfortable for narration.
- Do not alter the visible script or subtitles to accommodate a TTS engine's pronunciation workaround.

## 7. Pronunciation dictionary — required per topic

Before generating a Stage 6 prototype, prepare a topic-specific pronunciation list. Each entry must contain:

| Field | Requirement |
|---|---|
| `term` | Exact spelling in the approved script |
| `language` | `tr` or `en` |
| `context` | Person, place, acronym, date, scientific term, etc. |
| `intended_pronunciation` | Verified spoken form; IPA may be added when useful |
| `verification_source` | Reliable source for the name/term's pronunciation, where available |
| `tts_override` | Optional engine-specific phonetic input; never replace the canonical script |
| `status` | `verified`, `needs_review` or `not_applicable` |

Rules:
- Do not invent a pronunciation when sources disagree or the reading is unknown. Mark it `needs_review`.
- Keep the same name pronounced consistently in both languages, while allowing each language's established pronunciation.
- Verify names, dates, abbreviations and technical terms in the actual generated audio.
- If the TTS engine mispronounces a term, correct only the speech-input layer and preserve the canonical script and subtitle spelling.

## 8. Chunking and continuity

- Generate by complete paragraph or coherent narration section, not arbitrary character counts.
- Do not split a person's name, number, abbreviation or syntactic phrase across chunks.
- Keep the same approved voice ID and documented generation configuration for every chunk in a language.
- Maintain a short context note for each chunk so the emotional state does not reset between files.
- Use deliberate inter-paragraph gaps; do not add crossfades that blur consonants or create audible pumping.
- Record chunk order, source-script range, voice ID, engine/model, settings, file hash and pronunciation overrides.
- Re-listen to joins between chunks as well as each chunk individually.

## 9. Provider settings and rights boundary

No exact ElevenLabs stability, similarity, style, speed or speaker-boost value is approved by this stage. The values in the historical audition notebook are code defaults, not verified settings from the web-generated samples the owner approved. Do not present them as calibrated settings or copy them blindly into production.

The approved voice IDs remain fixed. Stage 3 records that API generation of these Voice Library voices on the Free plan returned HTTP 402 `paid_plan_required`. Do not repeatedly retry the same blocked API route, silently substitute voices, or enable a paid service. Before production, verify current account access, generation limits and commercial-use terms as required by Stage 3. Voice-direction approval does not grant a licence.

## 10. Stage 6 prototype acceptance checklist

The first short narration prototype must be generated from an approved script excerpt and checked separately in Turkish and English.

- [ ] Correct approved voice ID used for each language.
- [ ] Voice remains recognizably consistent with the owner's approved audition.
- [ ] No robotic, rushed, theatrical or monotonous delivery.
- [ ] Pace is comfortable and within the planning range where practical.
- [ ] Sentence and paragraph pauses sound intentional.
- [ ] Names, dates, numbers, abbreviations and technical terms are correct.
- [ ] No clipped words, swallowed endings, repeated words or unexplained silence.
- [ ] The delivery modes match the script's factual/emotional purpose.
- [ ] Turkish and English are independently timed and sound natural.
- [ ] Owner listens to and approves the prototype before full-length narration.

A failed item blocks full narration until corrected. The owner approval gate remains at Stage 6; Stage 4 does not authorize full voice generation.

## 11. Stage 4 completion

Stage 4 is complete because:
1. The approved Turkish and English voices are carried forward without substitution.
2. A shared creative direction and six content-driven delivery modes are defined.
3. Language-specific pace, pause, emphasis and pronunciation rules are documented.
4. A required per-topic pronunciation dictionary and chunk-continuity procedure are defined.
5. Provider-setting assumptions and the existing Free-plan/API limitation are explicitly separated from approved voice decisions.
6. The Stage 6 prototype and owner-approval gate are preserved.

**Next stage:** Stage 5 — 15–25 minute bilingual documentary script structure.
