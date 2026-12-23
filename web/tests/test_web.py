import pytest
from apna_ai.backends import Demo
from apna_ai.documents import Documents
from apna_ai.service import State
from apna_link.inspector import Inspector
from apna_web.app import backends_from_env, create_app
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
