from __future__ import annotations

import json
import subprocess
from fractions import Fraction
from pathlib import Path


class QualityControlError(ValueError):
    pass


def validate_probe(info: dict) -> list[str]:
    errors = []
    streams = info.get("streams", []) if isinstance(info, dict) else []
    video = next((item for item in streams if item.get("codec_type") == "video"), None)
    audio = next((item for item in streams if item.get("codec_type") == "audio"), None)
    if video is None:
        errors.append("MP4 has no video stream")
    else:
        if (video.get("width"), video.get("height")) != (1080, 1920):
            errors.append("Video dimensions must be 1080x1920")
        if video.get("codec_name") != "h264":
            errors.append("Video codec must be H.264")
        if video.get("profile") != "High":
            errors.append("H.264 profile must be High")
        if video.get("level") != 41:
            errors.append("H.264 level must be 4.1")
        try:
            if Fraction(video.get("r_frame_rate", "0/1")) != 30:
                errors.append("Frame rate must be 30 FPS")
        except (ValueError, ZeroDivisionError):
            errors.append("Frame rate metadata is invalid")
        if video.get("pix_fmt") != "yuv420p":
            errors.append("Pixel format must be yuv420p")
    if audio is None:
        errors.append("MP4 has no audio stream")
    elif audio.get("codec_name") != "aac":
        errors.append("Audio codec must be AAC")
    duration = (info.get("format") or {}).get("duration") if isinstance(info, dict) else None
    try:
        seconds = float(duration)
        if not 45 <= seconds <= 60:
            errors.append("Rendered duration must be between 45 and 60 seconds")
    except (TypeError, ValueError):
        errors.append("Rendered duration metadata is missing or invalid")
    return errors


def verify_mp4(path: Path, ffprobe: str = "ffprobe") -> dict:
    if not path.is_file() or path.stat().st_size < 1024:
        raise QualityControlError(f"Rendered MP4 is missing or too small: {path}")
    result = subprocess.run(
        [ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(result.stdout)
    errors = validate_probe(info)
    if errors:
        raise QualityControlError(f"{path.name}: " + "; ".join(errors))
    return {
        "file": path.name,
        "size_bytes": path.stat().st_size,
        "duration_seconds": round(float(info["format"]["duration"]), 3),
        "video_codec": "h264",
        "audio_codec": "aac",
        "width": 1080,
        "height": 1920,
        "fps": 30,
    }
