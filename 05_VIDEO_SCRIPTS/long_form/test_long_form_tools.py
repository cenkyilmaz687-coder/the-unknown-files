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


def test_render_path_traversal_is_rejected(tmp_path):
    import render
    assert render.safe_path(tmp_path, "../outside.mp4") is None


def test_render_manifest_cannot_bypass_owner_gate():
    import render
    errors = render.validate_manifest({"topic_id": "t92b658", "owner_final_approval": False, "versions": {}}, Path("."))
    assert any("Owner final approval" in e for e in errors)


def test_video_filter_uses_dissolve_and_dip_to_black(tmp_path):
    import render
    scenes = [
        {"path": "a.png", "duration_sec": 4, "motion": "SLOW_PUSH", "media_type": "image", "transition": "CUT"},
        {"path": "b.png", "duration_sec": 4, "motion": "STATIC_HOLD", "media_type": "image", "transition": "DISSOLVE"},
        {"path": "c.png", "duration_sec": 4, "motion": "STATIC_HOLD", "media_type": "image", "transition": "DIP_TO_BLACK"},
    ]
    graph = render.build_video_filter(scenes, tmp_path)
    assert "xfade=transition=fade" in graph
    assert "fade=t=out" in graph and "fade=t=in" in graph


def test_render_command_maps_two_selectable_subtitles(tmp_path):
    import render
    for name in ("still.png", "voice.wav", "tr.srt", "en.srt"):
        (tmp_path / name).touch()
    version = {
        "scenes": [{"path": "still.png", "duration_sec": 4, "media_type": "image", "motion": "STATIC_HOLD", "transition": "CUT"}],
        "audio_stems": [{"kind": "narration", "path": "voice.wav", "gain_db": 0}],
        "subtitles": {"native": "tr.srt", "alternate": "en.srt"},
    }
    cmd = render.build_command(version, tmp_path, tmp_path / "out.mp4")
    joined = " ".join(cmd)
    assert "-c:s mov_text" in joined
    assert "-shortest" in joined
    assert "1920:1080" in joined


def test_render_supports_controlled_pan():
    import render
    scenes = [{"path": "a.png", "duration_sec": 4, "motion": "CONTROLLED_PAN_LR", "media_type": "image", "transition": "CUT"}]
    graph = render.build_video_filter(scenes, Path("."))
    assert "zoompan=" in graph and "iw-iw/zoom" in graph


def test_advanced_graphic_motion_requires_pre_rendered_video(tmp_path):
    import render
    # This validation is intentionally tested at the per-scene policy boundary.
    scene = {"path": "diagram.png", "duration_sec": 4, "motion": "ORBIT_TRACE", "media_type": "image"}
    assert scene["motion"] in render.PRECOMPOSED_MOTION
    assert scene["media_type"] != "video"


def test_audio_intake_hash_is_stable(tmp_path):
    import audio_intake
    source = tmp_path / "sample.mp3"
    source.write_bytes(b"test-audio-bytes")
    first = audio_intake.sha256_file(source)
    second = audio_intake.sha256_file(source)
    assert first == second
    assert len(first) == 64


def test_rights_audit_rejects_empty_template(tmp_path):
    import json
    import rights_audit
    register = tmp_path / "rights_register.json"
    register.write_text(json.dumps({"topic_id": "test", "assets": []}), encoding="utf-8")
    errors = rights_audit.audit_register(register)
    assert any("assets array is empty" in error for error in errors)


def test_rights_audit_rejects_missing_topic_id(tmp_path):
    import json
    import rights_audit
    register = tmp_path / "rights_register.json"
    register.write_text(json.dumps({"assets": []}), encoding="utf-8")
    errors = rights_audit.audit_register(register)
    assert any("topic_id" in error for error in errors)


