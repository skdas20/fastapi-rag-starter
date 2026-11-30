import os
from hmac import compare_digest
from typing import Annotated
from urllib.parse import urlsplit

import httpx
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from .providers import AnswerProvider, ChatProvider, ExtractiveProvider
from .store import Document, VectorStore

DEMO_DOCUMENTS = (
    Document("loan", "Equipment loans", "Equipment loans last seven calendar days. Renewals are available when no one has reserved the item."),
    Document("rooms", "Workshop rooms", "Workshop rooms can be reserved in two-hour blocks. Reserve a room at the front desk."),
    Document("returns", "Return equipment", "Return equipment to the front desk during opening hours. The outdoor return slot accepts books only."),
)


class Query(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    question: str = Field(min_length=1, max_length=1000)
    top_k: int = Field(default=2, ge=1, le=5)


class Source(BaseModel):
    id: str
    title: str


class Answer(BaseModel):
    answer: str
    sources: list[Source]


def configured_provider(access_key: str) -> AnswerProvider:
    name = os.getenv("RAG_PROVIDER", "extractive")
    if name == "extractive":
        return ExtractiveProvider()
    url = os.getenv("RAG_CHAT_URL", "")
    model = os.getenv("RAG_MODEL", "")
    token = os.getenv("RAG_PROVIDER_TOKEN", "")
    parsed = urlsplit(url)
    if (
        name != "chat"
        or parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username or parsed.password
        or not model or not token or not access_key
    ):
        raise RuntimeError("chat mode requires an HTTPS endpoint, model, provider token and access key")
    return ChatProvider(url, model, token)


def create_app(provider: AnswerProvider | None = None, store: VectorStore | None = None) -> FastAPI:
    access_key = os.getenv("RAG_ACCESS_KEY", "")
    provider = provider if provider is not None else configured_provider(access_key)
    store = store if store is not None else VectorStore(DEMO_DOCUMENTS)
    show_credit = os.getenv("RAG_SHOW_CREDIT", "true").lower() not in {"false", "0", "no"}
    app = FastAPI(title="FastAPI RAG Starter", version="1.0.0")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/")
    async def information() -> dict[str, str]:
        info = {"docs": "/docs", "query": "POST /query"}
        if show_credit:
            info["credit"] = "Built with fastapi-rag-starter by skdas20"
            info["source"] = "https://github.com/skdas20/fastapi-rag-starter"
        return info

    @app.post("/query")
    async def query(body: Query, authorization: Annotated[str, Header()] = "") -> Answer:
        if access_key and not compare_digest(authorization.encode(), f"Bearer {access_key}".encode()):
            raise HTTPException(401, "Authentication required", headers={"WWW-Authenticate": "Bearer"})
        documents = store.search(body.question, body.top_k)
        if not documents:
            return Answer(answer="No matching sources found.", sources=[])
        try:
            text = await provider.answer(body.question, documents)
        except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError):
            raise HTTPException(502, "Answer provider unavailable") from None
        return Answer(answer=text, sources=[Source(id=doc.id, title=doc.title) for doc in documents])

    return app


app = create_app()
