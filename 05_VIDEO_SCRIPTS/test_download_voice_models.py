import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import download_voice_models as dl


def test_download_manifest_contains_hashes_and_pinned_revision(tmp_path, monkeypatch):
    def fake_download(url, target, timeout=120):
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.name == "MODEL_CARD":
            target.write_text("# Model card for ljspeech\nLicense: public domain\n", encoding="utf-8")
        else:
            target.write_bytes(b"x" * 256)
    monkeypatch.setattr(dl, "download_file", fake_download)
    result = dl.prepare(tmp_path)
    assert result["revision"] == "v1.0.0"
    assert result["voice"] == "en_US-ljspeech-high"
    assert set(result["files"]) == set(dl.FILES)
    assert all(len(item["sha256"]) == 64 for item in result["files"].values())


def test_refuses_model_card_without_public_domain_license(tmp_path, monkeypatch):
    def fake_download(url, target, timeout=120):
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("License: non-commercial", encoding="utf-8") if target.name == "MODEL_CARD" else target.write_bytes(b"x" * 256)
    monkeypatch.setattr(dl, "download_file", fake_download)
    try:
        dl.prepare(tmp_path)
    except dl.DownloadError as exc:
        assert "public domain" in str(exc)
    else:
        raise AssertionError("Unclear voice license must be rejected")
