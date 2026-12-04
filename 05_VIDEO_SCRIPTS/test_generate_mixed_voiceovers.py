import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
import generate_mixed_voiceovers as gv


def input_doc():
    return {
        "topic_id": "T001",
        "voices": {
            "tr": {
                "engine": "freyatts", "model_id": "freyavoice/freya-tts",
                "text": "Türkçe anlatım metni.", "provider": "FreyaTTS-small",
                "model_license": "Apache-2.0",
                "license_url": "https://github.com/freyavoiceai/FreyaTTS/blob/main/LICENSE",
                "attribution": "FreyaTTS-small by FreyaVoice",
                "commercial_use_allowed": True, "device": "cpu"
            },
            "en": {
                "engine": "piper", "model": "models/en_US-ljspeech-high.onnx",
                "model_config": "models/en_US-ljspeech-high.onnx.json",
                "model_card": "models/MODEL_CARD",
                "text": "English narration text.", "provider": "Piper",
                "model_license": "Public Domain (LJ Speech dataset)",
                "license_url": "https://huggingface.co/rhasspy/piper-voices/blob/v1.0.0/en/en_US/ljspeech/high/MODEL_CARD",
                "attribution": "LJ Speech Dataset; public domain",
                "commercial_use_allowed": True
            }
        }
    }


def test_valid_mixed_voice_input(tmp_path):
    model_dir = tmp_path / "models"
    model_dir.mkdir()
    for name in ("en_US-ljspeech-high.onnx", "en_US-ljspeech-high.onnx.json", "MODEL_CARD"):
        (model_dir / name).write_bytes(b"model")
    (model_dir / "MODEL_CARD").write_text(
        "# Model card for ljspeech\\nDataset: LJ Speech\\nLicense: public domain\\n",
        encoding="utf-8",
    )
    assert gv.validate_input(input_doc(), tmp_path) == []


def test_missing_model_card_is_blocked(tmp_path):
    model_dir = tmp_path / "models"
    model_dir.mkdir()
    for name in ("en_US-ljspeech-high.onnx", "en_US-ljspeech-high.onnx.json"):
        (model_dir / name).write_bytes(b"model")
    assert any("model_card file is missing" in error for error in gv.validate_input(input_doc(), tmp_path))


def test_path_traversal_is_blocked(tmp_path):
    doc = input_doc()
    doc["voices"]["en"]["model"] = "../outside.onnx"
    assert any("model file is missing or outside" in error for error in gv.validate_input(doc, tmp_path))


def test_wrong_engine_is_blocked(tmp_path):
    doc = input_doc()
    doc["voices"]["tr"]["engine"] = "piper"
    assert any("engine must be freyatts" in error for error in gv.validate_input(doc, tmp_path))


def test_commercial_permission_is_required(tmp_path):
    doc = input_doc()
    doc["voices"]["tr"]["commercial_use_allowed"] = False
    assert any("commercial-use permission" in error for error in gv.validate_input(doc, tmp_path))


def test_probe_duration_reads_ffprobe_output(tmp_path):
    wav = tmp_path / "test.wav"
    wav.write_bytes(b"x")
    fake_runner = lambda *a, **k: SimpleNamespace(stdout="52.25")
    assert gv.probe_duration(wav, runner=fake_runner) == 52.25
