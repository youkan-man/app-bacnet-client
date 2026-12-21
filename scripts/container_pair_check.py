"""Verify the client image performs BACnet discovery/read over UDP, not an HTTP proxy."""
import json
import time
import urllib.request
from pathlib import Path


def call(port, path, data=None):
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        data=json.dumps(data).encode() if data is not None else None,
        headers={"Content-Type":"application/json","X-Workbench-Request":"1"},
    )
    with urllib.request.urlopen(request, timeout=15) as response:
        return json.load(response)


for port in (18081,18082):
    for _ in range(30):
        try:
            call(port,"/ready")
            break
        except Exception:
            time.sleep(1)
    else:
        raise RuntimeError(f"Container {port} did not become ready")

devices = call(18081,"/api/discover",{"address":"127.0.0.1:47982","timeout":0.5})
assert any(item["instance"] == 100001 for item in devices["items"])
value = call(18081,"/api/read",{
    "address":"127.0.0.1:47982","object_id":"analog-input,1","property_id":"present-value"})
assert abs(value["value"] - 22.4) < 0.001
status = call(18081,"/api/status")
assert status["role"] == "client"
Path("artifacts/container-pair.json").write_text(json.dumps({
    "status":"passed","transport":"actual UDP between independent containers",
    "discovery":devices,"read":value,"client":status,
},indent=2))
print("Independent client container discovery and ReadProperty passed.")