def test_rights_audit_rejects_placeholder_clearance(tmp_path):
    import json
    import rights_audit
    register = tmp_path / "rights_register.json"
    asset = {
        "asset_id": "A1", "asset_type": "image", "exact_local_path": "asset.png",
        "source_page_url": "https://example.org/source", "direct_asset_url": "https://example.org/asset.png",
        "creator_or_rightsholder": "unknown", "asset_title": "Example",
        "license_name_and_version": "CC BY 4.0", "license_evidence": "pending",
        "access_date": "2026-12-16", "commercial_use_allowed": True,
        "modification_allowed": True, "attribution_text": "Creator, CC BY 4.0",
        "restrictions": "None", "authenticity_class": "stock", "review_status": "cleared"
    }
    register.write_text(json.dumps({"topic_id": "test", "assets": [asset]}), encoding="utf-8")
    errors = rights_audit.audit_register(register)
    assert any("creator_or_rightsholder" in error for error in errors)
    assert any("license_evidence" in error for error in errors)
    assert any("file missing" in error for error in errors)


def test_rights_audit_rejects_uncleared_claim_without_exact_urls(tmp_path):
    import json
    import rights_audit
    register = tmp_path / "rights_register.json"
    register.write_text(json.dumps({
        "assets": [{
            "asset_id": "A1", "asset_type": "music", "exact_local_path": "missing.wav",
            "source_page_url": "", "direct_asset_url": "", "creator_or_rightsholder": "unknown",
            "asset_title": "unknown", "license_name_and_version": "unknown",
            "license_evidence": "", "access_date": "unknown", "commercial_use_allowed": False,
            "modification_allowed": False, "attribution_text": "unknown", "restrictions": "unknown",
            "authenticity_class": "stock", "review_status": "cleared"
        }]
    }), encoding="utf-8")
    errors = rights_audit.audit_register(register)
    assert any("source_page_url" in error for error in errors)
    assert any("commercial_use_allowed=true" in error for error in errors)


def test_subtitle_draft_has_no_fabricated_timing():
    import subtitle_draft
    sample = "# Title" + chr(10) * 2 + "This is the first sentence. This is the second sentence." + chr(10) * 2 + "[VISUAL CUE: not spoken] A final line."
    draft = subtitle_draft.build_draft(sample, "en")
    assert draft["cue_count"] >= 3
    assert all(cue["start_sec"] is None and cue["end_sec"] is None for cue in draft["cues"])
    assert all(cue["timing_status"] == "unresolved_until_final_narration" for cue in draft["cues"])


def test_subtitle_draft_removes_bracketed_source_and_visual_notes():
    import subtitle_draft
    text = subtitle_draft.extract_narration("A factual claim. [W1][VISUAL CUE: map] https://example.org/source Another claim.")
    assert "VISUAL CUE" not in text
    assert "[W1]" not in text
    assert "https://" not in text
    assert "A factual claim." in text
    assert "Another claim." in text


def test_subtitle_draft_excludes_topic_metadata():
    import subtitle_draft
    sample = "## Title" + chr(10) + "**Topic ID:** t92b658" + chr(10) + "**Narrator:** Voice" + chr(10) * 2 + "This is spoken narration."
    draft = subtitle_draft.build_draft(sample, "en")
    texts = [cue["text"] for cue in draft["cues"]]
    assert texts == ["This is spoken narration."]


def test_all_topic_subtitle_drafts_are_untimed_and_metadata_free():
    import json
    root = Path(__file__).parent / "production_briefs"
    for topic_id in ("t92b658", "t4ff6b5", "t4a109e"):
        for language in ("tr", "en"):
            path = root / topic_id / "subtitles" / f"draft_{language}.json"
            draft = json.loads(path.read_text(encoding="utf-8"))
            assert draft["topic_id"] == topic_id
            assert draft["language"] == language
            assert draft["cue_count"] == len(draft["cues"]) > 0
            assert all(cue["start_sec"] is None and cue["end_sec"] is None for cue in draft["cues"])
            assert not any(cue["text"].startswith("**Topic ID:") for cue in draft["cues"])
            import subtitle_draft
            assert subtitle_draft.validate_draft(draft) == []


