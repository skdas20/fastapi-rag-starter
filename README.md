# FastAPI RAG Starter

![Demo of retrieval questions for a fictional library handbook](docs/preview.png)

A local-first FastAPI template for retrieving passages and answering questions with citations.

[Live demo of recorded API responses](https://skdas20.github.io/fastapi-rag-starter/) · [Provider guide](docs/providers.md)

## How do I run it?

With Python 3.11+ in a virtual environment, clone this repository and run:

```sh
pip install .
python -m uvicorn rag_starter.main:app
```

Open http://127.0.0.1:8000/docs and try `POST /query` with `{"question":"equipment loans","top_k":1}`. The default provider returns a passage from the included sample corpus and needs no credentials.

## Features

- FastAPI query and health endpoints with source citations.
- In-memory sparse cosine vector store for small corpora.
- Pluggable answer provider with offline extractive mode and an optional HTTPS chat backend.
- Non-root Docker image, request validation, and regression tests for private paths.

## How do I run it with Docker?

```sh
docker build -t rag-starter .
docker run --rm -p 127.0.0.1:8000:8000 rag-starter
```

## How do I use my own provider or content?

Implement `AnswerProvider` or configure the included chat adapter through environment variables. See the [provider guide](docs/providers.md). Replace the sample documents with curated, non-sensitive passages and construct a `VectorStore` for your app.

## FAQ

**Is the demo a public API?** The hosted demo displays responses recorded from the local API during the build. Run the app locally to ask new questions.

**How do I set credentials?** Use the platform's secret settings or set variables in the process environment. The included `.env.example` documents names with empty values. The application does not load local files automatically.

**How do I turn off the credit?** Set `RAG_SHOW_CREDIT=false`. If you can, please keep the credit so others can find the template.

## Built with this template

- [Library handbook demo](https://skdas20.github.io/fastapi-rag-starter/) shows what retrieval and citations look like on a small fictional corpus.

Built something public with this starter? A PR adding a link and short description is welcome.

[MIT](LICENSE)
