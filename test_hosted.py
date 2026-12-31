import pytest

import hosted
from hosted import HostedPlanner


def test_hosted_contract_without_network(monkeypatch):
    calls: list[str] = []

    class Mock:
        def raise_for_status(self):
            return self

        def json(self):
            return {
                "status": "completed",
                "usage": {"total_tokens": 42},
                "output": [
                    {
                        "type": "message",
                        "content": [
                            {
                                "type": "output_text",
                                "text": '{"proposal":"cancel_draft"}',
                            }
                        ],
                    }
                ],
            }

    def post(url, **kw):
        assert url == "https://api.openai.com/v1/responses"
        assert "private" not in str(kw["json"])
        assert calls == ["reserve"]
        calls.append("http")
        return Mock()

    monkeypatch.setattr(hosted.httpx, "post", post)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    model = HostedPlanner(None, "demo", "mock", 1)
    with pytest.raises(PermissionError):
        model.propose("plant", True, [])
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic")
    monkeypatch.setattr(hosted, "reserve", lambda *args: calls.append("reserve"))
    for _ in range(2):
        assert model.propose("plant", True, ["private"]).proposal == "cancel_draft"
    assert calls == ["reserve", "http"]
