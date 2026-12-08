import json
import sys
import wave
from pathlib import Path

from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).parent))
import generate_scene_art as art


def write_wav(path: Path, seconds: float):
    rate = 8000
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(b"\0\0" * int(rate * seconds))


@pytest.mark.parametrize("topic_id", ["t92b658", "t4ff6b5", "t4a109e"])
def test_generates_seven_rights_registered_scenes_and_fits_audio(tmp_path, topic_id):
    topic = tmp_path / topic_id
    (topic / "audio").mkdir(parents=True)
    write_wav(topic / "audio" / "voiceover_tr.wav", 51.28)
    write_wav(topic / "audio" / "voiceover_en.wav", 47.10)
    scenes = []
    start = 0
    for i in range(1, 8):
        end = start + 7
        scenes.append({"image": f"assets/scene_{i:02d}.png", "start_sec": start, "end_sec": end})
        start = end
    (topic / "scene_assets.json").write_text(json.dumps({
        "topic_id": topic_id, "approved_sources_file": "approved_sources.md", "scenes": scenes
    }), encoding="utf-8")

    result = art.generate(topic)
    updated = json.loads((topic / "scene_assets.json").read_text(encoding="utf-8"))
    assert result["scene_count"] == 7
    assert result["render_duration"] == 51.28
    assert abs(sum(s["end_sec"] - s["start_sec"] for s in updated["scenes"]) - 51.28) < .001
    assert all(s["asset_source"].startswith("original:") for s in updated["scenes"])
    assert all(s["commercial_use_allowed"] is True for s in updated["scenes"])
    assert all((topic / s["image"]).is_file() for s in updated["scenes"])
    assert all(Image.open(topic / s["image"]).size == (1080, 1920) for s in updated["scenes"])
