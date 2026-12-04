from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

LANGUAGES = ("tr", "en")


class VoiceoverError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_input(doc: dict, base_dir: Path) -> list[str]:
    errors = []
    if not isinstance(doc, dict):
        return ["Voiceover input must be a JSON object"]
    voices = doc.get("voices")
    if not isinstance(voices, dict):
        return ["voices object is required"]
    for lang in LANGUAGES:
        voice = voices.get(lang)
        if not isinstance(voice, dict):
            errors.append(f"{lang}: voice configuration is required")
            continue
        for field in ("text", "model", "provider", "model_license", "license_url", "attribution"):
            if not isinstance(voice.get(field), str) or not voice[field].strip():
                errors.append(f"{lang}: {field} is required")
        model = voice.get("model")
        if isinstance(model, str):
            model_path = (base_dir / model).resolve()
            if base_dir.resolve() not in model_path.parents or not model_path.is_file():
                errors.append(f"{lang}: model file is missing or outside the input folder")
        if voice.get("commercial_use_allowed") is not True:
            errors.append(f"{lang}: commercial-use permission must be explicitly confirmed")
    return errors


def generate(input_path: Path, output_dir: Path, piper: str = "piper", ffprobe: str = "ffprobe") -> list[Path]:
    doc = json.loads(input_path.read_text(encoding="utf-8"))
    errors = validate_input(doc, input_path.parent)
    if errors:
        raise VoiceoverError("\n".join(errors))
    executable = shutil.which(piper)
    if not executable:
        raise VoiceoverError(f"Piper executable not found: {piper}. Install Piper locally; no cloud voice API is called.")
    if not shutil.which(ffprobe):
        raise VoiceoverError(f"FFprobe executable not found: {ffprobe}")
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"topic_id": doc.get("topic_id", ""), "engine": "Piper CLI", "outputs": {}}
    outputs = []
    for lang in LANGUAGES:
        voice = doc["voices"][lang]
        model = (input_path.parent / voice["model"]).resolve()
        target = output_dir / f"voiceover_{lang}.wav"
        try:
            subprocess.run([executable, "--model", str(model), "--output_file", str(target)],
                           input=voice["text"].strip(), text=True, capture_output=True, check=True)
        except subprocess.CalledProcessError as exc:
            raise VoiceoverError(f"{lang}: Piper failed: {exc.stderr[-1200:]}") from exc
        if not target.is_file() or target.stat().st_size < 1024:
            raise VoiceoverError(f"{lang}: Piper did not create a valid WAV file")
        probe = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration",
                                "-of", "default=noprint_wrappers=1:nokey=1", str(target)],
                               capture_output=True, text=True, check=True)
        duration = float(probe.stdout.strip())
        if not 45 <= duration <= 60:
            raise VoiceoverError(f"{lang}: generated narration is {duration:.2f}s; target is 45–60s")
        manifest["outputs"][lang] = {
            "file": target.name, "duration_seconds": round(duration, 3),
            "sha256": sha256_file(target), "provider": voice["provider"],
            "model_license": voice["model_license"], "license_url": voice["license_url"],
            "commercial_use_allowed": True, "attribution": voice["attribution"],
        }
        outputs.append(target)
    (output_dir / "voiceover_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return outputs


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate local Turkish and English voiceovers with licensed Piper models")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("production_output/audio"))
    parser.add_argument("--piper", default="piper")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args(argv)
    try:
        outputs = generate(args.input, args.out, args.piper, args.ffprobe)
    except (OSError, json.JSONDecodeError, VoiceoverError, subprocess.SubprocessError, ValueError) as exc:
        parser.exit(1, f"Voiceover generation blocked: {exc}\n")
    for output in outputs:
        print(f"Generated: {output}")
    print("Check each model's actual license and attribution terms before monetized use.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
