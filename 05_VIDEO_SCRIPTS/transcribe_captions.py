from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Iterable

MAX_CAPTION_CHARS = 84


class TranscriptionError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def timestamp(seconds: float) -> str:
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d},{milliseconds:03d}"


def split_script(text: str, limit: int = MAX_CAPTION_CHARS) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        raise TranscriptionError("Approved English narration text is empty")
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        words = sentence.split()
        for word in words:
            candidate = f"{current} {word}".strip()
            if len(candidate) > limit and current:
                chunks.append(current)
                current = word
            else:
                current = candidate
    if current:
        chunks.append(current)
    if any(len(chunk) > limit for chunk in chunks):
        raise TranscriptionError("A caption exceeds the configured character limit")
    return chunks


def source_time_anchors(segments: Iterable, max_duration: float = 60.0) -> list[tuple[float, float]]:
    """Return (speech-progress, time) anchors from Turkish ASR timestamps.

    ASR text is used only to estimate where speech occurs. It is never shown
    in the English subtitle file.
    """
    anchors: list[tuple[float, float]] = [(0.0, 0.0)]
    total_words = 0
    pending: list[tuple[int, float, float]] = []
    for index, segment in enumerate(segments, 1):
        text = re.sub(r"\s+", " ", str(getattr(segment, "text", "")).strip())
        try:
            start = float(segment.start)
            end = float(segment.end)
        except (AttributeError, TypeError, ValueError) as exc:
            raise TranscriptionError(f"ASR segment {index} has invalid timestamps") from exc
        if not text:
            continue
        if start < 0 or end <= start or end > max_duration + 0.25:
            raise TranscriptionError(f"ASR segment {index} has timestamps outside 0–{max_duration:g}s")
        count = max(1, len(text.split()))
        pending.append((count, start, end))
        total_words += count
    if not pending or total_words == 0:
        raise TranscriptionError("No Turkish speech was detected; cannot synchronize English captions")
    cumulative = 0
    for count, start, end in pending:
        # Segment starts/ends form speech-progress anchors. Keep the mapping monotonic.
        anchors.append((cumulative / total_words, start))
        cumulative += count
        anchors.append((cumulative / total_words, end))
    anchors.append((1.0, pending[-1][2]))
    compact: list[tuple[float, float]] = []
    for progress, seconds in sorted(anchors, key=lambda item: (item[0], item[1])):
        if compact and progress == compact[-1][0]:
            compact[-1] = (progress, max(compact[-1][1], seconds))
        else:
            compact.append((progress, seconds))
    return compact


def interpolate_time(progress: float, anchors: list[tuple[float, float]]) -> float:
    if progress <= anchors[0][0]:
        return anchors[0][1]
    for (p0, t0), (p1, t1) in zip(anchors, anchors[1:]):
        if progress <= p1:
            if p1 <= p0:
                return t1
            ratio = (progress - p0) / (p1 - p0)
            return t0 + ratio * (t1 - t0)
    return anchors[-1][1]


def align_approved_english(chunks: list[str], anchors: list[tuple[float, float]]) -> list[dict]:
    weights = [max(1, len(chunk.split())) for chunk in chunks]
    total = sum(weights)
    output: list[dict] = []
    consumed = 0
    for chunk, weight in zip(chunks, weights):
        start_progress = consumed / total
        consumed += weight
        end_progress = consumed / total
        start = interpolate_time(start_progress, anchors)
        end = interpolate_time(end_progress, anchors)
        if end - start < 0.12:
            end = start + 0.12
        output.append({
            "start_sec": round(start, 3),
            "end_sec": round(end, 3),
            "text": chunk,
        })
    # Remove any rounding/short-segment overlap while preserving chronological order.
    for index in range(1, len(output)):
        if output[index]["start_sec"] < output[index - 1]["end_sec"]:
            midpoint = round((output[index]["start_sec"] + output[index - 1]["end_sec"]) / 2, 3)
            output[index - 1]["end_sec"] = midpoint
            output[index]["start_sec"] = midpoint
    if any(item["end_sec"] <= item["start_sec"] for item in output):
        raise TranscriptionError("Caption timing collapsed; cannot create a valid SRT")
    return output


