import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import render_short as rs


def manifest():
    return {
        "topic_id":"T001", "source_review_status":"ai_checked", "owner_topic_approval":"not_required",
        "owner_video_approval":False, "approved_sources_file":"approved_sources.md",
        "scenes":[
            {"image":"a.png","duration_sec":25,"asset_source":"original:THE UNKNOWN FILES","asset_creator":"THE UNKNOWN FILES","asset_license":"original","asset_license_url":"internal:original-creation-record","asset_attribution":"Original project visual","commercial_use_allowed":True},
            {"image":"b.png","duration_sec":25,"asset_source":"https://example.org/image","asset_creator":"Example creator","asset_license":"cc_by","asset_license_url":"https://creativecommons.org/licenses/by/4.0/","asset_attribution":"Example creator / CC BY 4.0","commercial_use_allowed":True}
        ],
        "audio":{"tr":"tr.wav","en":"en.wav"},
        "subtitles":{"tr":"tr.srt","en":"en.srt"},
        "voice_licenses":{"tr":{"provider":"Local recording","license":"Owner recording rights","license_url":"internal:owner-recording-rights","attribution":"Owner voice","commercial_use_allowed":True},"en":{"provider":"Licensed TTS","license":"Commercial use permitted","license_url":"https://example.org/voice-license","attribution":"Licensed voice provider","commercial_use_allowed":True}}
    }


def make_files(tmp_path):
    for name in ("a.png","b.png","tr.wav","en.wav"):
        (tmp_path/name).write_bytes(b"test")
    srt="""1
00:00:00,000 --> 00:00:02,000
Caption
"""
    (tmp_path/"tr.srt").write_text(srt,encoding="utf-8")
    (tmp_path/"en.srt").write_text(srt,encoding="utf-8")
    (tmp_path/"approved_sources.md").write_text("Approved source register\\nhttps://example.org/source",encoding="utf-8")


def test_valid_manifest_passes_with_probe(tmp_path):
    make_files(tmp_path)
    assert rs.validate_manifest(manifest(),tmp_path,preview=True,duration_probe=lambda p:50)==[]


def test_complete_render_does_not_require_preapproval(tmp_path):
    make_files(tmp_path)
    errors=rs.validate_manifest(manifest(),tmp_path,preview=False,duration_probe=lambda p:50)
    assert errors == []


def test_preview_can_render_before_video_approval(tmp_path):
    make_files(tmp_path)
    errors=rs.validate_manifest(manifest(),tmp_path,preview=True,duration_probe=lambda p:50)
    assert not any("owner_video_approval" in e for e in errors)


def test_scene_duration_outside_shorts_range_rejected(tmp_path):
    make_files(tmp_path); d=manifest(); d["scenes"][1]["duration_sec"]=10
    errors=rs.validate_manifest(d,tmp_path,preview=True,duration_probe=lambda p:35)
    assert any("between 45 and 60" in e for e in errors)


def test_audio_duration_must_remain_in_shorts_range(tmp_path):
    make_files(tmp_path)
    errors=rs.validate_manifest(manifest(),tmp_path,preview=True,duration_probe=lambda p:42)
    assert any("outside the 45–60 second Shorts range" in e for e in errors)


def test_voice_license_record_required(tmp_path):
    make_files(tmp_path); d=manifest(); d["voice_licenses"]["tr"]={"provider":"Piper"}
    errors=rs.validate_manifest(d,tmp_path,preview=True,duration_probe=lambda p:50)
    assert any("voice provider, license URL and attribution" in e for e in errors)


def test_visual_commercial_rights_are_mandatory(tmp_path):
    make_files(tmp_path); d=manifest(); d["scenes"][0]["commercial_use_allowed"] = False
    errors=rs.validate_manifest(d,tmp_path,preview=True,duration_probe=lambda p:50)
    assert any("commercial-use permission" in e for e in errors)


def test_visual_creator_and_license_url_are_mandatory(tmp_path):
    make_files(tmp_path); d=manifest(); d["scenes"][1]["asset_license_url"] = ""
    errors=rs.validate_manifest(d,tmp_path,preview=True,duration_probe=lambda p:50)
    assert any("asset_license_url" in e for e in errors)


def test_voice_commercial_rights_must_be_explicit(tmp_path):
    make_files(tmp_path); d=manifest(); d["voice_licenses"]["en"]["commercial_use_allowed"] = False
    errors=rs.validate_manifest(d,tmp_path,preview=True,duration_probe=lambda p:50)
    assert any("voice commercial-use permission" in e for e in errors)


def test_srt_timecode_required(tmp_path):
    make_files(tmp_path); (tmp_path/"tr.srt").write_text("not an srt",encoding="utf-8")
    errors=rs.validate_manifest(manifest(),tmp_path,preview=True,duration_probe=lambda p:50)
    assert any("valid SRT timecode" in e for e in errors)


def test_ffmpeg_command_has_vertical_output_and_language_subtitles(tmp_path):
    d=manifest(); cmd=rs.build_command(d,tmp_path,"tr",tmp_path/"TR_PREVIEW.mp4")
    joined=" ".join(cmd)
    assert "s=1080x1920" in joined
    assert "tr.srt" in joined
    assert "libx264" in joined
    assert "TR_PREVIEW.mp4" in joined


