import asyncio
import pytest
from app.retrieval.retrieval_engine import retrieval_engine

@pytest.fixture(scope="module", autouse=True)
def load_index():
    retrieval_engine.load_index()

def test_retrieve_returns_results():
    results = retrieval_engine.retrieve("what is covered in health insurance")
    assert len(results) > 0

def test_retrieve_has_score():
    results = retrieval_engine.retrieve("claim process for auto insurance")
    for r in results:
        assert "score" in r
        assert "text" in r
        assert "metadata" in r

def test_policy_type_filter():
    results = retrieval_engine.retrieve("exclusions", policy_type_filter="health")
    for r in results:
        assert r["metadata"]["policy_type"] == "health"