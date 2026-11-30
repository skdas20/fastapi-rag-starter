import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from math import sqrt


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    text: str


def vector(text: str) -> dict[str, float]:
    counts = Counter(re.findall(r"\w+", text.casefold()))
    norm = sqrt(sum(value * value for value in counts.values()))
    return {term: count / norm for term, count in counts.items()}


class VectorStore:
    """An immutable in-memory store with sparse lexical vectors."""

    def __init__(self, documents: Sequence[Document]) -> None:
        self.entries = tuple((doc, vector(f"{doc.title} {doc.text}")) for doc in documents)

    def search(self, question: str, limit: int) -> list[Document]:
        query = vector(question)
        scores = [
            (sum(weight * embedding.get(term, 0.0) for term, weight in query.items()), doc)
            for doc, embedding in self.entries
        ]
        scores.sort(key=lambda entry: (-entry[0], entry[1].id))
        return [doc for score, doc in scores if score > 0][:limit]
