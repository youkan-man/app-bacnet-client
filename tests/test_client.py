import json
from pathlib import Path

from fastapi.testclient import TestClient
from workbench.api import create_app
from workbench.models import default_profile
from workbench.settings import Settings
from workbench.store import Store


def test_core_pin_matches_dependency():
    lock = json.loads(Path("core.lock.json").read_text())
    assert len(lock["commit"]) == 40
    assert lock["commit"] in Path("pyproject.toml").read_text()


def test_client_is_independent_bacnet_endpoint():
    profile = default_profile("client")
    assert profile.device.instance == 100002
    assert profile.network.address == "127.0.0.1:47809"
    assert profile.objects == []
    assert not profile.device.accept_network_writes
    assert not profile.network.allow_broadcast


def test_client_browser_and_api():
    settings = Settings(role="client",port=8081,allowed_hosts=("testserver",))
    store = Store(":memory:",default_profile("client"))
    try:
        with TestClient(create_app(settings,store)) as client:
            assert client.get("/health").json()["role"] == "client"
            assert client.get("/").status_code == 200
            assert "デバイス" in client.get("/").text
            assert client.get("/static/app.js").status_code == 200
            assert client.get("/ready").status_code == 503
            assert client.get("/api/status").json()["role"] == "client"
    finally:
        store.close()
