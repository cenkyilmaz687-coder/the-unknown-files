import json
import shutil
import subprocess
import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).parent))
import render_short as rs


@pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"), reason="FFmpeg and FFprobe are required")
def test_ffmpeg_renders_two_approved_vertical_language_versions(tmp_path):
    for name, color in (("scene_a.png", "blue"), ("scene_b.png", "darkred")):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c={color}:s=720x1280:d=1", "-frames:v", "1", str(tmp_path/name), "-y"], check=True)
    for name, freq in (("tr.wav", "440"), ("en.wav", "550")):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=frequency={freq}:duration=50", "-ac", "1", "-ar", "44100", str(tmp_path/name), "-y"], check=True)
    srt = "1\n00:00:00,000 --> 00:00:04,000\nTest caption\n"
    (tmp_path/"tr.srt").write_text(srt, encoding="utf-8")
    (tmp_path/"en.srt").write_text(srt, encoding="utf-8")
    (tmp_path/"approved_sources.md").write_text("Approved independent source register", encoding="utf-8")
    manifest = {
        "topic_id":"TUF-RENDER-TEST", "source_review_status":"approved", "owner_topic_approval":True,
        "owner_video_approval":False, "approved_sources_file":"approved_sources.md",
        "scenes":[
            {"image":"scene_a.png","duration_sec":25,"asset_source":"Synthetic integration test image","asset_license":"original"},
            {"image":"scene_b.png","duration_sec":25,"asset_source":"Synthetic integration test image","asset_license":"original"}
        ],
        "audio":{"tr":"tr.wav","en":"en.wav"},
        "subtitles":{"tr":"tr.srt","en":"en.srt"},
        "voice_licenses":{"tr":{"provider":"Synthetic test tone","license":"Test-only generated audio"},"en":{"provider":"Synthetic test tone","license":"Test-only generated audio"}}
    }
    manifest_path = tmp_path/"manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    outputs = rs.render(manifest_path, tmp_path/"out", preview=True)
    assert [p.name for p in outputs] == ["TR_PREVIEW.mp4", "EN_PREVIEW.mp4"]
    for output in outputs:
        assert output.is_file() and output.stat().st_size > 100_000
        result = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,profile,level,r_frame_rate", "-show_entries", "format=duration", "-of", "json", str(output)], check=True, capture_output=True, text=True)
        info = json.loads(result.stdout)
        video = next(s for s in info["streams"] if s["codec_type"] == "video")
        audio = next(s for s in info["streams"] if s["codec_type"] == "audio")
        assert (video["width"], video["height"]) == (1080, 1920)
        assert video["codec_name"] == "h264" and video["profile"] == "High" and video["level"] == 41
        assert video["r_frame_rate"] == "30/1"
        assert audio["codec_name"] == "aac"
        assert abs(float(info["format"]["duration"]) - 50.0) < 0.2
