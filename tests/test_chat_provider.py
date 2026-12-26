import json

import httpx
import pytest
from fastapi.testclient import TestClient

from rag_starter.main import create_app
from rag_starter.providers import ChatProvider
from rag_starter.store import Document, VectorStore


def chat_client(monkeypatch, handler):
    async_client = httpx.AsyncClient
    transport = httpx.MockTransport(handler)
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: async_client(transport=transport, **kw))
    monkeypatch.delenv("RAG_ACCESS_KEY", raising=False)
    provider = ChatProvider("https://chat.example/v1/completions", "demo-model", "test-only")
    store = VectorStore([
        Document("hours", "Library hours", "Open until five."),
        Document("loan", "Loans", "Books are due on Friday."),
    ])
    return TestClient(create_app(provider=provider, store=store))


def test_chat_request_and_answer(monkeypatch):
    def respond(request):
        assert request.method == "POST"
        assert str(request.url) == "https://chat.example/v1/completions"
        assert request.headers["authorization"] == "Bearer test-only"
        payload = json.loads(request.content)
        assert payload["model"] == "demo-model"
        system, user = payload["messages"]
        assert system["role"] == "system"
        assert user == {
            "role": "user",
            "content": "Question: Library hours?\n\nPassages:\nLibrary hours: Open until five.",
        }
        return httpx.Response(200, json={"choices": [{"message": {"content": "  Five.\n"}}]})

    with chat_client(monkeypatch, respond) as client:
        response = client.post("/query", json={"question": "Library hours?", "top_k": 1})
    assert response.status_code == 200
    assert response.json() == {
        "answer": "Five.",
        "sources": [{"id": "hours", "title": "Library hours"}],
    }


@pytest.mark.parametrize("payload", [
    {"error": "private provider message"},
    {"choices": []},
    {"choices": [{"message": {"content": None}}]},
    {"choices": [{"message": {"content": "   "}}]},
])
def test_malformed_chat_response(monkeypatch, payload):
    with chat_client(monkeypatch, lambda request: httpx.Response(200, json=payload)) as client:
        response = client.post("/query", json={"question": "Library hours?"})
    assert response.status_code == 502
    assert response.json() == {"detail": "Answer provider unavailable"}
