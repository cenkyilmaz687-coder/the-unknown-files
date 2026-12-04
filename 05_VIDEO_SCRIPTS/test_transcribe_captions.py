from pathlib import Path
from types import SimpleNamespace
import sys

sys.path.insert(0, str(Path(__file__).parent))
import transcribe_captions as tc


class FakeModel:
    def transcribe(self, audio, **kwargs):
        return iter([
            SimpleNamespace(start=0.0, end=2.0, text="  Merhaba   dünya. "),
            SimpleNamespace(start=2.0, end=4.0, text="İkinci cümle burada.")
        ]), SimpleNamespace(language="tr", language_probability=0.99)


def test_normalize_segments_cleans_text_and_splits_long_caption():
    segments = [SimpleNamespace(start=0, end=4, text=" ".join(["kelime"] * 20))]
    captions = tc.normalize_segments(segments)
    assert len(captions) > 1
    assert all(len(item["text"]) <= 84 for item in captions)
    assert captions[0]["start_sec"] == 0
    assert captions[-1]["end_sec"] == 4


def test_normalize_segments_rejects_out_of_range_timestamp():
    segments = [SimpleNamespace(start=0, end=61, text="Too long")]
    try:
        tc.normalize_segments(segments)
    except tc.TranscriptionError as exc:
        assert "outside" in str(exc)
    else:
        raise AssertionError("Expected duration rejection")


def test_normalize_segments_rejects_empty_transcription():
    try:
        tc.normalize_segments([])
    except tc.TranscriptionError as exc:
        assert "No speech" in str(exc)
    else:
        raise AssertionError("Expected empty transcription rejection")


def test_transcribe_one_writes_srt_and_review_metadata(tmp_path):
    audio = tmp_path / "voice.wav"
    audio.write_bytes(b"x" * 2048)
    output = tmp_path / "captions_tr.srt"
    record = tc.transcribe_one(audio, output, "tr", FakeModel())
    content = output.read_text(encoding="utf-8")
    assert "00:00:00,000 --> 00:00:02,000" in content
    assert "Merhaba dünya." in content
    assert record["transcription_review_required"] is True
    assert record["caption_count"] == 2


def test_write_srt_uses_sequential_numbering(tmp_path):
    output = tmp_path / "out.srt"
    tc.write_srt([{"start_sec": 0, "end_sec": 1, "text": "One"},
                  {"start_sec": 1, "end_sec": 2, "text": "Two"}], output)
    content = output.read_text(encoding="utf-8")
    assert content.startswith("1\n")
    assert "\n\n2\n" in content

def test_transcribe_one_can_translate_turkish_audio_to_english_subtitles(tmp_path):
    audio = tmp_path / "voice_tr.wav"
    audio.write_bytes(b"x" * 2048)
    output = tmp_path / "captions_en.srt"

    class TranslationModel(FakeModel):
        def transcribe(self, audio_path, **kwargs):
            self.kwargs = kwargs
            return super().transcribe(audio_path, **kwargs)

    model = TranslationModel()
    record = tc.transcribe_one(
        audio, output, "tr", model, task="translate", subtitle_language="en"
    )
    assert model.kwargs["language"] == "tr"
    assert model.kwargs["task"] == "translate"
    assert record["source_language"] == "tr"
    assert record["subtitle_language"] == "en"
    assert record["task"] == "translate"
    assert output.is_file()
