from __future__ import annotations
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
import generate_thumbnails


class ThumbnailGenerationTests(unittest.TestCase):
    def test_creates_six_1280x720_jpegs(self):
        metadata = {
            "videos": {
                "t92b658": {"tr": {"thumbnail_text": "42.000 YIL ÖNCE"}, "en": {"thumbnail_text": "42,000 YEARS AGO"}},
                "t4ff6b5": {"tr": {"thumbnail_text": "ASTEROİTTE DEV KRATER"}, "en": {"thumbnail_text": "GIANT ASTEROID CRATER"}},
                "t4a109e": {"tr": {"thumbnail_text": "EVRENİN İLK KIRMIZI NOKTASI"}, "en": {"thumbnail_text": "A RED DOT IN THE EARLY UNIVERSE"}},
            }
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "metadata.json"
            src.write_text(json.dumps(metadata, ensure_ascii=False), encoding="utf-8")
            out = root / "thumbs"
            generate_thumbnails.render(json.loads(src.read_text(encoding="utf-8")), out)
            files = sorted(out.glob("*/*.jpg"))
            self.assertEqual(len(files), 6)
            for path in files:
                with Image.open(path) as im:
                    self.assertEqual(im.size, (1280, 720))
                    self.assertEqual(im.format, "JPEG")
                    self.assertGreater(path.stat().st_size, 10000)


if __name__ == "__main__":
    unittest.main()
