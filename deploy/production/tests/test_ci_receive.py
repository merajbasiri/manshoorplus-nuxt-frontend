import importlib.util
import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("receiver", Path(__file__).resolve().parents[1] / "ci-receive.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)

class ReceiverTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)
        self.target = self.path / "release"
        self.target.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def archive(self, names):
        with zipfile.ZipFile(self.path / "incoming.zip", "w") as z:
            for name in names:
                z.writestr(name, b"test")
        return self.path / "incoming.zip"

    def test_exact_members(self):
        r.extract_release(self.archive(sorted(r.FILES)), self.target)
        self.assertEqual({p.name for p in self.target.iterdir()}, r.FILES)

    def test_traversal(self):
        with self.assertRaises(ValueError):
            r.extract_release(self.archive(sorted(r.FILES | {"../outside"})), self.target)

    def test_missing(self):
        with self.assertRaises(ValueError):
            r.extract_release(self.archive(["COMMIT.txt"]), self.target)

    def test_symlink(self):
        with zipfile.ZipFile(self.path / "incoming.zip", "w") as z:
            for name in sorted(r.FILES):
                info = zipfile.ZipInfo(name)
                if name == "IMAGE.txt":
                    info.create_system = 3
                    info.external_attr = 0o120777 << 16
                z.writestr(info, "target")
        with self.assertRaises(ValueError):
            r.extract_release(self.path / "incoming.zip", self.target)

    def test_upload_limit(self):
        with patch.object(r, "LIMIT", 4):
            with self.assertRaises(ValueError):
                r.receive(io.BytesIO(b"12345"), self.path / "upload")

    def test_expanded_limit(self):
        with patch.object(r, "LIMIT", 4):
            with self.assertRaises(ValueError):
                r.extract_release(self.archive(sorted(r.FILES)), self.target)
