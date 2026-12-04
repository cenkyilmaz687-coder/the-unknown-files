import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sync_voice_licenses as syncer


def test_sync_copies_exact_license_and_attribution(tmp_path):
    render = tmp_path / "render.json"
    voice = tmp_path / "voice.json"
    render.write_text(json.dumps({"voice_licenses": {}}), encoding="utf-8")
    voice.write_text(json.dumps({"outputs": {
        "tr": {"provider": "FreyaTTS", "model_license": "Apache-2.0",
               "license_url": "https://example.org/tr", "attribution": "Freya",
               "commercial_use_allowed": True},
        "en": {"provider": "Piper", "model_license": "Public Domain",
               "license_url": "https://example.org/en", "attribution": "LJ Speech",
               "commercial_use_allowed": True}
    }}), encoding="utf-8")
    syncer.sync(render, voice)
    result = json.loads(render.read_text(encoding="utf-8"))
    assert result["voice_licenses"]["tr"]["license"] == "Apache-2.0"
    assert result["voice_licenses"]["en"]["commercial_use_allowed"] is True


def test_sync_rejects_unconfirmed_commercial_use(tmp_path):
    render = tmp_path / "render.json"
    voice = tmp_path / "voice.json"
    render.write_text(json.dumps({"voice_licenses": {}}), encoding="utf-8")
    voice.write_text(json.dumps({"outputs": {
        "tr": {"provider": "Freya", "model_license": "Apache-2.0",
               "license_url": "https://example.org/tr", "attribution": "Freya",
               "commercial_use_allowed": False}
    }}), encoding="utf-8")
    try:
        syncer.sync(render, voice)
    except syncer.SyncError as exc:
        assert "not confirmed" in str(exc)
    else:
        raise AssertionError("Unconfirmed commercial use must be rejected")
