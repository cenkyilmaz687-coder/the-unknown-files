from pathlib import Path
from types import ModuleType, SimpleNamespace
import json
import sys

sys.path.insert(0, str(Path(__file__).parent))
import transcribe_captions as tc


def test_split_script_cleans_text_and_splits_long_caption():
    chunks = tc.split_script("  " + " ".join(["kelime"] * 20) + "  ")
    assert len(chunks) > 1
    assert all(len(chunk) <= 84 for chunk in chunks)
    assert "  " not in " ".join(chunks)


def test_source_time_anchors_rejects_out_of_range_timestamp():
    segments = [SimpleNamespace(start=0, end=61, text="Too long")]
    try:
        tc.source_time_anchors(segments)
    except tc.TranscriptionError as exc:
        assert "outside" in str(exc)
    else:
        raise AssertionError("Expected duration rejection")


def test_source_time_anchors_rejects_empty_transcription():
    try:
        tc.source_time_anchors([])
    except tc.TranscriptionError as exc:
        assert "No Turkish speech" in str(exc)
    else:
        raise AssertionError("Expected empty transcription rejection")


def test_align_approved_english_returns_monotonic_caption_timing():
    captions = tc.align_approved_english(
        ["The first approved sentence.", "The second approved sentence."],
        [(0.0, 0.0), (0.5, 2.0), (1.0, 4.0)],
    )
    assert len(captions) == 2
    assert captions[0]["start_sec"] == 0
    assert captions[-1]["end_sec"] == 4
    assert captions[0]["end_sec"] <= captions[1]["start_sec"]


def test_write_srt_uses_sequential_numbering(tmp_path):
    output = tmp_path / "out.srt"
    tc.write_srt([{"start_sec": 0, "end_sec": 1, "text": "One"},
                  {"start_sec": 1, "end_sec": 2, "text": "Two"}], output)
    content = output.read_text(encoding="utf-8")
    assert content.startswith("1\n")
    assert "\n\n2\n" in content
    assert "00:00:00,000 --> 00:00:01,000" in content


def test_generate_uses_approved_script_not_whisper_words(tmp_path, monkeypatch):
    audio = tmp_path / "voice_tr.wav"
    audio.write_bytes(b"x" * 2048)
    script = tmp_path / "voiceover_input.json"
    approved = "This is the exact approved English narration."
    script.write_text(json.dumps({"voices": {"en": {"text": approved}}}), encoding="utf-8")

    class FakeModel:
        def __init__(self, *args, **kwargs):
            pass
        def transcribe(self, audio_path, **kwargs):
            return iter([
                SimpleNamespace(start=0.0, end=2.0, text="Türkçe tanıma metni"),
                SimpleNamespace(start=2.0, end=4.0, text="başka Türkçe kelimeler"),
            ]), SimpleNamespace(language="tr", language_probability=0.99)

    fake_module = ModuleType("faster_whisper")
    fake_module.WhisperModel = FakeModel
    monkeypatch.setitem(sys.modules, "faster_whisper", fake_module)

    outputs = tc.generate(audio, script, tmp_path / "captions")
    srt = outputs[0].read_text(encoding="utf-8")
    manifest = json.loads((tmp_path / "captions" / "transcription_manifest.json").read_text(encoding="utf-8"))
    assert approved in srt
    assert "Türkçe tanıma metni" not in srt
    assert manifest["outputs"][0]["human_sync_review_required"] is True
    assert manifest["outputs"][0]["subtitle_text_source"] == str(script)
