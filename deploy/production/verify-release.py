#!/usr/bin/env python3
"""Verify the exact archived image configuration, independent of Docker store IDs."""
import hashlib
import json
import re
import sys
import tarfile
from pathlib import Path

NAMES = {"frontend.tar.gz", "IMAGE.txt", "IMAGE_ID.txt", "COMMIT.txt"}

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def config_digest(archive, tag):
    with tarfile.open(archive, "r:*") as t:
        manifest = t.extractfile("manifest.json")
        if manifest is None:
            raise ValueError("Missing manifest")
        entries = json.load(manifest)
        if len(entries) != 1 or entries[0].get("RepoTags") != [tag]:
            raise ValueError("Unexpected image tags")
        member = t.getmember(entries[0]["Config"])
        if not member.isfile() or member.size > 2 * 1024 * 1024:
            raise ValueError("Unexpected config")
        raw = t.extractfile(member).read()
        cfg = json.loads(raw)
        if (cfg.get("os"), cfg.get("architecture")) != ("linux", "amd64"):
            raise ValueError("Wrong platform")
        if cfg.get("config", {}).get("User") != "node":
            raise ValueError("Expected unprivileged runtime user")
        return "sha256:" + hashlib.sha256(raw).hexdigest()

def verify(root, sha, loaded=None):
    if not re.fullmatch(r"[a-f0-9]{40}", sha):
        raise ValueError("Expected full Git commit")
    for name in NAMES | {"SHA256SUMS"}:
        p = root / name
        if p.is_symlink() or not p.is_file():
            raise ValueError("Missing or unsafe file: " + name)
    seen = set()
    for line in (root / "SHA256SUMS").read_text().splitlines():
        m = re.fullmatch(r"([a-f0-9]{64}) [ *]([A-Za-z0-9_.-]+)", line)
        if not m or m[2] not in NAMES or m[2] in seen:
            raise ValueError("Invalid checksum manifest")
        if digest(root / m[2]) != m[1]:
            raise ValueError("Checksum mismatch: " + m[2])
        seen.add(m[2])
    if seen != NAMES:
        raise ValueError("Incomplete checksum manifest")
    if (root / "COMMIT.txt").read_text().strip() != sha:
        raise ValueError("Wrong commit")
    tag = (root / "IMAGE.txt").read_text().strip()
    if tag != "manshoorplus-frontend:seo-" + sha[:12]:
        raise ValueError("Unexpected image tag")
    expected = (root / "IMAGE_ID.txt").read_text().strip()
    if config_digest(root / "frontend.tar.gz", tag) != expected:
        raise ValueError("Original config digest mismatch")
    if loaded is not None and config_digest(loaded, tag) != expected:
        raise ValueError("Loaded config digest mismatch")
    return tag

if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        raise SystemExit("usage: verify-release.py RELEASE_DIR FULL_SHA [LOADED_TAR]")
    print(verify(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]) if len(sys.argv) == 4 else None))
