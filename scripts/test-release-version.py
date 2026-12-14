import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("release_version", Path(__file__).with_name("release-version.py"))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


class Versions(unittest.TestCase):
    def test_numeric_order(self):
        tags = ["windows-v1.3.0-security.2", "windows-v1.3.0-security.10",
                "windows-v1.3.1", "windows-v1.3.0"]
        self.assertEqual(sorted(tags, key=lambda t: v.key(t, "windows")),
                         [tags[3], tags[0], tags[1], tags[2]])
        self.assertIsNone(v.key("legacy-windows-v1.3.1", "windows"))

    def test_windows(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "windows").mkdir()
            p = root / "windows/security-revision"
            self.assertEqual(v.choose("windows", "v1.3.0", root), "windows-v1.3.0")
            p.write_text("v1.3.0 2\n")
            self.assertEqual(v.choose("windows", "v1.3.0", root), "windows-v1.3.0-security.2")
            with self.assertRaises(ValueError):
                v.choose("windows", "v1.3.1", root)
            p.write_text("v1.3.1 0\n")
            self.assertEqual(v.choose("windows", "v1.3.1", root), "windows-v1.3.1")

    def test_linux(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rev in (1, 2, 10):
                p = root / "security" / ("extra-v1.3.0-security." + str(rev))
                p.mkdir(parents=True)
                (p / "Cargo.lock").write_text("test")
                (p / "upstream-lock.sha").write_text("a" * 40)
            self.assertEqual(v.choose("extra", "v1.3.0", root), "extra-v1.3.0-security.10")
            self.assertEqual(v.choose("extra", "v1.3.1", root), "extra-v1.3.1")

    def test_extra_compatibility_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(v.extra_publish_tag("v1.3.1", root), "extra-v1.3.1")
            marker = root / "release/extra-v1.3.1/compat-revision"
            marker.parent.mkdir(parents=True)
            marker.write_text("1\n")
            self.assertEqual(v.extra_publish_tag("v1.3.1", root), "extra-v1.3.1-compat.1")
            self.assertEqual(v.extra_publish_tag("v1.3.2", root), "extra-v1.3.2")
            marker.write_text("01\n")
            with self.assertRaises(ValueError):
                v.extra_publish_tag("v1.3.1", root)
            marker.write_text("1\n")
            sec = root / "security/extra-v1.3.1-security.1"
            sec.mkdir(parents=True)
            (sec / "Cargo.lock").write_text("test")
            (sec / "upstream-lock.sha").write_text("a" * 40)
            self.assertEqual(v.extra_publish_tag("v1.3.1", root), "extra-v1.3.1-security.1")

    def test_archived_releases(self):
        items = [{"tagName": t, "isDraft": False, "isPrerelease": False}
                 for t in ["legacy-windows-v1.3.1", "windows-v1.3.0-security.1"]]
        self.assertEqual(v.published(items, "windows"), ["windows-v1.3.0-security.1"])


if __name__ == "__main__":
    unittest.main()
