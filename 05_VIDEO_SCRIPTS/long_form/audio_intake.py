from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path


class IntakeError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_audio(path: Path, ffprobe: str = "ffprobe", ffmpeg: str = "ffmpeg") -> dict:
    path = path.expanduser().resolve()
    if not path.is_file():
        raise IntakeError(f"Audio file not found: {path}")
    if not shutil.which(ffprobe):
        raise IntakeError(f"FFprobe not found: {ffprobe}")
    if not shutil.which(ffmpeg):
        raise IntakeError(f"FFmpeg not found: {ffmpeg}")
    probe = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries",
         "format=format_name,duration,size,bit_rate:stream=codec_type,codec_name,sample_rate,channels,bit_rate",
         "-of", "json", str(path)],
        check=True, capture_output=True, text=True,
    )
    data = json.loads(probe.stdout)
    streams = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]
    if len(streams) != 1:
        raise IntakeError(f"Expected exactly one audio stream; found {len(streams)}")
    decode = subprocess.run(
        [ffmpeg, "-v", "error", "-i", str(path), "-map", "0:a:0", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    if decode.returncode != 0:
        raise IntakeError("Full audio decode failed: " + (decode.stderr.strip()[-1200:] or "unknown FFmpeg error"))
    fmt, stream = data.get("format", {}), streams[0]
    bitrate = stream.get("bit_rate") or fmt.get("bit_rate")
    return {
        "file_name": path.name,
        "absolute_path": str(path),
        "file_size_bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "container": fmt.get("format_name", "unknown"),
        "duration_sec": float(fmt["duration"]) if fmt.get("duration") else None,
        "codec": stream.get("codec_name", "unknown"),
        "sample_rate_hz": int(stream["sample_rate"]) if stream.get("sample_rate") else None,
        "channels": int(stream["channels"]) if stream.get("channels") else None,
        "bitrate_bps": int(bitrate) if bitrate else None,
        "full_decode": "pass",
        "listening_review": "not_performed_by_automated_intake",
        "voice_identity": "not_verified_by_technical_metadata",
        "commercial_rights": "separate_manual_verification_required",
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Non-destructive long-form audio intake and integrity report")
    parser.add_argument("audio", type=Path)
    parser.add_argument("--out", type=Path, default=Path("audio_intake_report.json"))
    args = parser.parse_args(argv)
    try:
        report = inspect_audio(args.audio)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, KeyError, json.JSONDecodeError, subprocess.CalledProcessError, IntakeError) as exc:
        parser.exit(1, f"Audio intake blocked: {exc}\n")
    print(f"Audio intake passed: {args.out}")
    print("Technical integrity only; listening, script fidelity, voice identity and rights remain separate reviews.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
