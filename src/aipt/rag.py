"""Model 3 — VulnReason FAISS retrieval index over versioned defensive CWE/CVE references.

Strictly excludes held-out ground truth, answer keys, and manual reports.
Uses local embeddings (Ollama local embeddings or deterministic offline HashingVectorizer) and FAISS
(with an exact NumPy L2-inner-product fallback if the native faiss DLL is unavailable on the host).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import httpx
import numpy as np
from sklearn.feature_extraction.text import HashingVectorizer

from aipt.safety import validate_loopback_url
from aipt.schemas import canonical_json_bytes, sha256_hex, utc_now

try:
    import faiss  # type: ignore[import-untyped]

    _FAISS_AVAILABLE = True
except Exception:  # pragma: no cover - host DLL compatibility
    faiss = None
    _FAISS_AVAILABLE = False

FORBIDDEN_CORPUS_PATTERNS = (
    "ground_truth",
    "answer_key",
    "manual_report",
    "labels",
    "bloghub-lab-master",
    "evaluator_private",
    "verifier",
    "sql_script",
    "evidence_logs",
    "reports",
)


class CorpusIsolationError(ValueError):
    """Raised when forbidden held-out or answer-key files are passed to the RAG indexer."""


class LocalEmbedder(Protocol):
    """Protocol for local-only text embedders."""

    embed_model_name: str

    def embed(self, texts: list[str]) -> np.ndarray: ...


class DeterministicHashingEmbedder:
    """Offline deterministic local embedder (L2-normalized) for reproducible CPU indexing."""

    def __init__(self, n_features: int = 384) -> None:
        self.embed_model_name = f"local-hashing-v1-{n_features}"
        self._vec = HashingVectorizer(
            n_features=n_features,
            alternate_sign=False,
            norm="l2",
            ngram_range=(1, 2),
        )

    def embed(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, self._vec.n_features), dtype=np.float32)
        mat = self._vec.transform(texts).toarray().astype(np.float32)
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0.0] = 1.0
        return mat / norms


class OllamaLocalEmbedder:
    """Local Ollama embeddings client restricted strictly to exact loopback."""

    def __init__(self, base_url: str = "http://127.0.0.1:11434", model: str = "nomic-embed-text") -> None:
        self.base_url = validate_loopback_url(base_url, allowed_ports={11434})
        self.embed_model_name = f"ollama:{model}"
        self.model = model

    def embed(self, texts: list[str]) -> np.ndarray:
        vectors: list[list[float]] = []
        with httpx.Client(timeout=30.0, follow_redirects=False, trust_env=False) as client:
            for text in texts:
                resp = client.post(
                    f"{self.base_url}/api/embeddings",
                    json={"model": self.model, "prompt": text},
                )
                resp.raise_for_status()
                vectors.append(resp.json()["embedding"])
        arr = np.array(vectors, dtype=np.float32)
        norms = np.linalg.norm(arr, axis=1, keepdims=True)
        norms[norms == 0.0] = 1.0
        return arr / norms


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    """Split text into overlapping character chunks."""
    if len(text) <= chunk_size:
        return [text]
    chunks: list[str] = []
    start = 0
    step = max(1, chunk_size - overlap)
    while start < len(text):
        chunks.append(text[start : start + chunk_size])
        if start + chunk_size >= len(text):
            break
        start += step
    return chunks


@dataclass
class CorpusManifest:
    backend: str
    embed_model: str
    chunk_size_chars: int
    chunk_overlap_chars: int
    document_count: int
    chunk_count: int
    corpus_sha256: str
    index_sha256: str
    doc_ids: list[str]
    created_at_utc: str


def build_faiss_index(
    corpus_files: list[Path],
    index_dir: Path,
    *,
    embedder: LocalEmbedder | None = None,
    chunk_size_chars: int = 800,
    chunk_overlap_chars: int = 120,
) -> CorpusManifest:
    """Build and persist a vector index (FAISS IndexFlatIP or exact NumPy IP fallback) over defensive references."""
    for p in corpus_files:
        path_l = str(p).lower().replace("\\", "/")
        if any(pat in path_l for pat in FORBIDDEN_CORPUS_PATTERNS):
            raise CorpusIsolationError(f"Refusing to index restricted file: {p}")

    emb = embedder or DeterministicHashingEmbedder()
    chunks: list[dict[str, Any]] = []
    doc_ids: list[str] = []

    for path in corpus_files:
        data = json.loads(path.read_text(encoding="utf-8"))
        docs = data.get("documents") if isinstance(data, dict) else data
        for doc in docs:
            doc_id = str(doc["doc_id"])
            title = str(doc.get("title", ""))
            source = str(doc.get("source", path.name))
            text = str(doc["text"])
            doc_sha = doc.get("sha256") or sha256_hex(canonical_json_bytes({"doc_id": doc_id, "text": text}))
            doc_ids.append(doc_id)
            for c_idx, c_text in enumerate(chunk_text(f"{title}\n{text}", chunk_size_chars, chunk_overlap_chars)):
                chunks.append(
                    {
                        "chunk_id": f"{doc_id}#c{c_idx}",
                        "doc_id": doc_id,
                        "title": title,
                        "source": source,
                        "doc_sha256": doc_sha,
                        "text": c_text,
                    }
                )

    if not chunks:
        raise ValueError("No chunks produced from corpus_files")

    vectors = emb.embed([c["text"] for c in chunks]).astype(np.float32)
    index_dir.mkdir(parents=True, exist_ok=True)
    chunks_path = index_dir / "chunks.json"
    chunks_path.write_text(json.dumps(chunks, indent=2), encoding="utf-8")

    if _FAISS_AVAILABLE and faiss is not None:
        backend_name = "faiss_index_flat_ip"
        index_path = index_dir / "index.faiss"
        index = faiss.IndexFlatIP(int(vectors.shape[1]))
        index.add(vectors)
        faiss.write_index(index, str(index_path))
    else:
        backend_name = "numpy_flat_ip_fallback"
        index_path = index_dir / "index.npy"
        np.save(index_path, vectors)

    corpus_sha = sha256_hex(canonical_json_bytes(chunks))
    index_sha = sha256_hex(index_path.read_bytes())

    manifest = CorpusManifest(
        backend=backend_name,
        embed_model=emb.embed_model_name,
        chunk_size_chars=chunk_size_chars,
        chunk_overlap_chars=chunk_overlap_chars,
        document_count=len(set(doc_ids)),
        chunk_count=len(chunks),
        corpus_sha256=corpus_sha,
        index_sha256=index_sha,
        doc_ids=sorted(set(doc_ids)),
        created_at_utc=utc_now().isoformat(),
    )
    (index_dir / "corpus_manifest.json").write_text(json.dumps(manifest.__dict__, indent=2), encoding="utf-8")
    return manifest


def retrieve_top_k(
    query_text: str,
    index_dir: Path,
    *,
    top_k: int = 5,
    embedder: LocalEmbedder | None = None,
) -> list[dict[str, Any]]:
    """Retrieve top-k defensive reference chunks from a SHA-256 verified vector index."""
    manifest = json.loads((index_dir / "corpus_manifest.json").read_text(encoding="utf-8"))
    backend = manifest.get("backend", "faiss_index_flat_ip")
    index_path = index_dir / ("index.faiss" if backend == "faiss_index_flat_ip" else "index.npy")
    if sha256_hex(index_path.read_bytes()) != manifest["index_sha256"]:
        raise ValueError("Vector index SHA-256 verification failed")

    chunks = json.loads((index_dir / "chunks.json").read_text(encoding="utf-8"))
    if sha256_hex(canonical_json_bytes(chunks)) != manifest["corpus_sha256"]:
        raise ValueError("RAG chunks.json SHA-256 verification failed")

    emb = embedder or DeterministicHashingEmbedder()
    if emb.embed_model_name != manifest.get("embed_model"):
        raise ValueError(
            f"Embedding model mismatch: index={manifest.get('embed_model')}, runtime={emb.embed_model_name}"
        )
    q_vec = emb.embed([query_text]).astype(np.float32)
    k = min(top_k, len(chunks))

    if backend == "faiss_index_flat_ip" and _FAISS_AVAILABLE and faiss is not None:
        index = faiss.read_index(str(index_path))
        scores_arr, idx_arr = index.search(q_vec, k)
        top_scores = scores_arr[0]
        top_indices = idx_arr[0]
    else:
        mat = np.load(index_path).astype(np.float32)
        sims = (mat @ q_vec[0]).astype(float)
        top_indices = np.argsort(sims)[::-1][:k]
        top_scores = sims[top_indices]

    results: list[dict[str, Any]] = []
    for score, idx in zip(top_scores, top_indices):
        if int(idx) < 0:
            continue
        item = dict(chunks[int(idx)])
        item["score"] = round(float(score), 6)
        results.append(item)
    return results
