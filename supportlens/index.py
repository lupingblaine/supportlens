import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from threading import RLock
from typing import Protocol

import chromadb
from chromadb.config import Settings
from pydantic import BaseModel
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / ".supportlens"
KB = ROOT / "data/kb"
FORMATS = {".md", ".pdf", ".txt"}
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")


class Embedder(Protocol):
    def encode(self, texts: list[str]) -> list[list[float]]: ...


class MiniLM:
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        local = HOME / "model"
        self.model = SentenceTransformer(
            str(local) if local.exists() else "sentence-transformers/all-MiniLM-L6-v2",
            device="cpu",
        )

    def encode(self, texts):
        return self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False).tolist()


class Chunk(BaseModel):
    doc_id: str
    title: str
    section: str
    source: str
    chunk_index: int
    category: str
    tags: str
    text: str

    @property
    def citation(self):
        return f"[{self.title} §{self.section}]"


def split(text, size=600, overlap=80):
    if not 0 <= overlap < size:
        raise ValueError("Overlap must be nonnegative and smaller than chunk size")
    section = "Overview"
    start = 0
    for heading in [*re.finditer(r"^#{1,6}[ \t]+(.+)$", text, re.M), None]:
        body = text[start:heading.start() if heading else None].strip()
        for offset in range(0, len(body), size - overlap):
            piece = body[offset:offset+size]
            if piece.strip():
                yield section, piece
            if offset + size >= len(body):
                break
        if heading:
            section = heading[1].strip()
            start = heading.end()


def load(path, size=600, overlap=80):
    if path.suffix.lower() not in FORMATS:
        raise ValueError("Unsupported file format")
    if path.suffix.lower() == ".pdf":
        text = "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    else:
        text = path.read_text(encoding="utf-8-sig")
    title = path.stem
    category, tags = "General", ""
    if path.suffix.lower() == ".md":
        match = re.match(r"^# [ \t]*(.+)", text)
        if match:
            title, text = match[1].strip(), text[match.end():]
        for key in ("Category", "Tags"):
            match = re.match(rf"\s*{key}:[ \t]*(.+)", text)
            if match:
                if key == "Category":
                    category = match[1].strip()
                else:
                    tags = match[1].strip()
                text = text[match.end():]
    return [Chunk(doc_id=path.stem, title=title, category=category, tags=tags,
                  section=section, source=str(path.resolve()), chunk_index=i, text=piece)
            for i, (section, piece) in enumerate(split(text, size, overlap))]


class Index:
    def __init__(self, home=HOME, embedder=None):
        home.mkdir(parents=True, exist_ok=True)
        self.embedder = embedder or MiniLM()
        self.lock = RLock()
        self.db = home / "catalog.sqlite"
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS docs (
                id TEXT PRIMARY KEY, title TEXT, category TEXT, tags TEXT,
                source TEXT, chunks INTEGER)""")
        client = chromadb.PersistentClient(path=str(home / "vectors"),
            settings=Settings(anonymized_telemetry=False))
        self.collection = client.get_or_create_collection("supportlens",
            embedding_function=None, metadata={"hnsw:space": "cosine"})

    def articles(self):
        with self.lock, closing(sqlite3.connect(self.db)) as db:
            db.row_factory = sqlite3.Row
            return [dict(row) for row in db.execute("SELECT * FROM docs ORDER BY title")]

    def delete(self, doc_id):
        with self.lock, closing(sqlite3.connect(self.db)) as db, db:
            self.collection.delete(where={"doc_id": doc_id})
            db.execute("DELETE FROM docs WHERE id=?", (doc_id,))

    def ingest(self, paths, size=600, overlap=80):
        docs = [load(p, size, overlap) for p in paths]
        if not docs or not all(docs):
            raise ValueError("No readable content in one or more documents")
        chunks = [c for doc in docs for c in doc]
        with self.lock, closing(sqlite3.connect(self.db)) as db, db:
            sources = {d["id"]: d["source"] for d in self.articles()}
            for doc in docs:
                c = doc[0]
                if sources.setdefault(c.doc_id, c.source) != c.source:
                    raise ValueError(f"Duplicate document stem: {c.doc_id}")
            for start in range(0, len(chunks), 256):
                batch = chunks[start:start+256]
                vectors = self.embedder.encode([f"{c.title}. {c.tags}. {c.section}. {c.text}" for c in batch])
                self.collection.upsert(ids=[f"{c.doc_id}:{c.chunk_index}" for c in batch],
                    documents=[c.text for c in batch], embeddings=vectors,
                    metadatas=[c.model_dump(exclude={"text"}) for c in batch])
            for doc in docs:
                c = doc[0]
                self.collection.delete(where={"$and": [{"doc_id": c.doc_id},
                    {"chunk_index": {"$gte": len(doc)}}]})
                db.execute("INSERT OR REPLACE INTO docs VALUES (?,?,?,?,?,?)",
                           (c.doc_id, c.title, c.category, c.tags, c.source, len(doc)))
        return len(docs), len(chunks), sum(len(c.text) for c in chunks)/len(chunks)
