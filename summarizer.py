import os
import ollama
from indexer import get_collection

# ---------- Settings ----------
LLM_MODEL = "llama3.2"        # try "llama3.2:1b" for even more speed
MAX_CHARS = 9000              # total text sent to the LLM (smaller = faster)
OPTIONS = {"num_ctx": 4096, "num_predict": 500}   # limit input window and answer length
CACHE_FOLDER = "data/summaries"
# ------------------------------

os.makedirs(CACHE_FOLDER, exist_ok=True)


def get_doc_chunks(doc):
    """Get all chunks of one paper, in reading order."""
    collection = get_collection()
    data = collection.get(where={"doc": doc}, include=["documents", "metadatas"])

    items = []
    for chunk_id, text, meta in zip(data["ids"], data["documents"], data["metadatas"]):
        index = int(chunk_id.rsplit("_", 1)[1])
        items.append((index, meta["page"], text))
    items.sort()
    return [{"page": page, "text": text} for _, page, text in items]


def pick_important_text(chunks):
    """Take the start (abstract/intro) and the end (results/conclusion) of the paper."""
    start_budget = int(MAX_CHARS * 0.55)
    end_budget = MAX_CHARS - start_budget

    start, used = [], 0
    for c in chunks:
        piece = f"[p. {c['page']}] {c['text']}\n"
        if used + len(piece) > start_budget:
            break
        start.append(piece)
        used += len(piece)

    remaining = chunks[len(start):]
    end, used = [], 0
    for c in reversed(remaining):
        piece = f"[p. {c['page']}] {c['text']}\n"
        if used + len(piece) > end_budget:
            break
        end.insert(0, piece)
        used += len(piece)

    return "".join(start) + "\n...\n" + "".join(end)


def summarize_paper(doc, progress=None, use_cache=True):
    cache_file = os.path.join(CACHE_FOLDER, f"{doc}.txt")
    if use_cache and os.path.exists(cache_file):
        with open(cache_file, encoding="utf-8") as f:
            return f.read()

    chunks = get_doc_chunks(doc)
    if not chunks:
        return "No text found for this paper."

    text = pick_important_text(chunks)
    if progress:
        progress(0, 1)

    prompt = f"""Summarize the research paper "{doc}" using exactly these four headings:

Objective
Method
Key Results
Limitations

Rules:
- Use ONLY the text below. No outside knowledge.
- Put page citations like [p. 3] after claims.
- If a heading is not covered, write: Not stated in the excerpt.
- Keep each section to 2 or 3 sentences.

Text:
{text}

Summary:"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        options=OPTIONS,
    )
    summary = response["message"]["content"].strip()

    if progress:
        progress(1, 1)

    with open(cache_file, "w", encoding="utf-8") as f:
        f.write(summary)
    return summary


if __name__ == "__main__":
    name = input("Paper name (for example paper1): ")
    print("\nSummarizing, please wait...\n")
    print(summarize_paper(name, use_cache=False))