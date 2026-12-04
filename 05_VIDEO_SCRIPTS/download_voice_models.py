from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from pathlib import Path

REVISION = "v1.0.0"
BASE = f"https://huggingface.co/rhasspy/piper-voices/resolve/{REVISION}/en/en_US/ljspeech/high"
FILES = {
    "en_US-ljspeech-high.onnx": f"{BASE}/en_US-ljspeech-high.onnx",
    "en_US-ljspeech-high.onnx.json": f"{BASE}/en_US-ljspeech-high.onnx.json",
    "MODEL_CARD": f"{BASE}/MODEL_CARD",
}


class DownloadError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_file(url: str, target: Path, timeout: int = 120) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".part")
    request = urllib.request.Request(url, headers={"User-Agent": "THE-UNKNOWN-FILES/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response, temporary.open("wb") as output:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                output.write(chunk)
        if temporary.stat().st_size < 100:
            raise DownloadError(f"Downloaded file is unexpectedly small: {target.name}")
        temporary.replace(target)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise


def prepare(output_dir: Path) -> dict:
    for filename, url in FILES.items():
        target = output_dir / filename
        if not target.is_file() or target.stat().st_size < 100:
            download_file(url, target)
    card = (output_dir / "MODEL_CARD").read_text(encoding="utf-8", errors="replace").lower()
    if "public domain" not in card or "ljspeech" not in card:
        raise DownloadError("Pinned model card does not identify LJ Speech as public domain; refusing to use this voice")
    manifest = {
        "repository": "rhasspy/piper-voices",
        "revision": REVISION,
        "voice": "en_US-ljspeech-high",
        "model_card": "MODEL_CARD",
        "license_claim": "Public Domain (LJ Speech dataset)",
        "license_url": f"https://huggingface.co/rhasspy/piper-voices/blob/{REVISION}/en/en_US/ljspeech/high/MODEL_CARD",
        "files": {name: {"sha256": sha256_file(output_dir / name), "size_bytes": (output_dir / name).stat().st_size}
                  for name in FILES},
    }
    (output_dir / "download_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Download the pinned English LJ Speech public-domain Piper voice")
    parser.add_argument("--out", type=Path, default=Path("models"))
    args = parser.parse_args(argv)
    try:
        manifest = prepare(args.out)
    except (OSError, DownloadError) as exc:
        parser.exit(1, f"Voice model setup failed: {exc}\n")
    print(f"Prepared {manifest['voice']} ({manifest['revision']}) in {args.out}")
    print("Keep MODEL_CARD and download_manifest.json with the model files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
