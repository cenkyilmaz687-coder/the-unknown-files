from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

import quality_control

ALLOWED_LICENSES = {"original", "public_domain", "cc0", "cc_by", "licensed_paid", "ai_generated"}
LANGS = ("tr", "en")


class RenderError(ValueError):
    pass


def probe_duration(audio_path: Path, ffprobe: str = "ffprobe") -> float:
    result = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)],
        check=True, capture_output=True, text=True,
    )
    try:
        return float(result.stdout.strip())
    except ValueError as exc:
        raise RenderError(f"Could not read audio duration: {audio_path}") from exc


def safe_file(base_dir: Path, value) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        return None
    base = base_dir.resolve()
    candidate = (base_dir / value).resolve()
    if candidate != base and base not in candidate.parents:
        return None
    return candidate


def validate_manifest(doc: dict, base_dir: Path, preview: bool = False, duration_probe=probe_duration) -> list[str]:
    errors = []
    if not isinstance(doc, dict):
        return ["Render manifest must be a JSON object"]
    topic_id = doc.get("topic_id")
    if not isinstance(topic_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", topic_id):
        errors.append("topic_id must be a safe folder name")
    source_register = safe_file(base_dir, doc.get("approved_sources_file"))
    if source_register is None or not source_register.is_file():
        errors.append("Approved source register file is missing or outside the manifest folder")
    else:
        source_text = source_register.read_text(encoding="utf-8")
        if not source_text.strip() or not re.search(r"https?://\S+", source_text):
            errors.append("Approved source register must contain at least one real source URL")
        if "REPLACE_WITH" in source_text:
            errors.append("Approved source register still contains template placeholders")
    if not isinstance(doc.get("owner_video_approval", False), bool):
        errors.append("owner_video_approval must be boolean")

    scenes = doc.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("At least one scene is required")
        scenes = []
    total_scene_duration = 0.0
    for index, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            errors.append(f"Scene {index} must be an object")
            continue
        duration = scene.get("duration_sec")
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration <= 0:
            errors.append(f"Scene {index} duration_sec must be positive")
        else:
            total_scene_duration += float(duration)
        image = safe_file(base_dir, scene.get("image"))
        if image is None or not image.is_file():
            errors.append(f"Scene {index} image file is missing or outside the manifest folder")
        if not isinstance(scene.get("asset_source"), str) or not scene["asset_source"].strip():
            errors.append(f"Scene {index} asset_source is required")
        elif not scene["asset_source"].startswith(("https://", "http://", "original:", "ai_generated:")):
            errors.append(f"Scene {index} asset_source must be a real URL or an explicit original:/ai_generated: record")
        elif "REPLACE_WITH" in scene["asset_source"]:
            errors.append(f"Scene {index} asset_source still contains a template placeholder")
        if not isinstance(scene.get("asset_creator"), str) or not scene["asset_creator"].strip() or "REPLACE_WITH" in scene.get("asset_creator", ""):
            errors.append(f"Scene {index} asset_creator is missing or still a template placeholder")
        if scene.get("asset_license") not in ALLOWED_LICENSES:
            errors.append(f"Scene {index} asset_license is missing or not approved")
        license_url = scene.get("asset_license_url")
        if not isinstance(license_url, str) or not license_url.strip() or not license_url.startswith(("https://", "http://", "internal:")) or "REPLACE_WITH" in license_url:
            errors.append(f"Scene {index} asset_license_url or internal rights record is missing or a placeholder")
        attribution = scene.get("asset_attribution")
        if not isinstance(attribution, str) or not attribution.strip() or "REPLACE_WITH" in attribution:
            errors.append(f"Scene {index} asset_attribution is missing or a placeholder")
        if scene.get("commercial_use_allowed") is not True:
            errors.append(f"Scene {index} commercial-use permission must be explicitly true")
    if scenes and not 45 <= total_scene_duration <= 60:
        errors.append("Total scene duration must be between 45 and 60 seconds")

    audio = doc.get("audio")
    subtitles = doc.get("subtitles")
    voice_licenses = doc.get("voice_licenses")
    if not isinstance(audio, dict) or not isinstance(subtitles, dict) or not isinstance(voice_licenses, dict):
        errors.append("audio, subtitles and voice_licenses objects are required")
        return errors

    for lang in LANGS:
        audio_name = safe_file(base_dir, audio.get(lang))
        subtitle_name = safe_file(base_dir, subtitles.get(lang))
        license_doc = voice_licenses.get(lang)
        if audio_name is None or not audio_name.is_file():
            errors.append(f"{lang}: voiceover audio file is missing or outside the manifest folder")
        subtitle_value = subtitles.get(lang)
        if lang == "tr" and not subtitle_value:
            errors.append("tr: English subtitle SRT is required for the Turkish video")
        elif subtitle_value:
            if subtitle_name is None or not subtitle_name.is_file():
                errors.append(f"{lang}: subtitle SRT file is missing or outside the manifest folder")
            elif not re.search(r"\d{2}:\d{2}:\d{2},\d{3}\s+-->\s+\d{2}:\d{2}:\d{2},\d{3}", subtitle_name.read_text(encoding="utf-8-sig")):
                errors.append(f"{lang}: subtitle file does not contain a valid SRT timecode")
        if not isinstance(license_doc, dict) or not all(isinstance(license_doc.get(k), str) and license_doc[k].strip() and "REPLACE_WITH" not in license_doc[k] for k in ("provider", "license", "license_url", "attribution")):
            errors.append(f"{lang}: voice provider, license URL and attribution must be real records, not placeholders")
        elif not license_doc["license_url"].startswith(("https://", "http://", "internal:")):
            errors.append(f"{lang}: voice license URL must be a real URL or internal rights record")
        if isinstance(license_doc, dict) and license_doc.get("commercial_use_allowed") is not True:
            errors.append(f"{lang}: voice commercial-use permission must be explicitly true")
        if audio_name is not None and audio_name.is_file():
            try:
                duration = duration_probe(audio_name)
                if not 45 <= duration <= 60:
                    errors.append(f"{lang}: audio duration {duration:.2f}s is outside the 45–60 second Shorts range")
            except (OSError, subprocess.SubprocessError, RenderError) as exc:
                errors.append(f"{lang}: audio duration check failed: {exc}")
    return errors


def ffmpeg_escape(path: Path) -> str:
    value = str(path.resolve()).replace("\\", "/")
    return value.replace(":", r"\:").replace("'", r"\'").replace(",", r"\,")


def build_command(doc: dict, base_dir: Path, lang: str, output: Path, ffmpeg: str = "ffmpeg", audio_duration: float | None = None) -> list[str]:
    scenes = doc["scenes"]
    source_total = sum(float(scene["duration_sec"]) for scene in scenes)
    target_duration = float(audio_duration) if audio_duration is not None else source_total
    duration_scale = target_duration / source_total
    cmd = [ffmpeg, "-hide_banner", "-y"]
    for scene in scenes:
        cmd.extend(["-loop", "1", "-t", str(scene["duration_sec"]), "-i", str((base_dir / scene["image"]).resolve())])
    audio_index = len(scenes)
    cmd.extend(["-i", str((base_dir / doc["audio"][lang]).resolve())])

    filters = []
    video_labels = []
    for index, scene in enumerate(scenes):
        label = f"v{index}"
        duration = float(scene["duration_sec"]) * duration_scale
        # Slow Ken Burns camera move: turn each still illustration into a moving shot.
        # 6% maximum zoom over the scene, with a subtle cinematic grade and vignette.
        frames = max(1, round(duration * 30))
        filters.append(
            f"[{index}:v]scale=1150:2044:force_original_aspect_ratio=increase,"
            f"crop=1150:2044,zoompan=z='min(1+on/{frames}*0.06,1.06)':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,"
            f"trim=duration={duration},setpts=PTS-STARTPTS,setsar=1,"
            f"eq=contrast=1.05:saturation=1.12:brightness=0.005,"
            f"vignette=PI/5,format=yuv420p[{label}]"
        )
        video_labels.append(f"[{label}]")
    filters.append("".join(video_labels) + f"concat=n={len(scenes)}:v=1:a=0[base]")
    subtitle_value = doc.get("subtitles", {}).get(lang)
    video_map = "[base]"
    if subtitle_value:
        subtitle_path = ffmpeg_escape(base_dir / subtitle_value)
        filters.append(f"[base]subtitles='{subtitle_path}':force_style='FontName=DejaVu Sans,FontSize=48,Outline=2,Shadow=1,Alignment=2,MarginL=90,MarginR=90,MarginV=300,WrapStyle=0'[vout]")
        video_map = "[vout]"
    cmd.extend(["-filter_complex", ";".join(filters), "-map", video_map, "-map", f"{audio_index}:a:0",
                "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=7", "-c:a", "aac", "-b:a", "192k", "-t", str(target_duration),
                "-movflags", "+faststart", str(output)])
    return cmd


def render(manifest_path: Path, output_dir: Path, preview: bool = False, ffmpeg: str = "ffmpeg", ffprobe: str = "ffprobe") -> list[Path]:
    doc = json.loads(manifest_path.read_text(encoding="utf-8"))
    base_dir = manifest_path.parent
    errors = validate_manifest(doc, base_dir, preview=preview, duration_probe=lambda p: probe_duration(p, ffprobe))
    if errors:
        raise RenderError("\n".join(errors))
    if not shutil.which(ffmpeg):
        raise RenderError(f"ffmpeg executable not found: {ffmpeg}")
    output_dir.mkdir(parents=True, exist_ok=True)
    suffix = "_PREVIEW" if preview else ""
    outputs = []
    for lang in LANGS:
        output = output_dir / f"{lang.upper()}{suffix}.mp4"
        audio_path = base_dir / doc["audio"][lang]
        audio_duration = probe_duration(audio_path, ffprobe)
        cmd = build_command(doc, base_dir, lang, output, ffmpeg, audio_duration=audio_duration)
        subprocess.run(cmd, check=True)
        quality_control.verify_mp4(output, ffprobe)
        outputs.append(output)
    return outputs


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render bilingual 45–60 second Shorts with FFmpeg for owner review")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("rendered_videos"))
    parser.add_argument("--preview", action="store_true", help="Render review previews; omit to create complete videos for owner selection")
    parser.add_argument("--check-only", action="store_true", help="Validate sources, asset/voice rights, files, captions and durations without rendering")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args(argv)
    try:
        if args.check_only:
            doc = json.loads(args.manifest.read_text(encoding="utf-8"))
            errors = validate_manifest(
                doc, args.manifest.parent, preview=False,
                duration_probe=lambda path: probe_duration(path, args.ffprobe),
            )
            if errors:
                raise RenderError("\\n".join(errors))
            print("Preflight passed: both language tracks, source register, asset rights, voice rights, captions and durations are valid.")
            print("No video was rendered and no upload was performed.")
            return 0
        outputs = render(args.manifest, args.out, args.preview, args.ffmpeg, args.ffprobe)
    except (OSError, json.JSONDecodeError, RenderError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Render blocked: {exc}\\n")
    for output in outputs:
        print(f"Rendered: {output}")
    print("No upload or publishing action is performed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
