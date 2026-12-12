from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

import subtitles

MOTION = {"STATIC_HOLD", "SLOW_PUSH", "SLOW_PULL", "SLOW_DOLLY", "CONTROLLED_PAN_LR", "CONTROLLED_PAN_RL", "CONTROLLED_TILT", "PARALLAX_2P5D", "MAP_REVEAL", "DATA_BUILD", "TIMELINE_BUILD", "LAYER_REVEAL", "SPLIT_COMPARE", "ORBIT_TRACE", "FOCUS_HIGHLIGHT", "PARTICLE_DRIFT_SCHEMATIC", "STEP_REVEAL", "TRACE_REVEAL", "RANGE_HIGHLIGHT", "MATCH_CUT"}
MOTION_ALIASES = {"SLOW_DOLLY": "SLOW_PUSH", "MATCH_CUT": "STATIC_HOLD"}
PRECOMPOSED_MOTION = {"PARALLAX_2P5D", "MAP_REVEAL", "DATA_BUILD", "TIMELINE_BUILD", "LAYER_REVEAL", "SPLIT_COMPARE", "ORBIT_TRACE", "FOCUS_HIGHLIGHT", "PARTICLE_DRIFT_SCHEMATIC", "STEP_REVEAL", "TRACE_REVEAL", "RANGE_HIGHLIGHT"}
TRANSITIONS = {"CUT", "DISSOLVE", "DIP_TO_BLACK"}
AUDIO_KINDS = {"narration", "music", "ambience", "sfx"}
TOPIC_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$")


class RenderError(ValueError):
    pass


def normalized_motion(token: str) -> str:
    return MOTION_ALIASES.get(token, token)


def validate_scene_motion(scene: dict) -> list[str]:
    errors = []
    token = scene.get('motion', 'STATIC_HOLD')
    media_type = scene.get('media_type', 'image')
    if token not in MOTION:
        errors.append(f'unknown motion token: {token}')
    if media_type not in {'image', 'video'}:
        errors.append(f'unsupported media_type: {media_type}')
    if token in PRECOMPOSED_MOTION and media_type != 'video':
        errors.append(f'{token} requires a pre-rendered video asset; still images cannot perform this graphic animation')
    return errors


