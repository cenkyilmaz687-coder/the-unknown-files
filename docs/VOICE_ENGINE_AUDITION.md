# THE UNKNOWN FILES — Voice engine audition (Stage 3)

**Purpose:** Select narration engines only after the owner listens to matched Turkish and English audition samples.  
**Status:** Owner has selected Kadir Kayışçı for Turkish and The Global Interpreter for English as audition candidates. Final approval remains pending matched generated samples.  
**Constraint:** No paid service, voice subscription, or paid GPU is authorized by this document.

## 1. Approved narration target

The owner has approved the uploaded Göktürkler documentary as a style reference, not as a voice to clone.

Target characteristics:
- Deep, full-bodied, preferably mid-low male narration.
- Calm, authoritative and credible documentary delivery.
- Natural phrasing, clear diction and measured pacing.
- Curiosity and restrained dramatic emphasis without trailer-style exaggeration.
- Comfortable listening over a 15–25 minute documentary.
- The uploaded MP4 was recorded through another device; its audio is not a reliable reference for the original recording's exact timbre. Do not treat it as a source voice for cloning.

## 2. Existing setup — do not treat as approved

The previous Shorts pipeline uses FreyaTTS-small for Turkish and Piper `en_US-ljspeech-high` for English. The owner did not like the resulting six voice tracks. They remain legacy Shorts assets, not the approved long-form voice standard. Do not silently reuse them as the long-form default.

The existing `generate_mixed_voiceovers.py` is Shorts-specific: it hardcodes the Freya/Piper pair and validates 45–60 second audio. Do not extend it for long-form or change it in this stage.

## 3. Earlier open-source shortlist (superseded by the owner's newer selection for the first audition)

The Seslen/Kokoro candidates below were researched earlier. They are no longer the first audition pair. Keep the research for fallback only.

## 3A. Reference-driven shortlist

### Turkish — first audition pair

| Candidate | Model information | Why it is shortlisted | Rights / caveat |
|---|---|---|---|
| **Seslen Ege** | Young adult male; described by the model author as deep and warm; UTMOS 3.82 | Closest documented voice description to the requested deep, full-bodied target | Voice weights CC BY-SA 4.0; attribution/share-alike and AI-voice disclosure conditions apply |
| **Seslen Serdar** | Adult male; described as authoritative but friendly; UTMOS 3.46 | Strong alternative for a mature documentary narrator | Same CC BY-SA 4.0 obligations |

Do not select based on UTMOS alone. The owner must listen to both on the same audition text. Seslen runs on CPU via ONNX and offers preset voices and emotion controls; it does not clone a real person.

Official source: https://huggingface.co/seslen-tr/seslen-tts

### English — first audition pair

| Candidate | Model information | Why it is shortlisted | Rights / caveat |
|---|---|---|---|
| **Kokoro am_michael** | American English male preset; model voice grade C+ | First male English candidate to audition for a steady narrator identity | Kokoro weights Apache-2.0; voice still needs subjective listening |
| **Kokoro bm_george** | British English male preset; model voice grade C | Accent alternative for a more formal documentary presentation | Same Apache-2.0 model licence; voice still needs subjective listening |

Kokoro has 82M parameters and multiple English preset voices. The model documentation notes that subjective preference varies and that long utterances may rush; audition in chunks and test pacing. Do not infer that either male preset is deep without listening.

Official model and demo:
- https://huggingface.co/hexgrad/Kokoro-82M
- https://hf.co/spaces/hexgrad/Kokoro-TTS
- Voice catalogue: https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md

### Rejected as first-line options

- FreyaTTS-small and Piper `en_US-ljspeech-high`: retain only as historical baselines because the owner disliked the existing output.
- EMA Lightning: keep as an optional Turkish clarity control only if the first audition pair fails.
- MOSS-TTS-v1.5: do not use for the first trial; 8B parameters and GPU-oriented setup are not aligned with the project's free/low-compute constraint.

