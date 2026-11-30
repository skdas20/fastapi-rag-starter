from fastapi.testclient import TestClient

from rag_starter.main import create_app


def test_retrieval_and_citations():
    client = TestClient(create_app())
    response = client.post("/query", json={"question": "equipment loans", "top_k": 1})
    assert response.status_code == 200
    assert response.json()["sources"] == [{"id": "loan", "title": "Equipment loans"}]
    assert "seven calendar days" in response.json()["answer"]
    assert client.post("/query", json={"question": "zzzzzz"}).json()["sources"] == []


def test_sensitive_paths_are_not_served():
    client = TestClient(create_app())
    for path in ("/.env", "/.env.example", "/.git/config", "/rag_starter/main.py"):
        assert client.get(path).status_code == 404


def test_access_key_and_credit_flag(monkeypatch):
    monkeypatch.setenv("RAG_ACCESS_KEY", "test-only")
    monkeypatch.setenv("RAG_SHOW_CREDIT", "false")
    client = TestClient(create_app())
    request = {"question": "workshop rooms"}
    assert client.post("/query", json=request).status_code == 401
    assert client.post("/query", json=request, headers={"Authorization": "Bearer test-only"}).status_code == 200
    assert "credit" not in client.get("/").json()


def test_provider_errors_are_sanitized():
    class BrokenProvider:
        async def answer(self, question, context):
            raise ValueError("private provider response")

    response = TestClient(create_app(provider=BrokenProvider())).post("/query", json={"question": "equipment loans"})
    assert response.status_code == 502
    assert response.json() == {"detail": "Answer provider unavailable"}
