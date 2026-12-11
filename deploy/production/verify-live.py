#!/usr/bin/env python3
"""Read-only acceptance checks through the local production TLS gateway."""
import json
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

BASE = "https://manshoorplus.com"
EXCLUDED = {
    "/courses/staging-api-test-only",
    "/courses/scratch-creative-programming-demo",
    "/courses/python-foundations-demo",
    "/courses/ai-prompt-engineering-demo",
    "/blog/ai-beginners-guide-demo",
    "/blog/python-for-beginners-demo",
}
STATIC = {"/", "/about", "/contactUs", "/courses", "/blog"}

class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.meta = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and a.get("rel") == "canonical":
            self.canonicals.append(a.get("href"))
        if tag == "meta":
            key = a.get("name") or a.get("property")
            if key:
                self.meta.setdefault(key.lower(), []).append(a.get("content") or "")

def fetch(path):
    with tempfile.TemporaryDirectory() as tmp:
        headers, body = Path(tmp) / "headers", Path(tmp) / "body"
        code = subprocess.check_output([
            "curl", "-sS", "--max-time", "25", "--noproxy", "*",
            "--resolve", "manshoorplus.com:443:127.0.0.1",
            "-D", str(headers), "-o", str(body), "-w", "%{http_code}", BASE + path
        ], text=True)
        return int(code), headers.read_text(), body.read_text(errors="replace")

def noindex(headers, head):
    values = [x for x in headers.splitlines() if x.lower().startswith("x-robots-tag:")]
    values += head.meta.get("robots", []) + head.meta.get("googlebot", [])
    return any("noindex" in x.lower() for x in values)

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def audit():
    code, _, xml = fetch("/sitemap.xml")
    require(code == 200, "Sitemap unavailable")
    urls = [e.text for e in ET.fromstring(xml).findall("{*}url/{*}loc")]
    require(len(urls) == len(set(urls)) and 5 <= len(urls) <= 500, "Unexpected sitemap count")
    paths = set()
    for url in urls:
        u = urlsplit(url)
        require(u.scheme == "https" and u.netloc == "manshoorplus.com" and not u.query and not u.fragment, "Invalid sitemap URL")
        paths.add(u.path)
    require(STATIC <= paths and not EXCLUDED & paths, "Sitemap allowlist mismatch")
    for path in sorted(paths):
        code, headers, body = fetch(path)
        h = Head()
        h.feed(body)
        require(code == 200 and h.canonicals == [BASE + path] and not noindex(headers, h), "Indexability: " + path)
        require(all(any(h.meta.get(k, [])) for k in ("description", "og:title", "og:description")), "Metadata: " + path)
        print("SEO PASS:", path, flush=True)
    for path in sorted(EXCLUDED):
        code, headers, body = fetch(path)
        h = Head()
        h.feed(body)
        require(code in (404, 410) or (code == 200 and noindex(headers, h)), "Demo exclusion: " + path)
    for path in ("/auth/login", "/auth/register"):
        code, headers, body = fetch(path)
        h = Head()
        h.feed(body)
        require(code == 200 and noindex(headers, h), "Private page: " + path)
    for path in ("/courses/mp-release-nonexistent-404-check", "/blog/mp-release-nonexistent-404-check"):
        code, _, _ = fetch(path)
        require(code == 404, "Missing detail: " + path)
    for path in ("/api/catalog/courses", "/api/catalog/articles"):
        code, _, body = fetch(path)
        require(code == 200 and json.loads(body).get("success") is True, "Catalog API: " + path)
    print("PRODUCTION ACCEPTANCE PASSED:", len(paths), "public URLs", flush=True)

if __name__ == "__main__":
    audit()
