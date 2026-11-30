"""Prevent malformed or unsafe CMS Postman request templates."""
import json
import re
from pathlib import Path


def test_cms_postman_urls_use_valid_environment_variables_and_admin_auth():
    path = Path(__file__).resolve().parents[1] / "postman" / "ManshoorPlus-CMS.postman_collection.json"
    collection = json.loads(path.read_text(encoding="utf-8"))
    requests = [request for folder in collection["item"] for request in folder["item"]]
    assert len(requests) >= 10
    valid_variable = re.compile(r"\{\{(?:base_url|access_token|cms_content_id)\}\}")

    for item in requests:
        req = item["request"]
        url = req["url"]["raw"]
        assert url.startswith("{{base_url}}/api/v1/")
        remainder = valid_variable.sub("", url)
        assert "{" not in remainder and "}" not in remainder, item["name"]
        assert req["method"] in {"GET", "POST", "PATCH", "DELETE"}
        if "/api/v1/admin/" in url:
            auth_headers = [h for h in req.get("header", []) if h["key"].lower() == "authorization"]
            assert len(auth_headers) == 1
            assert "{{access_token}}" in auth_headers[0]["value"]
        else:
            assert not any(h["key"].lower() == "authorization" for h in req.get("header", []))
