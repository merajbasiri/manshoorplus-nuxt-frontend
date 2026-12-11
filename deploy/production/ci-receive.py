#!/usr/bin/python3
"""Root-owned entrypoint accepting only a bounded, exact frontend release ZIP on stdin."""
import fcntl
import importlib.util
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

LIMIT = 512 * 1024 * 1024
FILES = {"frontend.tar.gz", "IMAGE.txt", "IMAGE_ID.txt", "COMMIT.txt", "SHA256SUMS"}
TOOLS = Path("/usr/local/lib/manshoorplus-deploy")
RELEASES = Path("/opt/manshoorplus-releases")

def extract_release(source, target):
    with zipfile.ZipFile(source) as archive:
        entries = archive.infolist()
        if len(entries) != len(FILES) or {e.filename for e in entries} != FILES:
            raise ValueError("Unexpected ZIP entries")
        if sum(e.file_size for e in entries) > LIMIT:
            raise ValueError("Expanded release too large")
        for entry in entries:
            kind = stat.S_IFMT(entry.external_attr >> 16)
            if entry.is_dir() or kind not in (0, stat.S_IFREG) or entry.flag_bits & 1:
                raise ValueError("Unsupported ZIP entry")
            if entry.filename != "frontend.tar.gz" and entry.file_size > 65536:
                raise ValueError("Oversized metadata")
            with archive.open(entry) as src, (target / entry.filename).open("xb") as dst:
                shutil.copyfileobj(src, dst, 1024 * 1024)

def receive(source, destination):
    total = 0
    with destination.open("xb") as f:
        while chunk := source.read(1024 * 1024):
            total += len(chunk)
            if total > LIMIT:
                raise ValueError("Upload exceeds limit")
            f.write(chunk)
    if total == 0:
        raise ValueError("Empty upload")

def main():
    if os.geteuid() != 0 or len(sys.argv) != 1:
        raise SystemExit("Invalid invocation")
    os.umask(0o077)
    os.environ["PATH"] = "/usr/sbin:/usr/bin:/sbin:/bin"
    with open("/run/lock/manshoorplus-ci-receive.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        staging = Path(tempfile.mkdtemp(prefix="ci-", dir=RELEASES))
        try:
            signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("Upload timeout")))
            signal.alarm(900)
            receive(sys.stdin.buffer, staging / "incoming.zip")
            signal.alarm(0)
            extract_release(staging / "incoming.zip", staging)
            (staging / "incoming.zip").unlink()
            sha = (staging / "COMMIT.txt").read_text().strip()
            if not re.fullmatch(r"[a-f0-9]{40}", sha):
                raise ValueError("Invalid commit")
            spec = importlib.util.spec_from_file_location("verify_release", TOOLS / "verify-release.py")
            verifier = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(verifier)
            verifier.verify(staging, sha)
        except BaseException:
            shutil.rmtree(staging)
            raise
        # The release is retained on disk after validation. The transient systemd
        # unit owns the deployment process even if the SSH session disconnects.
        unit = "manshoorplus-deploy-" + staging.name
        print("Deployment unit:", unit, flush=True)
        result = subprocess.run([
            "/usr/bin/systemd-run", "--wait", "--collect", "--service-type=exec",
            "--unit=" + unit, str(TOOLS / "deploy-frontend.sh"), str(staging), sha,
        ], check=False)
        subprocess.run(["/usr/bin/journalctl", "--no-pager", "-u", unit, "-n", "100"], check=False)
        raise SystemExit(result.returncode)

if __name__ == "__main__":
    main()