def write_srt(segments: list[dict], path: Path) -> None:
    blocks = []
    for index, item in enumerate(segments, 1):
        blocks.append(
            f"{index}\n{timestamp(item['start_sec'])} --> {timestamp(item['end_sec'])}\n{item['text']}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def load_approved_english(script_json: Path) -> str:
    try:
        doc = json.loads(script_json.read_text(encoding="utf-8"))
        text = doc["voices"]["en"]["text"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise TranscriptionError(f"Could not read voices.en.text from {script_json}: {exc}") from exc
    if not isinstance(text, str) or not text.strip():
        raise TranscriptionError("voices.en.text must contain the approved English narration")
    return text


def generate(audio_tr: Path, script_json: Path, output_dir: Path, model_size: str = "small",
             device: str = "cpu", compute_type: str = "int8") -> list[Path]:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise TranscriptionError(
            "faster-whisper is not installed. Install it with: pip install faster-whisper"
        ) from exc
    if not audio_tr.is_file() or audio_tr.stat().st_size < 1024:
        raise TranscriptionError(f"Turkish voiceover audio is missing or too small: {audio_tr}")

    approved_text = load_approved_english(script_json)
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    # Whisper supplies timing anchors only. Its recognized/translated words are
    # deliberately discarded; subtitle wording comes from the approved script.
    segments, info = model.transcribe(
        str(audio_tr), language="tr", task="transcribe", beam_size=5, vad_filter=True
    )
    anchors = source_time_anchors(segments)
    captions = align_approved_english(split_script(approved_text), anchors)

    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "captions_en.srt"
    write_srt(captions, target)
    record = {
        "source_audio": audio_tr.name,
        "source_audio_sha256": sha256_file(audio_tr),
        "subtitle_language": "en",
        "subtitle_text_source": str(script_json),
        "timing_source": "faster-whisper Turkish speech timestamps; ASR words discarded",
        "model_size": model_size,
        "device": device,
        "compute_type": compute_type,
        "caption_count": len(captions),
        "last_caption_end_seconds": captions[-1]["end_sec"],
        "detected_language": getattr(info, "language", "tr"),
        "model_language_probability": getattr(info, "language_probability", None),
        "human_sync_review_required": True,
    }
    manifest = {
        "engine": "faster-whisper timing + approved English script",
        "outputs": [record],
        "optional_turkish_subtitles_for_english_video": {
            "generated": False,
            "note": "Optional Turkish subtitles for the English video are not generated by default.",
        },
        "review_note": "English wording is copied exactly from voices.en.text. Whisper is used only for Turkish speech timing; its recognized words are discarded. Human listening and synchronization review is still required before rendering.",
    }
    (output_dir / "transcription_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return [target]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Create English captions from the approved English script, timed to Turkish narration")
    parser.add_argument("--tr-audio", type=Path, required=True)
    parser.add_argument("--script-json", type=Path, required=True,
                        help="voiceover_input.json containing the approved voices.en.text")
    parser.add_argument("--out", type=Path, default=Path("production_output/captions"))
    parser.add_argument("--model", default="small", help="faster-whisper model size (tiny, base, small, medium, large-v3)")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--compute-type", default="int8")
    args = parser.parse_args(argv)
    try:
        outputs = generate(args.tr_audio, args.script_json, args.out, args.model, args.device, args.compute_type)
    except (OSError, TranscriptionError, RuntimeError, ValueError) as exc:
        parser.exit(1, f"Caption generation failed: {exc}\n")
    for output in outputs:
        print(f"Created approved-script caption draft: {output}")
    print("Whisper wording was discarded. Listen to the Turkish track and verify caption timing before rendering.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
