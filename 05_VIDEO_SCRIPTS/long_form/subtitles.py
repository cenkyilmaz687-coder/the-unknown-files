from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

LANGS = ("tr", "en")
TIMECODE = re.compile(r"^(\d{2,}:\d{2}:\d{2},\d{3}) --> (\d{2,}:\d{2}:\d{2},\d{3})$")


class SubtitleError(ValueError):
    pass


def stamp(seconds: float) -> str:
    ms = round(seconds * 1000)
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def parse_stamp(value: str) -> float:
    m = re.fullmatch(r"(\d{2,}):(\d{2}):(\d{2}),(\d{3})", value)
    if not m:
        raise SubtitleError(f"Invalid SRT timestamp: {value}")
    h, minute, sec, milli = map(int, m.groups())
    if minute > 59 or sec > 59:
        raise SubtitleError(f"Invalid SRT timestamp: {value}")
    return h * 3600 + minute * 60 + sec + milli / 1000


def wrap_text(text: str, width: int = 42) -> list[str]:
    words = text.split()
    lines, current = [], ""
    for word in words:
        if len(word) > 44:
            raise SubtitleError("A single subtitle word exceeds 44 characters")
        candidate = f"{current} {word}".strip()
        if len(candidate) <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) > 2:
        raise SubtitleError("Subtitle cue exceeds two lines; split the cue at a natural phrase boundary")
    return lines


def validate_segments(segments: list[dict], duration: float) -> list[str]:
    errors, previous_end = [], 0.0
    if not isinstance(segments, list) or not segments:
        return ["At least one subtitle cue is required"]
    for i, cue in enumerate(segments, 1):
        if not isinstance(cue, dict):
            errors.append(f"Cue {i} must be an object")
            continue
        start, end, text = cue.get("start_sec"), cue.get("end_sec"), cue.get("text")
        if not isinstance(start, (int, float)) or isinstance(start, bool) or not isinstance(end, (int, float)) or isinstance(end, bool) or start < 0 or end <= start:
            errors.append(f"Cue {i} has an invalid time range")
            continue
        if start < previous_end:
            errors.append(f"Cue {i} overlaps the previous cue")
        if end > duration:
            errors.append(f"Cue {i} ends after the narration duration")
        if end - start < 1.0 or end - start > 7.0:
            errors.append(f"Cue {i} duration should be 1–7 seconds")
        if not isinstance(text, str) or not text.strip():
            errors.append(f"Cue {i} text is empty")
        else:
            try:
                lines = wrap_text(text.strip())
                cps = len(text.strip().replace("\n", "")) / (end - start)
                if cps > 20:
                    errors.append(f"Cue {i} reading speed is {cps:.1f} CPS (maximum 20)")
                if any(len(line) > 44 for line in lines):
                    errors.append(f"Cue {i} line exceeds 44 characters")
            except SubtitleError as exc:
                errors.append(f"Cue {i}: {exc}")
        previous_end = float(end)
    return errors


def write_srt(segments: list[dict], path: Path) -> None:
    blocks = []
    for i, cue in enumerate(segments, 1):
        lines = wrap_text(cue["text"].strip())
        blocks.append(f"{i}\n{stamp(cue['start_sec'])} --> {stamp(cue['end_sec'])}\n" + "\n".join(lines))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def parse_srt(path: Path) -> list[dict]:
    raw = path.read_text(encoding="utf-8-sig").strip()
    if not raw:
        raise SubtitleError(f"Empty SRT: {path}")
    cues = []
    for block in re.split(r"\n\s*\n", raw):
        lines = block.splitlines()
        if len(lines) < 3 or not lines[0].strip().isdigit():
            raise SubtitleError(f"Malformed SRT block in {path}")
        match = TIMECODE.fullmatch(lines[1].strip())
        if not match:
            raise SubtitleError(f"Malformed SRT timecode in {path}")
        cues.append({"start_sec": parse_stamp(match.group(1)), "end_sec": parse_stamp(match.group(2)), "text": "\n".join(lines[2:]).strip()})
    return cues


def validate_srt(path: Path, duration: float) -> list[str]:
    try:
        return validate_segments(parse_srt(path), duration)
    except (OSError, SubtitleError) as exc:
        return [str(exc)]


def prepare(doc: dict, out_dir: Path) -> list[Path]:
    duration = doc.get("duration_sec")
    if not isinstance(duration, (int, float)) or duration <= 0:
        raise SubtitleError("duration_sec must be a positive measured narration duration")
    outputs = []
    for lang in LANGS:
        errors = validate_segments(doc.get(lang), float(duration))
        if errors:
            raise SubtitleError(f"{lang}: " + "; ".join(errors))
        path = out_dir / f"subtitles_{lang}.srt"
        write_srt(doc[lang], path)
        outputs.append(path)
    return outputs


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Create or validate long-form bilingual SRT subtitles")
    parser.add_argument("--input", type=Path, help="JSON with measured duration_sec and tr/en cue arrays")
    parser.add_argument("--validate-srt", type=Path)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--out", type=Path, default=Path("subtitles"))
    args = parser.parse_args(argv)
    try:
        if args.input:
            doc = json.loads(args.input.read_text(encoding="utf-8"))
            outputs = prepare(doc, args.out)
            for p in outputs:
                print(f"Created: {p}")
        elif args.validate_srt and args.duration:
            errors = validate_srt(args.validate_srt, args.duration)
            if errors:
                raise SubtitleError("; ".join(errors))
            print(f"Subtitle validation passed: {args.validate_srt}")
        else:
            parser.error("Use --input or both --validate-srt and --duration")
    except (OSError, json.JSONDecodeError, SubtitleError) as exc:
        parser.exit(1, f"Subtitle processing blocked: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