## 4. Matched audition script

Use the exact same text for every candidate in the same language. Do not compare different scripts, different punctuation or different audio mastering. Generate a 60–90 second sample per candidate, with no music or effects, normalized to the same playback loudness for fair listening.

### Turkish audition text

> Bazı hikâyeler, tek bir soruyla başlar: Gerçekte ne oldu?
>
> Yıllar boyunca anlatılanlar, belgelerde yazanlarla her zaman örtüşmez. Bir olayın en çok konuşulan açıklaması, mutlaka en doğru açıklaması değildir.
>
> Bu dosyada, önce bilinen gerçekleri birbirinden ayıracağız. Ardından kayıtları, tarihleri ve birbirinden bağımsız kaynakları inceleyeceğiz. Tanık anlatımlarını, doğrulanmış belgelerle aynı şeymiş gibi sunmayacağız.
>
> Çünkü bazen en önemli ayrıntı, herkesin gözünün önünde durur. Bazen de cevap, elimizdeki kanıtların henüz söyleyemediği şeydir.
>
> Şimdi dosyayı açalım. Her sırrın bir hikâyesi vardır.

### English audition text

> Every mystery begins with a question: what really happened?
>
> The stories repeated over the years do not always match what the records actually show. And the most popular explanation is not necessarily the most accurate one.
>
> In this file, we will separate established facts from unanswered claims. We will examine records, dates, and independent sources. An eyewitness account will never be presented as if it were a verified document.
>
> Sometimes the most important detail has been in plain sight all along. And sometimes the evidence simply cannot tell us the answer yet.
>
> Now, let us open the file. Every mystery has a story.

## 5. Owner listening rubric

Listen on the same phone/headphones and at comparable volume. Judge the actual audio, not benchmark scores or model claims.

Score each item from 1 (poor) to 5 (excellent):
- Naturalness: does it sound like a real documentary narrator rather than a robot?
- Authority: calm, confident, credible delivery without exaggerated drama.
- Pacing: appropriate pauses and sentence rhythm; no rushed clauses.
- Pronunciation: Turkish names, foreign names, numbers and technical terms.
- Emotional control: builds curiosity without sounding like a trailer or an advertisement.
- Long-form suitability: would this voice remain comfortable over 15–25 minutes?
- Consistency: does the voice remain stable across paragraphs and regenerated sections?

Reject any candidate with unclear commercial rights, unacceptable pronunciation, or obvious robotic delivery even if its total score is high.

## 6. Stage 3 completion gate

Research and candidate narrowing are complete. Final engine/voice selection is **not** complete until the owner has heard the matched generated samples and approved one Turkish and one English voice.

The current runtime used for this review cannot download the model weights or run the candidate inference services, so no generated MP3/WAV audition files are being claimed. Public sample/demo pages are not a substitute for the same-text matched audition.

Owner decision required after samples:
- one Turkish voice (initial comparison: Seslen Ege vs Seslen Serdar);
- one English voice (initial comparison: Kokoro am_michael vs Kokoro bm_george);
- whether the strongest separate voice in each language is preferred over a shared narrator identity.

Do not mark Stage 3 fully approved, start Stage 4, or generate full-length narration until this approval gate is met.

## 7. Technical integration rules for later stages

- Create a new long-form voice generation module under `05_VIDEO_SCRIPTS/long_form/`; leave `generate_mixed_voiceovers.py` unchanged for Shorts.
- Generate in paragraph/chapter-sized chunks with stable voice settings, deterministic file names, retries and per-chunk hashes.
- Preserve exact script-to-audio mapping and record engine, model revision, voice ID, generation settings, model/voice licence, attribution, commercial-use status and file hash.
- Add pronunciation overrides for proper nouns, acronyms, dates and numbers.
- Rejoin chunks with deliberate pauses and short crossfades; never truncate or pad narration to force both language versions to the same duration.
- Generate a short approval sample first. Full 15–25 minute narration is blocked until the owner approves the sample.
- Never clone a real person's voice without documented permission. A model licence does not grant rights to a speaker's identity or recording.
- Keep the human approval and manual YouTube publishing gate.