def test_topic_approval_is_not_a_render_gate(tmp_path):
    make_files(tmp_path); d=manifest(); d["owner_topic_approval"] = False
    errors=rs.validate_manifest(d,tmp_path,preview=True,duration_probe=lambda p:50)
    assert errors == []


def test_approved_source_register_required(tmp_path):
    make_files(tmp_path); (tmp_path/"approved_sources.md").write_text("",encoding="utf-8")
    errors=rs.validate_manifest(manifest(),tmp_path,preview=True,duration_probe=lambda p:50)
    assert any("at least one real source URL" in e for e in errors)


def test_scene_path_traversal_rejected(tmp_path):
    make_files(tmp_path); d=manifest(); d["scenes"][0]["image"] = "../outside.png"
    errors=rs.validate_manifest(d,tmp_path,preview=True,duration_probe=lambda p:50)
    assert any("outside the manifest folder" in e for e in errors)



def test_check_only_cli_validates_without_rendering(tmp_path, monkeypatch, capsys):
    import json
    manifest_path = tmp_path / "render_manifest.json"
    manifest_path.write_text(json.dumps(manifest()), encoding="utf-8")
    monkeypatch.setattr(rs, "validate_manifest", lambda *args, **kwargs: [])
    result = rs.main(["--manifest", str(manifest_path), "--check-only"])
    assert result == 0
    output = capsys.readouterr().out
    assert "Preflight passed" in output
    assert "No video was rendered" in output


def test_check_only_cli_stops_on_validation_errors(tmp_path, monkeypatch):
    import json
    manifest_path = tmp_path / "render_manifest.json"
    manifest_path.write_text(json.dumps(manifest()), encoding="utf-8")
    monkeypatch.setattr(rs, "validate_manifest", lambda *args, **kwargs: ["missing asset rights"])
    try:
        rs.main(["--manifest", str(manifest_path), "--check-only"])
    except SystemExit as exc:
        assert exc.code == 1
    else:
        raise AssertionError("Preflight must fail for invalid rights")



def test_placeholder_visual_rights_are_rejected(tmp_path):
    make_files(tmp_path)
    doc = manifest()
    doc["scenes"][0]["asset_creator"] = "REPLACE_WITH_CREATOR"
    errors = rs.validate_manifest(doc, tmp_path, preview=True, duration_probe=lambda p: 50)
    assert any("asset_creator is missing or still a template placeholder" in error for error in errors)


def test_source_register_requires_real_url(tmp_path):
    make_files(tmp_path)
    (tmp_path / "approved_sources.md").write_text("No source URL recorded", encoding="utf-8")
    errors = rs.validate_manifest(manifest(), tmp_path, preview=True, duration_probe=lambda p: 50)
    assert any("at least one real source URL" in error for error in errors)


def test_voice_license_placeholders_are_rejected(tmp_path):
    make_files(tmp_path)
    doc = manifest()
    doc["voice_licenses"]["en"]["license_url"] = "https://REPLACE_WITH_LICENSE"
    errors = rs.validate_manifest(doc, tmp_path, preview=True, duration_probe=lambda p: 50)
    assert any("not placeholders" in error for error in errors)

def test_english_video_does_not_require_optional_turkish_subtitles(tmp_path):
    make_files(tmp_path)
    doc = manifest()
    doc["subtitles"].pop("en")
    (tmp_path / "en.srt").unlink()
    assert rs.validate_manifest(doc, tmp_path, preview=True, duration_probe=lambda p: 50) == []


def test_turkish_video_requires_english_subtitles(tmp_path):
    make_files(tmp_path)
    doc = manifest()
    doc["subtitles"].pop("tr")
    errors = rs.validate_manifest(doc, tmp_path, preview=True, duration_probe=lambda p: 50)
    assert any("English subtitle SRT is required" in error for error in errors)


def test_render_command_can_omit_optional_english_subtitles(tmp_path):
    doc = manifest()
    doc["subtitles"].pop("en")
    cmd = rs.build_command(doc, tmp_path, "en", tmp_path / "EN.mp4")
    joined = " ".join(cmd)
    assert "subtitles=" not in joined
    assert "[base]" in joined

def test_subtitles_are_wrapped_and_positioned_in_lower_caption_area(tmp_path):
    cmd = rs.build_command(manifest(), tmp_path, "tr", tmp_path / "TR.mp4")
    joined = " ".join(cmd)
    assert "FontSize=48" in joined
    assert "Alignment=2" in joined
    assert "MarginL=90" in joined
    assert "MarginR=90" in joined
    assert "MarginV=300" in joined
    assert "WrapStyle=0" in joined
    assert "loudnorm=I=-16:TP=-1.5:LRA=7" in joined


def test_audio_duration_scales_visual_timeline_per_language(tmp_path):
    d = manifest()
    cmd = rs.build_command(d, tmp_path, "en", tmp_path / "EN.mp4", audio_duration=48)
    joined = " ".join(cmd)
    assert "-t 48" in joined
    assert "duration=24.0" in joined
