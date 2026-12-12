from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


class AudioMixError(ValueError):
    pass


def safe_path(base: Path, value: str) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        return None
    root = base.resolve()
    candidate = (base / value).resolve()
    return candidate if candidate == root or root in candidate.parents else None


def build_mix_command(stems: list[dict], base: Path, output: Path, ffmpeg: str = "ffmpeg") -> list[str]:
    if not stems or not any(s.get("kind") == "narration" for s in stems):
        raise AudioMixError("At least one narration stem is required")
    cmd = [ffmpeg, "-hide_banner", "-y"]
    for stem in stems:
        path = safe_path(base, stem.get("path"))
        if path is None or not path.is_file():
            raise AudioMixError(f"Missing or unsafe audio stem: {stem.get('path')}")
        cmd.extend(["-i", str(path)])
    filters = []
    narration_idx = next(i for i, s in enumerate(stems) if s.get("kind") == "narration")
    labels = []
    for i, stem in enumerate(stems):
        gain = float(stem.get("gain_db", 0.0))
        volume = f"volume={gain}dB"
        label = f"a{i}"
        filters.append(f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,{volume}[{label}]")
        labels.append(f"[{label}]")
    music_indices = [i for i, s in enumerate(stems) if s.get("kind") == "music"]
    if music_indices:
        # Duck each music bed against the narration signal; preserve the narration stem.
        ducked = []
        for j, idx in enumerate(music_indices):
            out_label = f"duck{j}"
            filters.append(f"[a{idx}][a{narration_idx}]sidechaincompress=threshold=0.025:ratio=8:attack=25:release=650[{out_label}]")
            ducked.append(f"[{out_label}]")
        mix_labels = [f"[a{i}]" for i in range(len(stems)) if i not in music_indices] + ducked
    else:
        mix_labels = labels
    filters.append("".join(mix_labels) + f"amix=inputs={len(mix_labels)}:duration=longest:dropout_transition=2,alimiter=limit=0.84,loudnorm=I=-16:TP=-1.5:LRA=7[mix]")
    cmd.extend(["-filter_complex", ";".join(filters), "-map", "[mix]", "-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2", str(output)])
    return cmd


def mix(stems: list[dict], base: Path, output: Path, ffmpeg: str = "ffmpeg") -> Path:
    if not shutil.which(ffmpeg):
        raise AudioMixError(f"FFmpeg not found: {ffmpeg}")
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(build_mix_command(stems, base, output, ffmpeg), check=True)
    return output


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Mix long-form narration/music/ambience/SFX stems")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--language", choices=("tr", "en"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        doc = json.loads(args.manifest.read_text(encoding="utf-8"))
        stems = doc["versions"][args.language]["audio_stems"]
        mix(stems, args.manifest.parent, args.out)
    except (OSError, KeyError, ValueError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Audio mix blocked: {exc}\n")
    print(f"Created mix: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
