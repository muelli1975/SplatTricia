"""An unusable sidecar must not stop preparation of the whole batch."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from splattricia.cache import build_cache_identity, cache_paths, is_valid_cache, write_cache_record


class CacheMetadataTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.source = root / "photo.jpg"
        self.source.write_bytes(b"photo")
        self.identity = build_cache_identity(self.source, {"name": "weights"}, 720, 35)
        self.ply, self.meta = cache_paths(root, "photo", self.identity)
        self.ply.write_bytes(b"ply")

    def test_bad_metadata_then_valid_record(self):
        for raw in ("[]", "null", "true", "42", '"text"', "{", "{}"):
            with self.subTest(raw=raw):
                self.meta.write_text(raw, encoding="utf-8")
                self.assertFalse(is_valid_cache(self.ply, self.meta, self.identity))
        self.assertEqual(self.ply.read_bytes(), b"ply")
        write_cache_record(self.meta, self.ply, self.source, self.identity)
        self.assertTrue(is_valid_cache(self.ply, self.meta, self.identity))

    def test_same_size_corruption_is_detected_without_touching_files(self):
        write_cache_record(self.meta, self.ply, self.source, self.identity)
        self.ply.write_bytes(b"plx")
        self.assertFalse(is_valid_cache(self.ply, self.meta, self.identity))
        self.assertEqual(self.ply.read_bytes(), b"plx")
        self.assertEqual(self.source.read_bytes(), b"photo")

    def test_previous_records_and_invalid_fingerprints(self):
        write_cache_record(self.meta, self.ply, self.source, self.identity)
        record = json.loads(self.meta.read_text(encoding="utf-8"))
        record.pop("ply_fingerprint")
        self.meta.write_text(json.dumps(record), encoding="utf-8")
        self.assertTrue(is_valid_cache(self.ply, self.meta, self.identity))
        for value in (None, [], "", False):
            record["ply_fingerprint"] = value
            self.meta.write_text(json.dumps(record), encoding="utf-8")
            self.assertFalse(is_valid_cache(self.ply, self.meta, self.identity))

    def test_invalid_size_keeps_source_and_ply(self):
        write_cache_record(self.meta, self.ply, self.source, self.identity)
        raw = self.meta.read_text(encoding="utf-8")
        record = json.loads(raw)
        record["ply_size"] = float("inf")
        self.meta.write_text(json.dumps(record), encoding="utf-8")
        self.assertFalse(is_valid_cache(self.ply, self.meta, self.identity))
        self.assertEqual(self.ply.read_bytes(), b"ply")
        self.assertEqual(self.source.read_bytes(), b"photo")


if __name__ == "__main__":
    unittest.main()
