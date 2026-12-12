from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

MOTION = {"STATIC_HOLD", "SLOW_PUSH", "SLOW_PULL", "CONTROLLED_PAN_LR", "CONTROLLED_PAN_RL", "MAP_REVEAL", "DATA_BUILD", "TIMELINE_BUILD", "LAYER_REVEAL", "SPLIT_COMPARE", "ORBIT_TRACE", "FOCUS_HIGHLIGHT", "PARTICLE_DRIFT_SCHEMATIC", "STEP_REVEAL", "TRACE_REVEAL", "RANGE_HIGHLIGHT"}
TRANSITIONS = {"CUT", "DISSOLVE", "DIP_TO_BLACK"}
TOPIC_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


class RenderError(ValueError):
    pass


def safe_path(base: Path, value: str) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        return None
    root = base.resolve()
    path = (base / value).resolve()
    return path if path == root or root in path.parents else None


def validate_manifest(doc: dict, base: Path) -> list[str]:
    errors = []
    if not isinstance(doc, dict) or not TOPIC_ID.fullmatch(str(doc.get("topic_id", ""))):
        return ["Manifest must contain a safe topic_id"]
    if doc.get("owner_final_approval") is not True:
        errors.append("Owner final approval is not recorded")
    sources = safe_path(base, doc.get("sources_file", ""))
    rights = safe_path(base, doc.get("rights_register_file", ""))
    for label, path in (("sources", sources), ("rights register", rights)):
        if path is None or not path.is_file():
            errors.append(f"{label} file is missing or outside topic package")
        else:
            content = path.read_text(encoding="utf-8")
            if not content.strip() or "REPLACE_WITH" in content or "TEMPLATE_ONLY" in content:
                errors.append(f"{label} file is empty or contains template placeholders")
    versions = doc.get("versions")
    if not isinstance(versions, dict):
        return errors + ["versions must contain tr and en"]
    for lang in ("tr", "en"):
        version = versions.get(lang)
        if not isinstance(version, dict):
            errors.append(f"{lang}: version definition is missing")
            continue
        if version.get("voice_approved") is not True or version.get("voice_commercial_use_allowed") is not True:
            errors.append(f"{lang}: voice approval and commercial-use clearance are required")
        narration = safe_path(base, version.get("narration", ""))
        if narration is None or not narration.is_file():
            errors.append(f"{lang}: narration file missing or unsafe")
        elif not shutil.which("ffprobe"):
            errors.append("ffprobe is required for media validation")
        elif not probe_duration(narration) > 0:
            errors.append(f"{lang}: narration duration is invalid")
        subtitle_paths = version.get("subtitles")
        if not isinstance(subtitle_paths, dict) or not all(safe_path(base, subtitle_paths.get(k, "")) and safe_path(base, subtitle_paths.get(k, "")).is_file() for k in ("native", "alternate")):
            errors.append(f"{lang}: native and alternate subtitle files are required")
        scenes = version.get("scenes")
        if not isinstance(scenes, list) or not scenes:
            errors.append(f"{lang}: at least one scene is required")
            continue
        for i, scene in enumerate(scenes, 1):
            path = safe_path(base, scene.get("path", "") if isinstance(scene, dict) else "")
            if path is None or not path.is_file():
                errors.append(f"{lang}: scene {i} media is missing or unsafe")
                continue
            if scene.get("motion", "STATIC_HOLD") not in MOTION:
                errors.append(f"{lang}: scene {i} has unknown motion token")
            if scene.get("transition", "CUT") not in TRANSITIONS:
                errors.append(f"{lang}: scene {i} has unknown transition")
            if not isinstance(scene.get("duration_sec"), (int, float)) or scene["duration_sec"] <= 0:
                errors.append(f"{lang}: scene {i} duration must be positive")
        stems = version.get("audio_stems")
        if not isinstance(stems, list) or not any(isinstance(s, dict) and s.get("kind") == "narration" for s in stems):
            errors.append(f"{lang}: narration audio stem is required")
        else:
            for stem in stems:
                path = safe_path(base, stem.get("path", ""))
                if path is None or not path.is_file():
                    errors.append(f"{lang}: audio stem is missing or unsafe")
                if stem.get("kind") not in {"narration", "music", "ambience", "sfx"}:
                    errors.append(f"{lang}: unsupported audio stem kind")
    return errors


def probe_duration(path: Path, ffprobe: str = "ffprobe") -> float:
    result = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)], capture_output=True, text=True, check=True)
    try:
        return float(result.stdout.strip())
    except ValueError as exc:
        raise RenderError(f"Invalid duration metadata: {path}") from exc


