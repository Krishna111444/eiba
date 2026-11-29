"""Semantic retrieval over the curated evidence library.

Retrieval only ever returns entries already present in the library (see
eiba/evidence/library.py); it narrows down which cited, provenance-tracked
sources are relevant to a query. It never generates new text.
"""

import numpy as np

from cleansight.common.logging_config import get_logger
from cleansight.evidence.library import EvidenceEntry, load_evidence_library

logger = get_logger(__name__)

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"
DEFAULT_SIMILARITY_THRESHOLD = 0.35


class EvidenceRetriever:
    def __init__(self, entries: list[EvidenceEntry] | None = None):
        from sentence_transformers import SentenceTransformer

        self.entries = entries if entries is not None else load_evidence_library()
        self.model = SentenceTransformer(EMBEDDING_MODEL_NAME)

        self._embeddings = self.model.encode(
            [entry.text for entry in self.entries],
            normalize_embeddings=True,
        )
        self._index = self._build_index(self._embeddings)

    @staticmethod
    def _build_index(embeddings: np.ndarray):
        import faiss

        dim = embeddings.shape[1]
        index = faiss.IndexFlatIP(dim)  # inner product on normalized vectors = cosine similarity
        index.add(embeddings.astype("float32"))
        return index

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
        similarity_threshold: float = DEFAULT_SIMILARITY_THRESHOLD,
    ) -> list[tuple[EvidenceEntry, float]]:
        """Returns up to top_k (entry, similarity) pairs above the threshold.
        Returns an empty list if nothing clears the threshold — callers must
        treat that as "no relevant evidence", not retry with a lower bar.
        """
        query_embedding = self.model.encode([query], normalize_embeddings=True).astype("float32")
        scores, indices = self._index.search(query_embedding, min(top_k, len(self.entries)))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            if score >= similarity_threshold:
                results.append((self.entries[idx], float(score)))

        if not results:
            logger.info(f"No evidence cleared similarity threshold {similarity_threshold} for query: {query!r}")

        return results
