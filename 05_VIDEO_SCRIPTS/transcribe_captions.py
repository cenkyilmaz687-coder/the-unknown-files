from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Iterable

LANGUAGES = ("tr", "en")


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


def split_long_text(text: str, start: float, end: float, limit: int = 84) -> list[dict]:
    words = text.split()
    if not words:
        return []
    chunks: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) > limit and current:
            chunks.append(current)
            current = word
        else:
            current = candidate
    if current:
        chunks.append(current)
    weights = [max(1, len(chunk)) for chunk in chunks]
    total = sum(weights)
    cursor = float(start)
    output = []
    for index, (chunk, weight) in enumerate(zip(chunks, weights)):
        chunk_end = float(end) if index == len(chunks) - 1 else cursor + (float(end) - float(start)) * weight / total
        if chunk_end <= cursor:
            raise TranscriptionError("Transcription produced a zero-length caption")
        output.append({"start_sec": round(cursor, 3), "end_sec": round(chunk_end, 3), "text": chunk})
        cursor = chunk_end
    return output


def normalize_segments(segments: Iterable, max_duration: float = 60.0) -> list[dict]:
    output: list[dict] = []
    for index, segment in enumerate(segments, 1):
        text = re.sub(r"\s+", " ", str(getattr(segment, "text", "")).strip())
        try:
            start = float(segment.start)
            end = float(segment.end)
        except (AttributeError, TypeError, ValueError) as exc:
            raise TranscriptionError(f"Segment {index} has invalid timestamps") from exc
        if not text:
            continue
        if start < 0 or end <= start or end > max_duration + 0.25:
            raise TranscriptionError(f"Segment {index} has timestamps outside the 0–{max_duration:g}s video")
        output.extend(split_long_text(text, start, end))
    if not output:
        raise TranscriptionError("No speech was detected; cannot create captions")
    output.sort(key=lambda item: (item["start_sec"], item["end_sec"]))
    previous_end = 0.0
    for index, item in enumerate(output, 1):
        if item["start_sec"] < previous_end - 0.02:
            raise TranscriptionError(f"Caption {index} overlaps the previous caption")
        previous_end = item["end_sec"]
    return output


def write_srt(segments: list[dict], path: Path) -> None:
    blocks = []
    for index, item in enumerate(segments, 1):
        blocks.append(
            f"{index}\n{timestamp(item['start_sec'])} --> {timestamp(item['end_sec'])}\n{item['text']}"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def transcribe_one(audio: Path, output: Path, language: str, model, max_duration: float = 60.0, task: str = "transcribe", subtitle_language: str | None = None) -> dict:
    if language not in LANGUAGES:
        raise TranscriptionError(f"Unsupported language: {language}")
    if not audio.is_file() or audio.stat().st_size < 1024:
        raise TranscriptionError(f"Audio file is missing or too small: {audio}")
    segments, info = model.transcribe(
        str(audio), language=language, task=task, beam_size=5, vad_filter=True
    )
    captions = normalize_segments(segments, max_duration=max_duration)
    write_srt(captions, output)
    return {
        "source_language": language,
        "subtitle_language": subtitle_language or language,
        "task": task,
        "audio_file": audio.name,
        "audio_sha256": sha256_file(audio),
        "caption_file": output.name,
        "caption_count": len(captions),
        "detected_language": getattr(info, "language", language),
        "model_language_probability": getattr(info, "language_probability", None),
        "last_caption_end_seconds": captions[-1]["end_sec"],
        "transcription_review_required": True,
    }


def generate(audio_tr: Path, audio_en: Path, output_dir: Path, model_size: str = "small",
             device: str = "cpu", compute_type: str = "int8") -> list[Path]:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise TranscriptionError(
            "faster-whisper is not installed. Install it with: pip install faster-whisper"
        ) from exc
    model = WhisperModel(model_size, device=device, compute_type=compute_type)
    if not audio_en.is_file() or audio_en.stat().st_size < 1024:
        raise TranscriptionError(f"English voiceover audio is missing or too small: {audio_en}")
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "captions_en.srt"
    record = transcribe_one(audio_tr, target, "tr", model, task="translate", subtitle_language="en")
    records = [record]
    outputs = [target]
    manifest = {
        "engine": "faster-whisper",
        "model_size": model_size,
        "device": device,
        "compute_type": compute_type,
        "outputs": records,
        "optional_turkish_subtitles_for_english_video": {
            "generated": False,
            "note": "Optional Turkish subtitles for the English video are not generated by default.",
        },
        "review_note": "English subtitles are translated from the Turkish narration. Listen to the Turkish voice track and correct every caption before rendering. The English video is rendered without subtitles unless an optional Turkish SRT is added.",
    }
    (output_dir / "transcription_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return outputs


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Generate Turkish and English SRT drafts from final voice tracks")
    parser.add_argument("--tr-audio", type=Path, required=True)
    parser.add_argument("--en-audio", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("production_output/captions"))
    parser.add_argument("--model", default="small", help="faster-whisper model size (tiny, base, small, medium, large-v3)")
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--compute-type", default="int8")
    args = parser.parse_args(argv)
    try:
        outputs = generate(args.tr_audio, args.en_audio, args.out, args.model, args.device, args.compute_type)
    except (OSError, TranscriptionError, RuntimeError, ValueError) as exc:
        parser.exit(1, f"Caption transcription failed: {exc}\n")
    for output in outputs:
        print(f"Created draft: {output}")
    print("IMPORTANT: listen to each final voice track and proofread/synchronize captions before rendering.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