def calculate_timeline_duration(scenes: list[dict]) -> float:
    total = sum(float(scene['duration_sec']) for scene in scenes)
    for index in range(1, len(scenes)):
        current = scenes[index]
        previous = scenes[index - 1]
        if current.get('transition', 'CUT') == 'DISSOLVE':
            total -= min(0.6, float(previous['duration_sec']) / 4, float(current['duration_sec']) / 4)
    return total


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
    for label, path in (("sources", sources),):
        if path is None or not path.is_file():
            errors.append(f"{label} file is missing or outside topic package")
        else:
            text = path.read_text(encoding="utf-8")
            if not text.strip() or "REPLACE_WITH" in text or "TEMPLATE_ONLY" in text:
                errors.append(f"{label} file is empty or contains template placeholders")
    rights_doc = None
    if rights is None or not rights.is_file():
        errors.append("rights register file is missing or outside topic package")
    else:
        try:
            rights_doc = json.loads(rights.read_text(encoding="utf-8"))
            assets = rights_doc.get("assets")
            if not isinstance(assets, list) or not assets:
                errors.append("rights register has no asset-level clearance records")
            else:
                for item in assets:
                    if not isinstance(item, dict) or item.get("review_status") != "cleared" or item.get("commercial_use_allowed") is not True:
                        errors.append("every used asset must have cleared status and explicit commercial-use permission")
                        break
        except (json.JSONDecodeError, AttributeError):
            errors.append("rights register must be valid JSON")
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
            narration_duration = None
        else:
            try:
                narration_duration = probe_duration(narration)
                if not 900 <= narration_duration <= 1500:
                    errors.append(f"{lang}: full narration must be 900–1500 seconds; measured {narration_duration:.2f}")
            except (OSError, subprocess.SubprocessError, RenderError):
                narration_duration = None
                errors.append(f"{lang}: narration duration could not be probed")
        subtitle_paths = version.get("subtitles")
        if not isinstance(subtitle_paths, dict):
            errors.append(f"{lang}: native and alternate subtitle files are required")
        else:
            for key in ("native", "alternate"):
                sub_path = safe_path(base, subtitle_paths.get(key, ""))
                if sub_path is None or not sub_path.is_file():
                    errors.append(f"{lang}: {key} subtitle file is missing or unsafe")
                elif narration_duration:
                    errors.extend(f"{lang} {key} subtitles: {e}" for e in subtitles.validate_srt(sub_path, narration_duration))
        scenes = version.get("scenes")
        if not isinstance(scenes, list) or not scenes:
            errors.append(f"{lang}: at least one scene is required")
            continue
        scene_total = 0.0
        for i, scene in enumerate(scenes, 1):
            if not isinstance(scene, dict):
                errors.append(f"{lang}: scene {i} must be an object")
                continue
            path = safe_path(base, scene.get("path", ""))
            if path is None or not path.is_file():
                errors.append(f"{lang}: scene {i} media is missing or unsafe")
                continue
            errors.extend(f"{lang}: scene {i}: {error}" for error in validate_scene_motion(scene))
            if scene.get("transition", "CUT") not in TRANSITIONS:
                errors.append(f"{lang}: scene {i} has unknown transition")
            if not isinstance(scene.get("duration_sec"), (int, float)) or isinstance(scene["duration_sec"], bool) or scene["duration_sec"] <= 0:
                errors.append(f"{lang}: scene {i} duration must be positive")
            asset_id = scene.get("rights_asset_id")
            if not isinstance(asset_id, str) or not rights_doc or not any(a.get("asset_id") == asset_id and a.get("review_status") == "cleared" and a.get("commercial_use_allowed") is True for a in rights_doc.get("assets", []) if isinstance(a, dict)):
                errors.append(f"{lang}: scene {i} has no matching cleared rights record")
        if narration_duration and scenes:
            try:
                expected = calculate_timeline_duration(scenes)
                if abs(expected - narration_duration) > 2.0:
                    errors.append(f"{lang}: scene timeline ({expected:.2f}s after dissolves) must match narration ({narration_duration:.2f}s) within 2s")
            except (KeyError, TypeError, ValueError):
                errors.append(f"{lang}: scene timeline contains invalid durations or transition data")
        stems = version.get("audio_stems")
        if not isinstance(stems, list) or not any(isinstance(s, dict) and s.get("kind") == "narration" for s in stems):
            errors.append(f"{lang}: narration audio stem is required")
        else:
            for stem in stems:
                if not isinstance(stem, dict):
                    errors.append(f"{lang}: malformed audio stem record")
                    continue
                path = safe_path(base, stem.get("path", ""))
                if path is None or not path.is_file():
                    errors.append(f"{lang}: audio stem is missing or unsafe")
                if stem.get("kind") not in AUDIO_KINDS:
                    errors.append(f"{lang}: unsupported audio stem kind")
                if not isinstance(stem.get("rights_asset_id"), str) or not rights_doc or not any(a.get("asset_id") == stem["rights_asset_id"] and a.get("review_status") == "cleared" and a.get("commercial_use_allowed") is True for a in rights_doc.get("assets", []) if isinstance(a, dict)):
                    errors.append(f"{lang}: audio stem lacks matching cleared rights record")
    return errors


def probe_duration(path: Path, ffprobe: str = "ffprobe") -> float:
    result = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)], capture_output=True, text=True, check=True)
    try:
        return float(result.stdout.strip())
    except ValueError as exc:
        raise RenderError(f"Invalid duration metadata: {path}") from exc


