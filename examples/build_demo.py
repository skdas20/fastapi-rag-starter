"""Publish recorded responses from the actual local API."""

from html import escape
from pathlib import Path
from shutil import copyfile

from fastapi.testclient import TestClient

from rag_starter.main import app

root = Path(__file__).resolve().parents[1]
out = root / "out"
out.mkdir(exist_ok=True)
copyfile(root / "llms.txt", out / "llms.txt")
with TestClient(app) as client:
    cards = []
    for question in ("How long are equipment loans?", "How do I reserve workshop rooms?", "Where do I return equipment?"):
        response = client.post("/query", json={"question": question, "top_k": 1})
        response.raise_for_status()
        result = response.json()
        cited = ", ".join(source["title"] for source in result["sources"])
        cards.append(f"""<details><summary>{escape(question)}</summary>
        <p>{escape(result["answer"])}</p><p class="source">Source: {escape(cited)}</p></details>""")
    info = client.get("/").json()
    credit = ""
    if "credit" in info:
        credit = f'<a href="https://github.com/skdas20/fastapi-rag-starter">{escape(info["credit"])}</a>'
(out / "index.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Inspect retrieval and citation examples from a local FastAPI RAG starter.">
<title>FastAPI RAG Starter | Demo</title>
<style>
body {{ margin:0; background:#161e30; color:#eef1fc; font:1rem/1.6 system-ui,sans-serif }}
main {{ max-width:52rem; margin:auto; padding:clamp(2rem,8vw,6rem) 1.25rem }}
h1 {{ font:normal clamp(2.7rem,7vw,5rem)/1 Georgia,serif; margin:.5rem 0 1.2rem }}
h2 {{ font-size:1.45rem }} p {{ max-width:42rem }} a {{ color:#becdff }}
small {{ color:#becdff; letter-spacing:.13em; font-size:.82rem; text-transform:uppercase }}
details {{ background:#242f49; border:1px solid #556388; padding:.85rem 1rem; border-radius:.45rem; margin:.7rem 0 }}
summary {{ cursor:pointer; font-weight:600 }} .source {{ color:#becdff }} footer {{ margin-top:2rem }}
</style></head><body><main><small>FastAPI RAG Starter</small>
<h1>Ask the library handbook</h1>
<p>Explore how a query retrieves a passage from a small fictional handbook and returns the source.
These examples are captured from the local API during the demo build.</p>
<p><a href="https://github.com/skdas20/fastapi-rag-starter">Run the API locally</a></p>
<section><h2>Example queries</h2>{''.join(cards)}</section>
<footer>{credit}</footer></main></body></html>""", encoding="utf-8")
