import pytest

from rag_starter.store import Document, VectorStore


@pytest.fixture
def tied_store():
    return VectorStore([
        Document("z", "Loans", "Cameras"),
        Document("b", "Loans", "Tripods"),
        Document("a", "Hours", "Weekdays"),
        Document("y", "Loans", "Loans"),
    ])


def test_score_then_source_id(tied_store):
    # The strongest match comes first. The two weaker matches tie, even
    # though the store received z before b. The unrelated source is omitted.
    hits = tied_store.search("loans", limit=4)
    assert [doc.id for doc in hits] == ["y", "b", "z"]


def test_tie_at_limit(tied_store):
    hits = tied_store.search("loans", limit=2)
    assert [doc.id for doc in hits] == ["y", "b"]
