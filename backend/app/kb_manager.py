"""Semantic search over SupportFlow articles and example questions."""

from pathlib import Path
from threading import Lock

import faiss
import numpy as np
from pydantic import TypeAdapter

from .models import KBArticle

KB_PATH = Path(__file__).resolve().parents[1] / "data" / "knowledge_base.json"


class Entry(KBArticle):
    question_variants: list[str] = []


class KBManager:
    def __init__(self, path=KB_PATH, model=None):
        self.path = Path(path)
        self.model = model
        self.index = None
        self._lock = Lock()

    def _load_kb(self):
        entries = TypeAdapter(list[Entry]).validate_json(self.path.read_bytes())
        if not entries or len({e.id for e in entries}) != len(entries):
            raise ValueError("Provide at least one article and unique article IDs.")
        self.entries = entries

    def _vectors(self, texts):
        vectors = self.model.encode(texts, convert_to_numpy=True)
        vectors = np.ascontiguousarray(vectors, dtype=np.float32)
        if not np.isfinite(vectors).all() or (np.linalg.norm(vectors, axis=1) == 0).any():
            raise ValueError("Invalid embedding returned by the model.")
        faiss.normalize_L2(vectors)
        return vectors

    def _build_index(self):
        if self.model is None:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

        texts, articles = [], []
        for entry in self.entries:
            article = KBArticle(id=entry.id, topic=entry.topic, answer=entry.answer)
            for text in dict.fromkeys([entry.topic, *entry.question_variants]):
                if text:
                    texts.append(text)
                    articles.append(article)

        vectors = self._vectors(texts)
        index = faiss.IndexFlatIP(vectors.shape[1])
        index.add(vectors)
        self.articles = articles
        self.index = index

    def initialize(self):
        with self._lock:
            if self.index is None:
                self._load_kb()
                self._build_index()

    def search_kb(self, query: str, top_k: int = 1,
                  threshold: float = 0.75) -> KBArticle | None:
        """Return the best matching article or None below the cosine threshold."""
        if not query.strip():
            return None
        if top_k < 1 or not -1 <= threshold <= 1:
            raise ValueError("Use positive top_k and a threshold between -1 and 1.")

        self.initialize()
        scores, rows = self.index.search(
            self._vectors([query.strip()]), min(top_k, self.index.ntotal)
        )
        score = float(np.clip(scores[0, 0], -1, 1))
        if score < threshold:
            return None
        return self.articles[rows[0, 0]].model_copy(update={"score": score})


kb_manager = KBManager()
