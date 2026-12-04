import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import quality_control as qc


def good_info():
    return {
        "streams": [
            {"codec_type":"video","codec_name":"h264","profile":"High","level":41,
             "width":1080,"height":1920,"r_frame_rate":"30/1","pix_fmt":"yuv420p"},
            {"codec_type":"audio","codec_name":"aac"},
        ],
        "format":{"duration":"50.0"}
    }


def test_valid_mp4_metadata_passes():
    assert qc.validate_probe(good_info()) == []


def test_wrong_dimensions_fail():
    info=good_info(); info["streams"][0]["width"]=720
    assert any("dimensions" in error for error in qc.validate_probe(info))


def test_missing_audio_fails():
    info=good_info(); info["streams"]=info["streams"][:1]
    assert any("no audio" in error for error in qc.validate_probe(info))


def test_wrong_duration_fails():
    info=good_info(); info["format"]["duration"]="30"
    assert any("45 and 60" in error for error in qc.validate_probe(info))


def test_wrong_codec_fails():
    info=good_info(); info["streams"][1]["codec_name"]="mp3"
    assert any("AAC" in error for error in qc.validate_probe(info))
