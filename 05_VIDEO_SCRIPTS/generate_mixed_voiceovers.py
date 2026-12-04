from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


class VoiceoverError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inside(base: Path, value: str) -> Path | None:
    if not isinstance(value, str) or not value.strip():
        return None
    root = base.resolve()
    path = (base / value).resolve()
    return path if path != root and root in path.parents else None


def validate_input(doc: dict, base_dir: Path) -> list[str]:
    errors = []
    if not isinstance(doc, dict):
        return ["Voiceover input must be a JSON object"]
    voices = doc.get("voices")
    if not isinstance(voices, dict):
        return ["voices object is required"]
    for lang, expected_engine in (("tr", "freyatts"), ("en", "piper")):
        voice = voices.get(lang)
        if not isinstance(voice, dict):
            errors.append(f"{lang}: voice configuration is required")
            continue
        if voice.get("engine") != expected_engine:
            errors.append(f"{lang}: engine must be {expected_engine}")
        for field in ("text", "provider", "model_license", "license_url", "attribution"):
            if not isinstance(voice.get(field), str) or not voice[field].strip():
                errors.append(f"{lang}: {field} is required")
        if voice.get("commercial_use_allowed") is not True:
            errors.append(f"{lang}: commercial-use permission must be explicitly confirmed")
        if expected_engine == "freyatts":
            if voice.get("model_id") != "freyavoice/freya-tts":
                errors.append("tr: model_id must be the reviewed FreyaTTS-small model")
            if voice.get("model_license") != "Apache-2.0":
                errors.append("tr: model_license must match the reviewed FreyaTTS-small Apache-2.0 license")
            if voice.get("license_url") != "https://github.com/freyavoiceai/FreyaTTS/blob/main/LICENSE":
                errors.append("tr: license_url must point to the official FreyaTTS license")
            if voice.get("provider") != "FreyaTTS-small":
                errors.append("tr: provider must identify FreyaTTS-small")
        else:
            if voice.get("model") != "models/en_US-ljspeech-high.onnx":
                errors.append("en: only the reviewed en_US-ljspeech-high voice is allowed by this preset")
            if voice.get("model_license") != "Public Domain (LJ Speech dataset)":
                errors.append("en: model_license must match the reviewed public-domain LJ Speech model card")
            expected_card_url = "https://huggingface.co/rhasspy/piper-voices/blob/v1.0.0/en/en_US/ljspeech/high/MODEL_CARD"
            if voice.get("license_url") != expected_card_url:
                errors.append("en: license_url must point to the pinned v1.0.0 model card")
            model = inside(base_dir, voice.get("model"))
            card = inside(base_dir, voice.get("model_card"))
            config = inside(base_dir, voice.get("model_config"))
            for label, path in (("model", model), ("model_card", card), ("model_config", config)):
                if path is None or not path.is_file():
                    errors.append(f"en: {label} file is missing or outside the input folder")
            if card is not None and card.is_file():
                card_text = card.read_text(encoding="utf-8", errors="replace").lower()
                if "public domain" not in card_text or "ljspeech" not in card_text:
                    errors.append("en: downloaded MODEL_CARD does not confirm the LJ Speech public-domain source")
    return errors


