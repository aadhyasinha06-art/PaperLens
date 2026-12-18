import os
import re
import chromadb
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder

# ---------- Settings ----------
EMBED_MODEL = "BAAI/bge-small-en-v1.5"
RERANK_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"
PREFIX = "Represent this sentence for searching relevant passages: "
CANDIDATES = 20        # how many chunks each search method returns
FINAL_K = 5            # how many chunks go to the LLM after reranking
MAX_DISTANCE = 0.95    # if even the best semantic match is farther, say "not found"
RRF_K = 60             # standard constant for Reciprocal Rank Fusion
# ------------------------------

print("Loading search models...")
embedder = SentenceTransformer(EMBED_MODEL)
reranker = CrossEncoder(RERANK_MODEL)
client = chromadb.PersistentClient(path="data/index")
collection = client.get_or_create_collection("papers")


def _auto_index_if_empty():
    """On a fresh server (e.g. Streamlit Cloud) the index does not exist yet.
    Build it once from the PDFs in the pdfs/ folder."""
    if collection.count() > 0 or not os.path.isdir("pdfs"):
        return
    from indexer import index_pdf
    for f in sorted(os.listdir("pdfs")):
        if f.lower().endswith(".pdf"):
            name = os.path.splitext(f)[0]
            index_pdf(os.path.join("pdfs", f), name, embedder, collection)


_auto_index_if_empty()

# BM25 index is kept in memory and rebuilt when the number of chunks changes
_bm25 = None
_bm25_ids = []
_bm25_chunks = []
_bm25_count = -1


def tokenize(text):
    return re.findall(r"\w+", text.lower())


def build_bm25_if_needed():
    global _bm25, _bm25_ids, _bm25_chunks, _bm25_count
    count = collection.count()
    if count == _bm25_count:
        return
    data = collection.get(include=["documents", "metadatas"])
    _bm25_ids = data["ids"]
    _bm25_chunks = [
        {"id": i, "text": t, "doc": m["doc"], "page": m["page"]}
        for i, t, m in zip(data["ids"], data["documents"], data["metadatas"])
    ]
    if _bm25_chunks:
        _bm25 = BM25Okapi([tokenize(c["text"]) for c in _bm25_chunks])
    else:
        _bm25 = None
    _bm25_count = count


def semantic_search(question, docs):
    """Returns a list of chunks ranked by meaning, each with a distance."""
    n = collection.count()
    if n == 0:
        return []
    q_emb = embedder.encode(PREFIX + question, normalize_embeddings=True).tolist()
    where = {"doc": {"$in": docs}} if docs else None
    res = collection.query(
        query_embeddings=[q_emb],
        n_results=min(CANDIDATES, n),
        where=where,
        include=["documents", "metadatas", "distances"],
    )
    out = []
    for i, t, m, d in zip(
        res["ids"][0], res["documents"][0], res["metadatas"][0], res["distances"][0]
    ):
        out.append({"id": i, "text": t, "doc": m["doc"], "page": m["page"], "distance": d})
    return out


def keyword_search(question, docs):
    """Returns a list of chunks ranked by BM25 keyword score."""
    if _bm25 is None:
        return []
    scores = _bm25.get_scores(tokenize(question))
    ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
    out = []
    for i in ranked:
        if scores[i] <= 0:
            break
        chunk = _bm25_chunks[i]
        if docs and chunk["doc"] not in docs:
            continue
        out.append(dict(chunk, distance=None))
        if len(out) == CANDIDATES:
            break
    return out


def rrf_merge(*ranked_lists):
    """Reciprocal Rank Fusion: combine several rankings into one."""
    scores = {}
    chunks = {}
    for ranked in ranked_lists:
        for rank, c in enumerate(ranked):
            scores[c["id"]] = scores.get(c["id"], 0) + 1 / (RRF_K + rank + 1)
            # keep the semantic distance if we have it
            if c["id"] not in chunks or c["distance"] is not None:
                chunks[c["id"]] = c
    order = sorted(scores, key=lambda i: scores[i], reverse=True)
    return [chunks[i] for i in order]


def hybrid_search(question, docs=None, mode="hybrid_rerank"):
    """
    mode: "semantic", "bm25", "hybrid", or "hybrid_rerank"
    docs: list of paper names to search in, or None for all papers
    Returns (chunks, best_distance)
    """
    build_bm25_if_needed()
    sem = semantic_search(question, docs)
    best_distance = sem[0]["distance"] if sem else None

    if mode == "semantic":
        return sem[:FINAL_K], best_distance
    kw = keyword_search(question, docs)
    if mode == "bm25":
        return kw[:FINAL_K], best_distance

    merged = rrf_merge(sem, kw)
    if mode == "hybrid":
        return merged[:FINAL_K], best_distance

    # rerank: the cross-encoder scores each (question, chunk) pair
    if not merged:
        return [], best_distance
    pairs = [(question, c["text"]) for c in merged]
    scores = reranker.predict(pairs)
    for c, s in zip(merged, scores):
        c["rerank_score"] = float(s)
    merged.sort(key=lambda c: c["rerank_score"], reverse=True)
    return merged[:FINAL_K], best_distance
