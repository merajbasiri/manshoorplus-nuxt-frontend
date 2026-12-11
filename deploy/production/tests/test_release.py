import hashlib
import importlib.util
import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_release", ROOT / "verify-release.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.sha = "a" * 40
        self.tag = "manshoorplus-frontend:seo-" + self.sha[:12]
        cfg = json.dumps({"os":"linux","architecture":"amd64","config":{"User":"node"}}).encode()
        with tarfile.open(self.root / "frontend.tar.gz", "w:gz") as t:
            for name, data in [("manifest.json", json.dumps([{"RepoTags":[self.tag],"Config":"config.json"}]).encode()),("config.json",cfg)]:
                member = tarfile.TarInfo(name)
                member.size = len(data)
                t.addfile(member,io.BytesIO(data))
        for name,value in [("IMAGE.txt",self.tag),("COMMIT.txt",self.sha),("IMAGE_ID.txt","sha256:"+hashlib.sha256(cfg).hexdigest())]:
            (self.root/name).write_text(value+"\n")
        self.checksums()

    def tearDown(self):
        self.temp.cleanup()

    def checksums(self):
        (self.root/"SHA256SUMS").write_text("".join(v.digest(self.root/n)+"  "+n+"\n" for n in sorted(v.NAMES)))

    def test_valid(self):
        self.assertEqual(v.verify(self.root,self.sha,self.root/"frontend.tar.gz"),self.tag)

    def test_wrong_commit(self):
        with self.assertRaises(ValueError):
            v.verify(self.root,"b"*40)

    def test_changed_file(self):
        (self.root/"IMAGE.txt").write_text("other")
        with self.assertRaises(ValueError):
            v.verify(self.root,self.sha)

    def test_wrong_config_even_with_valid_checksums(self):
        (self.root/"IMAGE_ID.txt").write_text("sha256:"+"0"*64)
        self.checksums()
        with self.assertRaises(ValueError):
            v.verify(self.root,self.sha)

    def test_path_traversal(self):
        with (self.root/"SHA256SUMS").open("a") as f:
            f.write("0"*64+"  ../.env\n")
        with self.assertRaises(ValueError):
            v.verify(self.root,self.sha)

    def test_symlink(self):
        (self.root/"IMAGE.txt").unlink()
        (self.root/"IMAGE.txt").symlink_to(self.root/"COMMIT.txt")
        with self.assertRaises(ValueError):
            v.verify(self.root,self.sha)