def probe_duration(path: Path, ffprobe: str = "ffprobe", runner=subprocess.run) -> float:
    result = runner(
        [ffprobe, "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    try:
        return float(result.stdout.strip())
    except ValueError as exc:
        raise VoiceoverError(f"Could not read generated audio duration: {path}") from exc


def generate(input_path: Path, output_dir: Path, piper: str = "piper",
             ffprobe: str = "ffprobe", freyatts_path: Path | None = None,
             freya_class=None, runner=subprocess.run) -> list[Path]:
    doc = json.loads(input_path.read_text(encoding="utf-8"))
    errors = validate_input(doc, input_path.parent)
    if errors:
        raise VoiceoverError("\n".join(errors))
    piper_executable = shutil.which(piper)
    if not piper_executable:
        raise VoiceoverError(f"Piper executable not found: {piper}")
    if not shutil.which(ffprobe):
        raise VoiceoverError(f"FFprobe executable not found: {ffprobe}")
    if freyatts_path:
        vendor = freyatts_path.resolve()
        if not vendor.is_dir():
            raise VoiceoverError(f"FreyaTTS source folder not found: {vendor}")
        sys.path.insert(0, str(vendor))
    if freya_class is None:
        try:
            from freyatts import FreyaTTS as freya_class
        except ImportError as exc:
            raise VoiceoverError(
                "FreyaTTS is not installed. Clone freyavoiceai/FreyaTTS and install its requirements."
            ) from exc

    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    manifest = {"topic_id": doc.get("topic_id", ""), "engines": {}, "outputs": {}}

    tr = doc["voices"]["tr"]
    try:
        tts = freya_class.from_pretrained(tr["model_id"], device=tr.get("device", "cpu"))
        waveform = tts.synthesize(tr["text"].strip())
        tr_target = output_dir / "voiceover_tr.wav"
        tts.save_wav(waveform, str(tr_target))
    except Exception as exc:
        raise VoiceoverError(f"tr: FreyaTTS synthesis failed: {exc}") from exc
    if not tr_target.is_file() or tr_target.stat().st_size < 1024:
        raise VoiceoverError("tr: FreyaTTS did not create a valid WAV file")
    tr_duration = probe_duration(tr_target, ffprobe, runner)
    if not 45 <= tr_duration <= 60:
        raise VoiceoverError(f"tr: generated narration is {tr_duration:.2f}s; target is 45–60s")
    manifest["engines"]["tr"] = "FreyaTTS-small"
    manifest["outputs"]["tr"] = {
        "file": tr_target.name, "duration_seconds": round(tr_duration, 3),
        "sha256": sha256_file(tr_target), "provider": tr["provider"],
        "model_license": tr["model_license"], "license_url": tr["license_url"],
        "commercial_use_allowed": True, "attribution": tr["attribution"],
    }
    outputs.append(tr_target)

    en = doc["voices"]["en"]
    model = inside(input_path.parent, en["model"])
    en_target = output_dir / "voiceover_en.wav"
    try:
        runner([piper_executable, "--model", str(model), "--output_file", str(en_target)],
               input=en["text"].strip(), text=True, capture_output=True, check=True)
    except subprocess.CalledProcessError as exc:
        raise VoiceoverError(f"en: Piper failed: {exc.stderr[-1200:]}") from exc
    if not en_target.is_file() or en_target.stat().st_size < 1024:
        raise VoiceoverError("en: Piper did not create a valid WAV file")
    en_duration = probe_duration(en_target, ffprobe, runner)
    if not 45 <= en_duration <= 60:
        raise VoiceoverError(f"en: generated narration is {en_duration:.2f}s; target is 45–60s")
    manifest["engines"]["en"] = "Piper / en_US-ljspeech-high"
    manifest["outputs"]["en"] = {
        "file": en_target.name, "duration_seconds": round(en_duration, 3),
        "sha256": sha256_file(en_target), "provider": en["provider"],
        "model_license": en["model_license"], "license_url": en["license_url"],
        "commercial_use_allowed": True, "attribution": en["attribution"],
        "model_card_file": en["model_card"],
    }
    outputs.append(en_target)

    (output_dir / "voiceover_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return outputs


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Generate Turkish FreyaTTS and English Piper voiceovers locally")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("production_output/audio"))
    parser.add_argument("--freyatts-path", type=Path, help="Local clone of https://github.com/freyavoiceai/FreyaTTS")
    parser.add_argument("--piper", default="piper")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args(argv)
    try:
        outputs = generate(args.input, args.out, args.piper, args.ffprobe, args.freyatts_path)
    except (OSError, json.JSONDecodeError, VoiceoverError, subprocess.SubprocessError, ValueError) as exc:
        parser.exit(1, f"Voiceover generation blocked: {exc}\n")
    for output in outputs:
        print(f"Generated: {output}")
    print("Listen to both tracks; verify names, pronunciation, pacing and commercial-use attribution before rendering.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
