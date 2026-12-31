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