def build_video_filter(scenes: list[dict], base: Path) -> str:
    filters = []
    for i, scene in enumerate(scenes):
        label = f"v{i}"
        duration = float(scene["duration_sec"])
        frames = max(1, round(duration * 30))
        motion = normalized_motion(scene.get("motion", "STATIC_HOLD"))
        if scene.get("media_type", "image") == "image" and motion in {"SLOW_PUSH", "SLOW_PULL", "CONTROLLED_PAN_LR", "CONTROLLED_PAN_RL", "CONTROLLED_TILT"}:
            if motion == "SLOW_PUSH":
                z, x, y = f"min(1+on/{frames}*0.06,1.06)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
            elif motion == "SLOW_PULL":
                z, x, y = f"max(1.06-on/{frames}*0.06,1)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
            elif motion == "CONTROLLED_PAN_LR":
                z, x, y = "1.06", f"(iw-iw/zoom)*on/{frames}", "ih/2-(ih/zoom/2)"
            elif motion == "CONTROLLED_PAN_RL":
                z, x, y = "1.06", f"(iw-iw/zoom)*(1-on/{frames})", "ih/2-(ih/zoom/2)"
            else:
                z, x, y = "1.06", "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*on/{frames}"
            filters.append(f"[{i}:v]scale=2200:1238:force_original_aspect_ratio=increase,crop=2200:1238,zoompan=z='{z}':x='{x}':y='{y}':d=1:s=1920x1080:fps=30,trim=duration={duration},setpts=PTS-STARTPTS,settb=AVTB,setsar=1,format=yuv420p[{label}]")
        else:
            filters.append(f"[{i}:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,fps=30,trim=duration={duration},setpts=PTS-STARTPTS,settb=AVTB,setsar=1,format=yuv420p[{label}]")
    current = "v0"
    current_duration = float(scenes[0]["duration_sec"])
    for i in range(1, len(scenes)):
        next_label = f"v{i}"
        transition = scenes[i].get("transition", "CUT")
        out_label = f"join{i}"
        next_duration = float(scenes[i]["duration_sec"])
        if transition == "DISSOLVE":
            overlap = min(0.6, current_duration / 4, next_duration / 4)
            offset = max(0.0, current_duration - overlap)
            filters.append(f"[{current}][{next_label}]xfade=transition=fade:duration={overlap}:offset={offset}[{out_label}]")
            current_duration += next_duration - overlap
        elif transition == "DIP_TO_BLACK":
            fade = min(0.25, current_duration / 4, next_duration / 4)
            faded_current, faded_next = f"fadeout{i}", f"fadein{i}"
            filters.append(f"[{current}]fade=t=out:st={max(0.0,current_duration-fade)}:d={fade}[{faded_current}]")
            filters.append(f"[{next_label}]fade=t=in:st=0:d={fade}[{faded_next}]")
            filters.append(f"[{faded_current}][{faded_next}]concat=n=2:v=1:a=0[{out_label}]")
            current_duration += next_duration
        else:
            filters.append(f"[{current}][{next_label}]concat=n=2:v=1:a=0[{out_label}]")
            current_duration += next_duration
        current = out_label
    filters.append(f"[{current}]format=yuv420p[vout]")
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
    stems = version["audio_stems"]
    for stem in stems:
        cmd.extend(["-i", str((base / stem["path"]).resolve())])
    native_index = len(scenes) + len(stems)
    cmd.extend(["-i", str((base / version["subtitles"]["native"]).resolve())])
    alternate_index = native_index + 1
    cmd.extend(["-i", str((base / version["subtitles"]["alternate"]).resolve())])
    filters = [build_video_filter(scenes, base)]
    narration_stem_index = next(i for i, s in enumerate(stems) if s["kind"] == "narration")
    audio_labels = []
    for i, stem in enumerate(stems):
        gain = float(stem.get("gain_db", 0))
        filters.append(f"[{len(scenes)+i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume={gain}dB[a{i}]")
        audio_labels.append(f"[a{i}]")
    music = [i for i, s in enumerate(stems) if s["kind"] == "music"]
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
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-c:s", "mov_text", "-movflags", "+faststart", "-shortest", str(output)])
    return cmd