## 8. Research notes and source caution

Model benchmark scores are not a substitute for listening. Some model claims are self-reported by their developers and may use different test sets. This document records capabilities and licence statements found in official model cards/repositories; it does not certify legal compliance or guarantee natural-sounding output. Recheck exact model and voice licences at the time of production.


## 9. Owner's updated voice selection — 2026-12-11

The owner has now selected these two catalog voices for the first matched audition:
- Turkish: **Kadir Kayışçı** (JSON2Video catalogue entry previously opened at https://json2video.com/ai-voices/elevenlabs/voices/j82ax9yhzfYwq9lDvRWL/). Candidate voice ID: `j82ax9yhzfYwq9lDvRWL`; the notebook verifies that the ID is accessible to the owner's ElevenLabs account before generation.
- English: **The Global Interpreter** (selected by the owner in the ElevenLabs voice library). The notebook searches the authenticated account's voice list for this exact name and asks for a manual voice ID only if no exact match is found.

These are audition candidates, not yet approved production voices. Use the same short matched script for each selected voice. Generate clean MP3 files with no music, ambience, mastering or effects. The owner listens and approves both before Stage 3 is closed.

### Secure generation procedure

Use `notebooks/stage3_voice_audition.ipynb` in Google Colab. The notebook asks for the ElevenLabs API key through a hidden password prompt; do not paste the key into a notebook cell, GitHub file, chat, or commit. It lists the authenticated account's accessible voices, validates both selected voice IDs, generates one Turkish and one English MP3 with `eleven_multilingual_v2`, and packages them into a ZIP.

The generation request uses the ElevenLabs API and consumes account credits. Check the account's remaining quota and commercial-use entitlement before running. The selected voice being visible in a third-party catalogue does not by itself prove it is available in the user's ElevenLabs account or grant commercial rights. If either voice is inaccessible, stop and report the exact missing voice; do not silently substitute another voice.

### Matched Turkish sample

> Bir dosya açıldığında, ilk karşılaştığımız şey çoğu zaman bir cevap değil, yeni bir sorudur. Yıllar önce yaşanmış bir olayın ayrıntıları, zaman içinde farklı anlatıların arasında kaybolabilir. Bir tanığın hatırladığı, bir gazetenin yazdığı ve resmî kayıtlara geçenler aynı şeyi anlatmayabilir. Bu nedenle duyduğumuz her iddiayı gerçek kabul etmeyeceğiz. Önce belgeleri inceleyecek, tarihleri karşılaştıracak ve birbirinden bağımsız kaynakların ne söylediğine bakacağız. Kanıtların doğruladığı noktaları açıkça ortaya koyacağız. Cevapsız kalan yerleri ise kesinmiş gibi göstermeyeceğiz. Çünkü bir gizemi araştırmak, en heyecan verici açıklamayı seçmek değil; eldeki izlerin bizi götürdüğü yere kadar ilerlemektir. Her ayrıntı önemlidir. Her iddia sorgulanmalıdır. Şimdi dosyayı açalım.

### Matched English sample

> When a file is opened, the first thing we often find is not an answer, but another question. The details of an event from years ago can become lost among different accounts over time. What a witness remembers, what a newspaper reports, and what appears in official records may not tell exactly the same story. That is why we will not accept every claim as fact. First, we will examine the documents, compare the dates, and look at what independent sources actually say. We will make clear which details are supported by evidence. And we will never present unanswered questions as settled facts. Because investigating a mystery is not about choosing the most exciting explanation. It is about following the available evidence, wherever it leads. Every detail matters. Every claim deserves scrutiny. Now, let us open the file.

### Stage 3 completion gate

Stage 3 remains open until both generated files have been listened to by the owner and approved. Do not start Stage 4 or integrate these voices as production defaults before approval.