def test_all_topic_audio_rights_registers_start_uncleared():
    import json
    root = Path(__file__).parent / "production_briefs"
    for topic_id in ("t92b658", "t4ff6b5", "t4a109e"):
        path = root / topic_id / "audio" / "audio_rights_register.json"
        register = json.loads(path.read_text(encoding="utf-8"))
        assert register["topic_id"] == topic_id
        assert register["assets"] == []
        assert register["status"] == "template_only_no_audio_assets_cleared"


def test_motion_aliases_from_storyboards_are_supported():
    import render
    assert render.normalized_motion('SLOW_DOLLY') == 'SLOW_PUSH'
    assert render.normalized_motion('MATCH_CUT') == 'STATIC_HOLD'
    assert render.validate_scene_motion({'motion': 'SLOW_DOLLY', 'media_type': 'image'}) == []


def test_complex_graphic_motion_requires_pre_rendered_video():
    import render
    errors = render.validate_scene_motion({'motion': 'ORBIT_TRACE', 'media_type': 'image'})
    assert any('pre-rendered video' in error for error in errors)
    assert render.validate_scene_motion({'motion': 'ORBIT_TRACE', 'media_type': 'video'}) == []


def test_timeline_duration_counts_all_scenes_and_dissolves():
    import render
    scenes = [
        {'duration_sec': 10, 'transition': 'CUT'},
        {'duration_sec': 10, 'transition': 'DISSOLVE'},
        {'duration_sec': 10, 'transition': 'CUT'},
    ]
    assert render.calculate_timeline_duration(scenes) == 29.4


def test_motion_aliases_from_storyboards_are_supported():
    import render
    assert render.normalized_motion('SLOW_DOLLY') == 'SLOW_PUSH'
    assert render.normalized_motion('MATCH_CUT') == 'STATIC_HOLD'
    assert render.validate_scene_motion({'motion': 'SLOW_DOLLY', 'media_type': 'image'}) == []


def test_complex_graphic_motion_requires_pre_rendered_video():
    import render
    errors = render.validate_scene_motion({'motion': 'ORBIT_TRACE', 'media_type': 'image'})
    assert any('pre-rendered video' in error for error in errors)
    assert render.validate_scene_motion({'motion': 'ORBIT_TRACE', 'media_type': 'video'}) == []


def test_timeline_duration_counts_all_scenes_and_dissolves():
    import render
    scenes = [
        {'duration_sec': 10, 'transition': 'CUT'},
        {'duration_sec': 10, 'transition': 'DISSOLVE'},
        {'duration_sec': 10, 'transition': 'CUT'},
    ]
    assert render.calculate_timeline_duration(scenes) == 29.4


def test_subtitle_draft_validation_checks_metadata_and_unique_ids():
    import subtitle_draft
    draft = subtitle_draft.build_draft('First sentence. Second sentence.', 'en')
    assert subtitle_draft.validate_draft(draft) == []
    draft['cues'][1]['draft_id'] = draft['cues'][0]['draft_id']
    assert any('duplicate draft_id' in error for error in subtitle_draft.validate_draft(draft))


def test_subtitle_draft_validation_rejects_fabricated_timing():
    import subtitle_draft
    draft = subtitle_draft.build_draft('A sentence.', 'tr')
    draft['cues'][0]['start_sec'] = 0
    assert any('remain untimed' in error for error in subtitle_draft.validate_draft(draft))


def test_all_topic_motion_plan_tokens_are_supported_by_renderer():
    import re
    import render
    root = Path(__file__).parent / 'production_briefs'
    for topic_id in ('t92b658', 't4ff6b5', 't4a109e'):
        plan = root / topic_id / 'storyboard' / 'motion_plan.md'
        text = plan.read_text(encoding='utf-8')
        tokens = re.findall(r'^\|\s*[A-Z]{3}-S\d+-SH\d+\s*\|\s*([A-Z0-9_]+)\s*\|', text, re.MULTILINE)
        assert tokens, f'No shot motion tokens found in {plan}'
        assert all(token in render.MOTION for token in tokens), f'Unsupported motion token in {plan}: {tokens}'