def measure_loudness(path: Path, ffmpeg: str = "ffmpeg") -> dict:
    result = subprocess.run([ffmpeg, "-hide_banner", "-i", str(path), "-map", "0:a:0", "-af", "ebur128=framelog=verbose", "-f", "null", "-"], capture_output=True, text=True, check=True)
    log = result.stderr
    integrated = re.search(r"Integrated loudness:\s+I:\s*(-?\d+(?:\.\d+)?)\s+LUFS", log)
    peak = re.search(r"True peak:\s+Peak:\s*(-?\d+(?:\.\d+)?)\s+dBFS", log)
    if not integrated or not peak:
        raise RenderError("FFmpeg ebur128 did not return integrated loudness and true-peak measurements")
    lufs, dbfs = float(integrated.group(1)), float(peak.group(1))
    if not -17.0 <= lufs <= -15.0:
        raise RenderError(f"Integrated loudness {lufs:.1f} LUFS is outside the -16 ±1 LU target")
    if dbfs > -1.5:
        raise RenderError(f"True peak {dbfs:.1f} dBFS exceeds the -1.5 dBFS ceiling")
    return {"integrated_lufs": lufs, "true_peak_dbfs": dbfs}


def verify_output(path: Path, ffprobe: str = "ffprobe", ffmpeg: str = "ffmpeg") -> dict:
    result = subprocess.run([ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)], capture_output=True, text=True, check=True)
    info = json.loads(result.stdout)
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), {})
    audio = next((s for s in streams if s.get("codec_type") == "audio"), {})
    subs = [s for s in streams if s.get("codec_type") == "subtitle"]
    errors = []
    if (video.get("width"), video.get("height")) != (1920, 1080): errors.append("video must be 1920x1080")
    if video.get("codec_name") != "h264" or video.get("pix_fmt") != "yuv420p": errors.append("video must be H.264/yuv420p")
    if video.get("r_frame_rate") != "30/1": errors.append("video must be 30 fps")
    if audio.get("codec_name") != "aac" or audio.get("sample_rate") != "48000" or audio.get("channels") != 2: errors.append("audio must be AAC stereo/48 kHz")
    if len(subs) != 2: errors.append("exactly two selectable subtitle tracks are required")
    if errors: raise RenderError("; ".join(errors))
    loudness = measure_loudness(path, ffmpeg)
    return {"file": path.name, "duration_sec": float(info["format"]["duration"]), "subtitle_tracks": len(subs), "size_bytes": path.stat().st_size, **loudness}


def render(manifest_path: Path, output_dir: Path, ffmpeg: str = "ffmpeg", ffprobe: str = "ffprobe") -> list[Path]:
    doc = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors = validate_manifest(doc, manifest_path.parent)
    if errors: raise RenderError("\n".join(errors))
    if not shutil.which(ffmpeg) or not shutil.which(ffprobe): raise RenderError("FFmpeg and FFprobe are required")
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    for lang in ("tr", "en"):
        version = doc["versions"][lang]
        out = output_dir / f"{lang.upper()}_REVIEW.mp4"
        subprocess.run(build_command(version, manifest_path.parent, out, ffmpeg), check=True)
        verify_output(out, ffprobe, ffmpeg)
        outputs.append(out)
    return outputs


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Render owner-approved bilingual long-form documentary review masters")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("render/review"))
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.check_only:
            doc = json.loads(args.manifest.read_text(encoding="utf-8"))
            errors = validate_manifest(doc, args.manifest.parent)
            if errors: raise RenderError("\n".join(errors))
            print("Long-form preflight passed; no render performed.")
        else:
            for output in render(args.manifest, args.out):
                print(f"Rendered review master: {output}")
    except (OSError, json.JSONDecodeError, RenderError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Long-form render blocked: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
