from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import audio_mix
import subtitles


def test_audio_mix_requires_narration():
    try:
        audio_mix.build_mix_command([], Path("."), Path("out.wav"))
    except audio_mix.AudioMixError as exc:
        assert "narration" in str(exc).lower()
    else:
        raise AssertionError("narration requirement was not enforced")


def test_audio_mix_ducks_music(tmp_path):
    narration = tmp_path / "voice.wav"
    music = tmp_path / "music.wav"
    narration.touch()
    music.touch()
    cmd = audio_mix.build_mix_command([
        {"kind": "narration", "path": "voice.wav", "gain_db": 0},
        {"kind": "music", "path": "music.wav", "gain_db": -22},
    ], tmp_path, tmp_path / "mix.wav")
    assert "sidechaincompress" in " ".join(cmd)
    assert "loudnorm=I=-16:TP=-1.5" in " ".join(cmd)


def test_subtitle_wrap_two_lines():
    lines = subtitles.wrap_text("The evidence does not establish the exact route")
    assert len(lines) <= 2


def test_subtitle_rejects_three_lines():
    try:
        subtitles.wrap_text("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen")
    except subtitles.SubtitleError:
        pass
    else:
        raise AssertionError("three-line cue was accepted")


def test_subtitle_detects_overlap_and_cps():
    errors = subtitles.validate_segments([
        {"start_sec": 0, "end_sec": 1.2, "text": "This caption is much too long to read comfortably"},
        {"start_sec": 1.0, "end_sec": 2.0, "text": "Overlap"},
    ], 2.0)
    assert any("overlaps" in e for e in errors)
    assert any("CPS" in e for e in errors)


def test_subtitle_srt_roundtrip(tmp_path):
    source = [{"start_sec": 0.0, "end_sec": 2.5, "text": "Merhaba dünya"}]
    path = tmp_path / "tr.srt"
    subtitles.write_srt(source, path)
    parsed = subtitles.parse_srt(path)
    assert parsed[0]["text"] == "Merhaba dünya"
    assert parsed[0]["end_sec"] == 2.5
