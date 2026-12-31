import httpx
from wire import EXT

for name in ("supplier", "plant", "logistics"):
    url = f"http://{name}:8000"
    card = httpx.get(url + "/.well-known/agent-card.json").raise_for_status().json()
    assert card["capabilities"]["extensions"] == [{"uri": EXT, "required": True}]
    assert httpx.post(url + "/message:send", json={}).status_code == 400

result = httpx.post("http://supplier:8000/synthetic/start", timeout=20).raise_for_status().json()
assert result["branches"] == {"plant": "needs_human"}, result
assert result["resolved"] is False
print(result)

def fetch(name):
    return httpx.get(f"http://{name}:8000/synthetic/{result['case']}").raise_for_status().json()

plant = fetch("plant")
assert plant["state"]["draft"] == "cancelled" and plant["state"]["similar"] == "draft"
shipment = fetch("logistics")
assert shipment["state"]["credit"] == "pending"
url = f"http://logistics:8000/synthetic/{result['case']}/review"
data = dict(plan=shipment["plan"], allow=True, role="logistics:reviewer")
assert httpx.post(url, json=data).raise_for_status().json()["outcome"] == "compensated"
assert httpx.post(url, json=data).status_code == 409
response = httpx.post(f"http://supplier:8000/synthetic/{result['case']}/refresh",timeout=15)
assert response.raise_for_status().json()["receipts"][0]["status"] == "recomputed"
assert fetch("plant")["receipts"][0]["status"] == "compensated"
print("Signed closure and approval replay checks passed")