def build_video_filter(scenes: list[dict], base: Path) -> str:
    filters, labels = [], []
    for i, scene in enumerate(scenes):
        label = f"v{i}"
        duration = float(scene["duration_sec"])
        frames = max(1, round(duration * 30))
        motion = scene.get("motion", "STATIC_HOLD")
        if motion in {"SLOW_PUSH", "SLOW_PULL"}:
            z = f"min(1+on/{frames}*0.06,1.06)" if motion == "SLOW_PUSH" else f"max(1.06-on/{frames}*0.06,1)"
            filters.append(f"[{i}:v]scale=2200:1238:force_original_aspect_ratio=increase,crop=2200:1238,zoompan=z='{z}':d=1:s=1920x1080:fps=30,trim=duration={duration},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[{label}]")
        else:
            filters.append(f"[{i}:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,trim=duration={duration},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[{label}]")
        labels.append(f"[{label}]")
    # Concatenate deterministic shots; explicit dissolves are applied in the Stage 10 follow-up renderer pass.
    filters.append("".join(labels) + f"concat=n={len(labels)}:v=1:a=0[vout]")
    return ";".join(filters)


def build_command(version: dict, base: Path, output: Path, ffmpeg: str = "ffmpeg") -> list[str]:
    scenes = version["scenes"]
    cmd = [ffmpeg, "-hide_banner", "-y"]
    for scene in scenes:
        path = (base / scene["path"]).resolve()
        if scene.get("media_type", "image") == "image":
            cmd.extend(["-loop", "1", "-framerate", "30", "-t", str(scene["duration_sec"]), "-i", str(path)])
        else:
            cmd.extend(["-i", str(path)])
    narration_index = len(scenes)
    stems = version["audio_stems"]
    for stem in stems:
        cmd.extend(["-i", str((base / stem["path"]).resolve())])
    native_index = len(scenes) + len(stems)
    cmd.extend(["-i", str((base / version["subtitles"]["native"]).resolve())])
    alternate_index = native_index + 1
    cmd.extend(["-i", str((base / version["subtitles"]["alternate"]).resolve())])
    filters = [build_video_filter(scenes, base)]
    audio_labels = []
    narration_stem_index = next(i for i, s in enumerate(stems) if s["kind"] == "narration")
    for i, stem in enumerate(stems):
        gain = float(stem.get("gain_db", 0))
        filters.append(f"[{len(scenes)+i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume={gain}dB[a{i}]")
        audio_labels.append(f"[a{i}]")
    music = [i for i,s in enumerate(stems) if s["kind"] == "music"]
    if music:
        mixed = [f"[a{i}]" for i in range(len(stems)) if i not in music]
        for j, idx in enumerate(music):
            filters.append(f"[a{idx}][a{narration_stem_index}]sidechaincompress=threshold=0.025:ratio=8:attack=25:release=650[duck{j}]")
            mixed.append(f"[duck{j}]")
    else:
        mixed = audio_labels
    filters.append("".join(mixed) + f"amix=inputs={len(mixed)}:duration=longest:dropout_transition=2,alimiter=limit=0.84,loudnorm=I=-16:TP=-1.5:LRA=7[aout]")
    cmd.extend(["-filter_complex", ";".join(filters), "-map", "[vout]", "-map", "[aout]", "-map", f"{native_index}:0", "-map", f"{alternate_index}:0",
                "-metadata:s:s:0", f"language={version.get('native_language','und')}", "-metadata:s:s:1", f"language={version.get('alternate_language','und')}",
                "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-c:s", "mov_text", "-movflags", "+faststart", str(output)])
    return cmd


def render(manifest_path: Path, output_dir: Path, ffmpeg: str = "ffmpeg") -> list[Path]:
    doc = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors = validate_manifest(doc, manifest_path.parent)
    if errors:
        raise RenderError("\n".join(errors))
    if not shutil.which(ffmpeg):
        raise RenderError(f"FFmpeg not found: {ffmpeg}")
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    for lang in ("tr", "en"):
        version = doc["versions"][lang]
        out = output_dir / f"{lang.upper()}_REVIEW.mp4"
        subprocess.run(build_command(version, manifest_path.parent, out, ffmpeg), check=True)
        outputs.append(out)
    return outputs


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Render approved bilingual long-form documentary review masters")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("render/review"))
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.check_only:
            doc = json.loads(args.manifest.read_text(encoding="utf-8"))
            errors = validate_manifest(doc, args.manifest.parent)
            if errors:
                raise RenderError("\n".join(errors))
            print("Long-form preflight passed; no render performed.")
        else:
            for output in render(args.manifest, args.out):
                print(f"Rendered review master: {output}")
    except (OSError, json.JSONDecodeError, RenderError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Long-form render blocked: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
