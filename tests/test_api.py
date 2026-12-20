import pytest
from fastapi.testclient import TestClient

from rag_starter.main import create_app
from rag_starter.providers import ExtractiveProvider
from rag_starter.store import Document, VectorStore


def test_retrieval_and_citations():
    client = TestClient(create_app())
    response = client.post("/query", json={"question": "equipment loans", "top_k": 1})
    assert response.status_code == 200
    assert response.json()["sources"] == [{"id": "loan", "title": "Equipment loans"}]
    assert "seven calendar days" in response.json()["answer"]
    assert client.post("/query", json={"question": "zzzzzz"}).json()["sources"] == []


@pytest.mark.parametrize(
    ("payload", "field"),
    [
        ({"question": ""}, "question"),
        ({"question": " \t\n "}, "question"),
        ({"question": "x" * 1001}, "question"),
        ({"question": "equipment loans", "top_k": 0}, "top_k"),
        ({"question": "equipment loans", "top_k": 6}, "top_k"),
        ({"question": "equipment loans", "limit": 1}, "limit"),
    ],
)
def test_query_rejects_invalid_input(payload, field):
    client = TestClient(create_app(provider=ExtractiveProvider()))
    response = client.post("/query", json=payload)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


@pytest.mark.parametrize(("length", "top_k"), [(1, 1), (1000, 5)])
def test_query_accepts_inclusive_limits(length, top_k, monkeypatch):
    monkeypatch.delenv("RAG_ACCESS_KEY", raising=False)
    question = "x" * length
    # More matches than the maximum top_k make both limits observable in the citations.
    documents = [Document(f"item-{i}", "Library catalog", question) for i in range(6)]
    app = create_app(provider=ExtractiveProvider(), store=VectorStore(documents))
    response = TestClient(app).post("/query", json={"question": question, "top_k": top_k})
    assert response.status_code == 200
    ids = [source["id"] for source in response.json()["sources"]]
    assert len(ids) == len(set(ids)) == top_k
    assert set(ids) <= {doc.id for doc in documents}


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
