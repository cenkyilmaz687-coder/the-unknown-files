# THE UNKNOWN FILES — Voice engine audition (Stage 3)

**Purpose:** Select narration engines only after the owner listens to matched Turkish and English audition samples.  
**Status:** Research and audition brief prepared; final voice selection intentionally pending owner listening.  
**Constraint:** No paid service, voice subscription, or paid GPU is authorized by this document.

## 1. Existing setup — do not treat as approved

The previous Shorts pipeline uses FreyaTTS-small for Turkish and Piper `en_US-ljspeech-high` for English. The owner did not like the resulting six voice tracks. They remain legacy Shorts assets, not the approved long-form voice standard. Do not silently reuse them as the long-form default.

The existing `generate_mixed_voiceovers.py` is Shorts-specific: it hardcodes the Freya/Piper pair and validates 45–60 second audio. Do not extend it for long-form or change it in this stage.

## 2. Candidate comparison

### Turkish

| Candidate | Confirmed properties | Limitations / rights notes | Audition role |
|---|---|---|---|
| Seslen TTS | Turkish-only; 16 preset voices and 9 emotions; ONNX/CPU; designed voices; pronunciation and question intonation support | Weights/voices CC BY-SA 4.0; credit and share-alike obligations; requires AI-voice disclosure; not voice cloning; foreign names may be mispronounced | **Primary new candidate** for documentary-style expressive narration |
| FreyaTTS-small | Turkish-first; 48 kHz; Apache-2.0 code and weights; CPU capable; existing project integration | Single deterministic voice; no broad emotion/voice selection controls; owner disliked previous output | **Baseline only**; compare whether the new sample improves |
| EMA Lightning | Turkish; Apache-2.0 code and weights; small, fast, offline; strong published intelligibility benchmark | One voice; no voice cloning or emotion control; project documentation describes naturalness as good, not best | **Clarity control**, not the expected cinematic winner |

Official references:
- Seslen project and sample/voice information: https://github.com/seslen-tr/seslen-tts
- Seslen model card and licence: https://huggingface.co/seslen-tr/seslen-tts
- FreyaTTS official audio samples and benchmark: https://freyatts.freyavoice.ai/
- FreyaTTS code/weights licence and model details: https://github.com/freyavoiceai/FreyaTTS
- EMA Lightning official repository, limitations and licence: https://github.com/canberk7/ema-lightning

### English

| Candidate | Confirmed properties | Limitations / rights notes | Audition role |
|---|---|---|---|
| Kokoro-82M | 82M parameters; Apache-2.0 weights; several American and British English preset voices; lightweight | No voice cloning or text-guided emotion control; test long passages, proper nouns and continuity | **Primary new candidate** for English narration |
| Piper en_US-ljspeech-high | Existing project integration; model card identifies LJ Speech as public domain | Owner disliked previous English voice result; Piper voice quality and runtime terms must be checked separately | Baseline only |
| Piper en_US-libritts_r-medium | 904-speaker dataset; CC BY 4.0 dataset licence; more speaker choices | Medium quality; attribution required; voice selection and long-form consistency need testing | Optional comparison if Kokoro does not suit |

Official references:
- Kokoro model card, voices and demo: https://huggingface.co/hexgrad/Kokoro-82M
- Kokoro official demo: https://huggingface.co/spaces/hexgrad/Kokoro-TTS
- Piper English LibriTTS-R model card: https://huggingface.co/rhasspy/piper-voices/blob/v1.0.0/en/en_US/libritts_r/medium/MODEL_CARD
- Piper commercial-use guidance: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md

### Bilingual alternative considered, not selected for first audition

MOSS-TTS-v1.5 supports Turkish and English, long-form generation, pauses and zero-shot voice cloning under an Apache-2.0 model-card licence. However, it is an 8B-parameter model, its official setup is GPU-oriented, and voice cloning requires a suitable reference recording with permission. It is not the free/low-compute first choice for this project. Reconsider only if the smaller local candidates fail and suitable compute and a properly authorized reference voice are available.

Official model card: https://huggingface.co/OpenMOSS-Team/MOSS-TTS-v1.5

## 3. Matched audition script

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

## 4. Owner listening rubric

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

## 5. Stage 3 decision boundary

The research shortlist is ready, but the voice cannot be selected objectively without the owner's listening preference. The owner must choose:
- one Turkish voice candidate / voice identity;
- one English voice candidate / voice identity;
- whether a single consistent narrator character is more important than using the strongest separate voice in each language.

After the owner selects, Stage 4 can define the voice character and pronunciation rules. Only then should the production integration be changed.

## 6. Technical integration rules for later stages

- Create a new long-form voice generation module under `05_VIDEO_SCRIPTS/long_form/`; leave `generate_mixed_voiceovers.py` unchanged for Shorts.
- Generate in paragraph/chapter-sized chunks with stable voice settings, deterministic file names, retries and per-chunk hashes.
- Preserve exact script-to-audio mapping and record engine, model revision, voice ID, generation settings, model/voice licence, attribution, commercial-use status and file hash.
- Add pronunciation overrides for proper nouns, acronyms, dates and numbers.
- Rejoin chunks with deliberate pauses and short crossfades; never truncate or pad narration to force both language versions to the same duration.
- Generate a short approval sample first. Full 15–25 minute narration is blocked until the owner approves the sample.
- Never clone a real person's voice without documented permission. A model licence does not grant rights to a speaker's identity or recording.
- Keep the human approval and manual YouTube publishing gate.

## 7. Research notes and source caution

Model benchmark scores are not a substitute for listening. Some model claims are self-reported by their developers and may use different test sets. This document records capabilities and licence statements found in official model cards/repositories; it does not certify legal compliance or guarantee natural-sounding output. Recheck exact model and voice licences at the time of production.
