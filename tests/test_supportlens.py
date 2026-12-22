import math
import pytest

from supportlens.index import KB, Index, load, split
from supportlens.rag import answer, rank, retrieve, words


class Fake:
    def encode(self, texts):
        vectors = []
        for text in texts:
            tokens = words(text)
            vector = [float(term in tokens) for term in
                      ("firewall", "ports", "outbound", "wifi", "billing", "retention", "banana")]
            norm = math.hypot(*vector) or 1
            vectors.append([n/norm for n in vector])
        return vectors


@pytest.fixture
def index(tmp_path):
    db = Index(tmp_path, Fake())
    db.ingest([KB/"ports.md", KB/"retention.md"])
    return db


def test_headings_overlap():
    assert list(split("## A\nabcdefghij\n## B\nk", 6, 2)) == [
        ("A", "abcdef"), ("A", "efghij"), ("B", "k")]


def test_empty():
    assert list(split("  \n## Nothing\n ")) == []
    with pytest.raises(ValueError):
        list(split("hi", 5, 5))


def test_long():
    text = "abcde" * 20000
    chunks = [s for _, s in split(text, 300, 40)]
    assert max(map(len, chunks)) == 300
    assert chunks[0] + "".join(s[40:] for s in chunks[1:]) == text


def test_reingest_and_metadata(index):
    assert index.collection.count() == 6
    assert index.ingest([KB/"ports.md"])[0:2] == (1, 3)
    assert index.collection.count() == 6
    value = index.collection.get(ids=["ports:0"])
    chunk = load(KB/"ports.md")[0]
    assert value["metadatas"] == [chunk.model_dump(exclude={"text"})]
    assert value["documents"] == [chunk.text]
    assert len(index.articles()) == 2


def test_replace_and_delete(index, tmp_path):
    path = tmp_path/"new.txt"
    path.write_text("firewall " * 300)
    index.ingest([path])
    path.write_text("firewall")
    index.ingest([path])
    assert index.collection.count() == 7
    index.delete("new")
    assert index.collection.count() == 6
    assert all(d["id"] != "new" for d in index.articles())


def test_filter(index):
    assert "ports" in {h.doc_id for h in retrieve(index, "outbound firewall ports")}
    assert {h.category for h in retrieve(index, "firewall", category="Storage")} == {"Storage"}
    assert answer(index, "firewall", category="Missing").refused


def test_refusal(index):
    result = answer(index, "banana bread")
    assert result.refused and result.confidence < .35 and result.hits


def test_citation(index):
    result = answer(index, "outbound firewall ports", k=1)
    assert "[Outbound firewall ports for cloud access §Resolution]" in result.text
    assert "TCP 443" in result.text
    assert result.latency_ms > 0


def test_rerank():
    a, b = load(KB/"ports.md")[0], load(KB/"retention.md")[0]
    assert rank("firewall", a, .7).score > rank("firewall", b, .8).score


@pytest.mark.parametrize("provider", ["OpenAI", "Gemini"])
def test_history_and_llm(index, monkeypatch, provider):
    def generate(name, prompt):
        assert "outbound firewall ports" in prompt and name == provider
        return "test-model", "TCP 443 [Outbound firewall ports for cloud access §Resolution]"
    monkeypatch.setattr("supportlens.rag.generate", generate)
    result = answer(index, "What about that?", [("outbound firewall ports", "TCP")], provider)
    assert result.model == "test-model"


def test_unsupported_citation(index, monkeypatch):
    monkeypatch.setattr("supportlens.rag.generate", lambda *_: ("mock", "[Fake §Invented]"))
    result = answer(index, "outbound firewall ports", provider="Gemini")
    assert "fallback" in result.model and "Fake" not in result.text
