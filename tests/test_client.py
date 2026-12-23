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
    assert profile.network.address == "0.0.0.0:47808"
    assert profile.objects == []
    assert "accept_network_writes" not in profile.device.model_dump()
    assert profile.network.allow_broadcast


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


def test_client_saves_routed_peers_sharing_an_ip_and_mac():
    store = Store(":memory:", default_profile("client"))
    addresses = ["2000:0x000002@127.0.0.1:47809", "2001:0x000002@127.0.0.1:47809"]
    try:
        with TestClient(create_app(Settings(role="client"), store)) as client:
            for instance, address in enumerate(addresses, 1):
                response = client.post("/api/connections", headers={"X-Workbench-Request": "1"},
                    json={"name": f"Device {instance}", "address": address, "instance": instance})
                assert response.status_code == 200, response.text
            assert [item["address"] for item in client.get("/api/connections").json()["items"]] == addresses
    finally:
        store.close()



def test_client_allows_configuration_without_accounts():
    store = Store(":memory:",default_profile("client"))
    try:
        with TestClient(create_app(Settings(role="client",host="0.0.0.0",allowed_hosts=("testserver",)),store)) as client:
            current = client.get("/api/profile").json()
            current["profile"]["device"]["name"] = "Unrestricted client"
            saved = client.put("/api/profile",headers={"X-Workbench-Request":"1"},json={
                "expected_revision":current["revision"],"profile":current["profile"],"confirm":"SAVE"})
            assert saved.status_code == 200
            assert client.get("/api/backup/export").status_code == 200
            assert client.get("/api/certificates").status_code == 200
            assert client.get("/api/audit/verify").json()["valid"]
            assert not client.cookies
            assert "set-cookie" not in saved.headers
    finally:
        store.close()


def test_client_has_no_login_routes_or_overlay():
    import importlib.util
    assert not Path("compose.auth.yaml").exists()
    assert importlib.util.find_spec("workbench.auth") is None
    store = Store(":memory:",default_profile("client"))
    try:
        with TestClient(create_app(Settings(role="client",allowed_hosts=("testserver",)),store)) as client:
            assert client.get("/api/auth/me").status_code == 404
            assert client.post("/api/auth/login",headers={"X-Workbench-Request":"1"},json={}).status_code == 404
            assert "loginScreen" not in client.get("/").text
            assert "data-role" not in client.get("/").text
            assert "state.identity" not in client.get("/static/app.js").text
    finally:
        store.close()

def test_dynamic_connections_available_without_login():
    store=Store(":memory:",default_profile("client"))
    try:
        settings=Settings(role="client",port=8081)
        with TestClient(create_app(settings,store),base_url="http://192.0.2.20:8081") as client:
            network=client.get("/api/network").json()
            assert network["http"]=={"host":"0.0.0.0","port":8081}
            assert network["network"]["allowed_networks"]==[]
            saved=client.post("/api/connections",headers={"X-Workbench-Request":"1"},
                              json={"name":"Remote site","address":"plant.example:47808"})
            assert saved.status_code==200 and not client.cookies
            assert client.get("/api/connections").json()["items"][0]["address"]=="plant.example:47808"
            assert client.get("/static/connections.js").status_code==200
            assert 'data-view="connections"' in client.get("/").text
    finally:store.close()


def test_client_common_target_ui_and_no_confirmation_dialogs():
    import re
    store=Store(":memory:",default_profile("client"))
    try:
        with TestClient(create_app(Settings(role="client"),store)) as client:
            html=client.get("/").text
            assert 'id="activeTarget"' in html
            for identifier in ["discoveryAddress","browseAddress","browseInstance","covAddress","serviceAddress","alarmAddress","plannerAddress","historyAddress","fileAddress"]:
                assert 'id="'+identifier+'"' not in html
            assert 'id="workspaceDialog"' in html
            for asset in ("app","context","connections","operations","hosting","drafts","interactions","client_workflow"):
                source=client.get("/static/"+asset+".js")
                assert source.status_code==200
                for forbidden in ("confirmOperation", "beforeunload", "window.confirm("):
                    assert forbidden not in source.text
            assert client.get("/api/hosting").status_code==404
            assert client.post("/api/hosting",headers={"X-Workbench-Request":"1"},json={"name":"Not client capability","instance":200009}).status_code==404
    finally:store.close()


def test_categorized_workspace_and_unified_connection_editor():
    store=Store(":memory:",default_profile("client"))
    try:
        with TestClient(create_app(Settings(role="client"),store)) as client:
            html=client.get("/").text
            for label in ["接続","データ操作","機器機能","保守","開発"]:
                assert 'aria-label="'+label+'"' in html
            assert 'id="networkApply"' in html and '保存して接続' in html
            assert 'id="view-connection-edit"' in html
            assert 'id="view-object-detail"' in html
            assert 'id="destinationForm"' not in html
            assert 'id="destinationSave"' not in html
            assert 'id="mstpEditor"' not in html
            assert client.get("/static/workspace.js").status_code==200
            assert client.get("/static/mstp.js").status_code==404
    finally:store.close()


def test_reviewed_task_scope_and_explicit_actions_are_shipped():
    store=Store(":memory:",default_profile("client"))
    try:
        with TestClient(create_app(Settings(role="client"),store)) as client:
            html=client.get("/").text
            for identifier in ("clientTaskContext","clientTaskRecover","clientTaskReturn","dialogTarget"):
                assert 'id="'+identifier+'"' in html
            source=client.get("/static/client_workflow.js")
            assert source.status_code==200
            assert 'function openObjectTask(' in source.text
            assert 'function invalidateResult(' in source.text
            assert 'id="pageBack"' not in html
    finally:store.close()
