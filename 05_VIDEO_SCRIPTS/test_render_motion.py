from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from test_render_short import manifest
import render_short as rs


def test_scenes_have_ken_burns_motion_and_cinematic_grade(tmp_path):
    cmd = rs.build_command(manifest(), tmp_path, "tr", tmp_path / "TR.mp4")
    joined = " ".join(cmd)
    assert "zoompan=" in joined
    assert "vignette=" in joined
    assert "saturation=1.12" in joined
    assert "trim=duration=25" in joined
