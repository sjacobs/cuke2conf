import os
from pathlib import Path
import json
import builtins
import types
import io
import pytest

from cuke2confluence.cli import main as cli_main

class DummyResponse:
    def __init__(self, status=200, payload=None):
        self.status_code = status
        self._payload = payload or {}
        self._ok = status >= 200 and status < 300
    def json(self): return self._payload
    @property
    def ok(self): return self._ok
    def raise_for_status(self):
        if not self.ok:
            raise RuntimeError(f"HTTP {self.status_code}")

def test_cli_render_only(monkeypatch, sample_json_path, templates_dir, tmp_path, capsys):
    # kein Publish, nur Datei schreiben
    out = tmp_path / "page.xml"
    argv = [
        "prog",
        "--json", str(sample_json_path),
        "--title", "CLI Report",
        "--templates", str(templates_dir),
        "--out", str(out)
    ]
    monkeypatch.setattr("sys.argv", argv)
    cli_main()
    assert out.exists()
    content = out.read_text(encoding="utf-8")
    assert "<h1>CLI Report</h1>" in content

def test_cli_publish(monkeypatch, sample_json_path, templates_dir, tmp_path, capsys):
    # requests mocken
    calls = {"GET": [], "POST": [], "PUT": []}

    def fake_get(url, params=None, auth=None):
        calls["GET"].append((url, params))
        # Suche: keine Seite vorhanden
        if url.endswith("/rest/api/content"):
            return DummyResponse(200, {"results": []})
        # Attachments query
        if "/child/attachment" in url:
            return DummyResponse(200, {"results": []})
        return DummyResponse(200, {})
    def fake_post(url, json=None, files=None, headers=None, auth=None):
        calls["POST"].append((url, json, files))
        # Seite erstellen
        if url.endswith("/rest/api/content"):
            return DummyResponse(200, {"id": "1234"})
        # Attachment upload
        if "/child/attachment" in url:
            return DummyResponse(200, {"id": "att-1"})
        return DummyResponse(200, {})
    def fake_put(url, json=None, auth=None):
        calls["PUT"].append((url, json))
        return DummyResponse(200, {})

    import requests
    monkeypatch.setattr(requests, "get", fake_get)
    monkeypatch.setattr(requests, "post", fake_post)
    monkeypatch.setattr(requests, "put", fake_put)

    out = tmp_path / "page.xml"
    argv = [
        "prog",
        "--json", str(sample_json_path),
        "--title", "Publish Report",
        "--templates", str(templates_dir),
        "--out", str(out),
        "--publish",
        "--space", "LOG",
        "--parent", "111"
    ]
    monkeypatch.setenv("CONFLUENCE_BASE_URL", "https://example.atlassian.net/wiki")
    monkeypatch.setenv("CONFLUENCE_USER", "u@example.com")
    monkeypatch.setenv("CONFLUENCE_TOKEN", "tok")
    monkeypatch.setattr("sys.argv", argv)

    cli_main()

    # Seite erstellt und Attachments hochgeladen
    assert any(u.endswith("/rest/api/content") for (u, _) in calls["GET"])
    assert any(u.endswith("/rest/api/content") for (u, j, f) in calls["POST"])  # create page
    assert any("/child/attachment" in u for (u, j, f) in calls["POST"])  # upload attachment
    assert out.exists()
