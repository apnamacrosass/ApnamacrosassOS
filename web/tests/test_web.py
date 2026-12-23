import http.server
import threading
import time
from pathlib import Path

import pytest
from apna_ai.backends import Demo
from apna_ai.documents import Documents
from apna_ai.service import State
from apna_link.inspector import Inspector
from apna_web.app import backends_from_env, create_app, open_browser
from fastapi.testclient import TestClient

APP = {"X-Apna-Token": "app"}


@pytest.fixture
def client():
    state = State([Demo()], Documents(), "app", "ui")
    return TestClient(create_app(state, Inspector()), base_url="http://127.0.0.1:8800")


def test_page_has_strict_headers(client):
    r = client.get("/")
    assert r.status_code == 200 and "script-src 'self'" in r.headers["content-security-policy"]


def test_other_hosts_are_refused(client):
    assert client.get("/", headers={"Host": "evil.example"}).status_code == 421


def test_link_routes_need_token(client):
    body = {"url": "https://g00gle.com"}
    assert client.post("/v1/links/inspect", json=body).status_code == 401
    r = client.post("/v1/links/inspect", json=body, headers=APP)
    assert r.json()["verdict"] == "suspicious"
    assert client.post("/v1/links/qr", json=body, headers=APP).json()["svg"] is None


def test_demo_is_labelled_as_not_ai(client):
    r = client.post("/v1/chat", json={"messages": [{"role": "user", "content": "hi"}]}, headers=APP)
    assert "demo-no-ai" in r.text and "[DEMO:" in r.text


def test_cloud_needs_full_configuration(monkeypatch):
    monkeypatch.setenv("APNA_CLOUD_URL", "https://p.example/v1")
    with pytest.raises(SystemExit):
        backends_from_env(False)


def test_only_a_correct_token_counts_as_opened():
    state = State([Demo()], Documents(), "app", "ui")
    client = TestClient(create_app(state, Inspector()), base_url="http://127.0.0.1:8800")
    client.post("/v1/links/inspect", json={"url": "https://a.example"}, headers={"X-Apna-Token": "wrong"})
    assert not state.opened.is_set()
    client.post("/v1/links/inspect", json={"url": "https://a.example"}, headers=APP)
    assert state.opened.is_set()


def test_private_link_file_stays_until_the_dashboard_has_loaded(monkeypatch, tmp_path):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), http.server.SimpleHTTPRequestHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    started, opened = threading.Event(), threading.Event()
    calls = []
    monkeypatch.setattr("apna_web.app.subprocess.run", lambda args, **_: (calls.append(args), started.set()))
    folder = open_browser("http://127.0.0.1:1/#secret", server.server_port, opened)
    assert started.wait(10)
    page = Path(calls[0][1])
    assert "secret" in page.read_text() and "secret" not in " ".join(calls[0])
    assert page.parent.stat().st_mode & 0o077 == 0
    opened.set()
    for _ in range(100):
        if not Path(folder.name).exists():
            break
        time.sleep(0.05)
    assert not Path(folder.name).exists()
    server.shutdown()
