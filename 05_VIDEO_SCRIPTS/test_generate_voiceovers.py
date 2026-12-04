import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import generate_voiceovers as gv


def test_voiceover_input_requires_commercial_permission_and_model(tmp_path):
    (tmp_path / "tr.onnx").write_bytes(b"model")
    (tmp_path / "en.onnx").write_bytes(b"model")
    doc = {"voices": {}}
    for lang in ("tr", "en"):
        doc["voices"][lang] = {
            "text": "A narration long enough for testing", "model": f"{lang}.onnx",
            "provider": "Piper", "model_license": "CC-BY-4.0",
            "license_url": "https://example.org/license", "attribution": "Test attribution",
            "commercial_use_allowed": True,
        }
    assert gv.validate_input(doc, tmp_path) == []
    doc["voices"]["tr"]["commercial_use_allowed"] = False
    assert any("commercial-use permission" in error for error in gv.validate_input(doc, tmp_path))


def test_missing_model_is_rejected(tmp_path):
    doc = {"voices": {lang: {"text":"Narration", "model":f"{lang}.onnx", "provider":"Piper",
        "model_license":"CC-BY", "license_url":"https://example.org", "attribution":"Name",
        "commercial_use_allowed":True} for lang in ("tr","en")}}
    assert any("model file is missing" in error for error in gv.validate_input(doc, tmp_path))


def test_model_path_traversal_is_rejected(tmp_path):
    doc = {"voices": {lang: {"text":"Narration", "model":"../voice.onnx", "provider":"Piper",
        "model_license":"CC-BY", "license_url":"https://example.org", "attribution":"Name",
        "commercial_use_allowed":True} for lang in ("tr","en")}}
    assert any("outside the input folder" in error for error in gv.validate_input(doc, tmp_path))
