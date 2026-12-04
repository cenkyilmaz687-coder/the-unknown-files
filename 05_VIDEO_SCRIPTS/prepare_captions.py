from __future__ import annotations

import argparse
import json
from pathlib import Path

LANGUAGES = ("tr", "en")


class CaptionError(ValueError):
    pass


def to_timestamp(seconds: float) -> str:
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d},{milliseconds:03d}"


def validate_segments(doc: dict) -> list[str]:
    errors = []
    if not isinstance(doc, dict):
        return ["Caption document must be a JSON object"]
    for lang in LANGUAGES:
        segments = doc.get(lang)
        if not isinstance(segments, list) or not segments:
            errors.append(f"{lang}: at least one caption segment is required")
            continue
        previous_end = 0.0
        for index, item in enumerate(segments, 1):
            if not isinstance(item, dict):
                errors.append(f"{lang}: segment {index} must be an object")
                continue
            start, end, text = item.get("start_sec"), item.get("end_sec"), item.get("text")
            if not isinstance(start, (int, float)) or isinstance(start, bool) or not isinstance(end, (int, float)) or isinstance(end, bool) or start < 0 or end <= start:
                errors.append(f"{lang}: segment {index} has an invalid time range")
                continue
            if start < previous_end:
                errors.append(f"{lang}: segment {index} overlaps the previous caption")
            if not isinstance(text, str) or not text.strip():
                errors.append(f"{lang}: segment {index} text is empty")
            elif len(text.strip()) > 100:
                errors.append(f"{lang}: segment {index} is too long for a short caption")
            previous_end = float(end)
    return errors


def write_srt(segments: list[dict], path: Path) -> None:
    blocks = []
    for index, item in enumerate(segments, 1):
        blocks.append(f"{index}\n{to_timestamp(item['start_sec'])} --> {to_timestamp(item['end_sec'])}\n{item['text'].strip()}")
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def prepare(input_path: Path, output_dir: Path) -> list[Path]:
    doc = json.loads(input_path.read_text(encoding="utf-8"))
    errors = validate_segments(doc)
    if errors:
        raise CaptionError("\n".join(errors))
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    for lang in LANGUAGES:
        path = output_dir / f"captions_{lang}.srt"
        write_srt(doc[lang], path)
        outputs.append(path)
    return outputs


def main(argv=None):
    parser = argparse.ArgumentParser(description="Create synchronized Turkish and English SRT files from reviewed caption timings")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("production_output/captions"))
    args = parser.parse_args(argv)
    try:
        outputs = prepare(args.input, args.out)
    except (OSError, json.JSONDecodeError, CaptionError) as exc:
        parser.exit(1, f"Caption preparation blocked: {exc}\n")
    for output in outputs:
        print(f"Created: {output}")
    print("Caption timing must still be checked against the final voice tracks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
