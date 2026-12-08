from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT / ".github" / "workflows" / "render-approved-batch.yml"
SINGLE = ROOT / ".github" / "workflows" / "production.yml"


def test_batch_download_paths_match_caption_artifact_layout():
    text = BATCH.read_text(encoding="utf-8")
    assert 'staging/captions/$topic_id/captions_en.srt' in text
    assert 'staging/captions/$topic_id/transcription_manifest.json' in text
    assert 'staging/captions/$topic_id/captions/' not in text


def test_batch_checks_all_required_artifacts_before_render():
    text = BATCH.read_text(encoding="utf-8")
    for required in (
        'staging/voices/$topic_id/audio/voiceover_tr.wav',
        'staging/voices/$topic_id/audio/voiceover_en.wav',
        'staging/voices/$topic_id/audio/voiceover_manifest.json',
        'staging/captions/$topic_id/captions_en.srt',
        'staging/captions/$topic_id/transcription_manifest.json',
    ):
        assert f'test -s "{required}"' in text


def test_batch_shell_language_variable_is_expanded():
    text = BATCH.read_text(encoding="utf-8")
    assert 'voiceover_${lang}.wav' in text or 'voiceover_${lang}.wav' in BATCH.read_text(encoding="utf-8")
    assert 'Both language tracks use the same visual timeline; pad only the shorter audio.' not in text
    assert 'scales visuals per language' in text


def test_batch_uploads_all_six_language_renders_and_review_materials():
    text = BATCH.read_text(encoding="utf-8")
    for topic in ("t92b658", "t4ff6b5", "t4a109e"):
        for expected in (
            f"production_briefs/{topic}/rendered/*.mp4",
            f"production_briefs/{topic}/scene_assets.json",
            f"production_briefs/{topic}/render_manifest.json",
            f"production_briefs/{topic}/captions/captions_en.srt",
            f"production_briefs/{topic}/captions/transcription_manifest.json",
        ):
            assert expected in text


def test_batch_uses_the_known_successful_voice_and_caption_runs():
    text = BATCH.read_text(encoding="utf-8")
    assert 'default: "48017231799"' in text
    assert 'default: "48024419898"' in text


def test_single_topic_workflow_expands_language_variable():
    text = SINGLE.read_text(encoding="utf-8")
    assert 'voiceover_${lang}.wav' in text
    assert r'voiceover_\${lang}.wav' not in text
