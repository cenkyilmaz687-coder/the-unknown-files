import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import prepare_captions as pc


def sample():
    return {
        "tr": [{"start_sec": 0, "end_sec": 2.5, "text": "Türkçe altyazı"},
               {"start_sec": 2.5, "end_sec": 5, "text": "İkinci satır"}],
        "en": [{"start_sec": 0, "end_sec": 2.5, "text": "English caption"},
               {"start_sec": 2.5, "end_sec": 5, "text": "Second line"}],
    }


def test_caption_validation_and_srt_output(tmp_path):
    assert pc.validate_segments(sample()) == []
    paths = pc.prepare_file if hasattr(pc, "prepare_file") else None
    output = tmp_path / "captions_tr.srt"
    pc.write_srt(sample()["tr"], output)
    assert "00:00:00,000 --> 00:00:02,500" in output.read_text(encoding="utf-8")


def test_overlapping_captions_are_rejected():
    data = sample()
    data["en"][1]["start_sec"] = 2
    assert any("overlaps" in error for error in pc.validate_segments(data))


def test_missing_language_is_rejected():
    assert any("en:" in error for error in pc.validate_segments({"tr": sample()["tr"]}))


def test_empty_caption_is_rejected():
    data = sample()
    data["tr"][0]["text"] = " "
    assert any("empty" in error for error in pc.validate_segments(data))
