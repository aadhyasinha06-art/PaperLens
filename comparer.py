import ollama
from retriever import hybrid_search, MAX_DISTANCE

# ---------- Settings ----------
LLM_MODEL = "llama3.2"
OPTIONS = {"num_ctx": 4096, "num_predict": 200}
NOT_FOUND = "Not found in this paper."

# the aspects shown in the comparison table
ASPECTS = {
    "Objective": "What is the main goal or problem this paper addresses?",
    "Method": "What method, approach or device does this paper propose or use?",
    "Dataset / Setup": "What dataset, experimental setup or materials does this paper use?",
    "Key Results": "What are the main results, numbers and performance of this paper?",
    "Limitations": "What limitations or future work does this paper mention?",
}
# ------------------------------


def extract_aspect(doc, aspect_question):
    """Ask the LLM about ONE aspect of ONE paper. Returns (text, chunks)."""
    chunks, best_distance = hybrid_search(aspect_question, docs=[doc], mode="hybrid_rerank")

    if not chunks or best_distance is None or best_distance > MAX_DISTANCE:
        return NOT_FOUND, []

    context = ""
    for c in chunks[:3]:                      # top 3 chunks keeps the prompt short
        context += f"[{c['doc']}, p. {c['page']}]\n{c['text']}\n\n"

    prompt = f"""Answer in 1 or 2 short sentences using ONLY the context.
Cite pages like [p. 3]. If the context does not contain the answer, reply exactly: {NOT_FOUND}

Context:
{context}
Question: {aspect_question}

Answer:"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        options=OPTIONS,
    )
    return response["message"]["content"].strip(), chunks[:3]


def compare_papers(docs, aspects=None, progress=None):
    """
    docs: list of paper names
    aspects: list of aspect names (keys of ASPECTS). None = all.
    Returns: {aspect: {doc: text}}
    """
    aspects = aspects or list(ASPECTS.keys())
    total = len(docs) * len(aspects)
    done = 0

    table = {}
    for aspect in aspects:
        table[aspect] = {}
        for doc in docs:
            text, _ = extract_aspect(doc, ASPECTS[aspect])
            table[aspect][doc] = text
            done += 1
            if progress:
                progress(done, total)
    return table


def to_markdown(table, docs):
    """Turn the result into a markdown table."""
    header = "| Aspect | " + " | ".join(docs) + " |\n"
    divider = "|---|" + "---|" * len(docs) + "\n"
    rows = ""
    for aspect, by_doc in table.items():
        cells = [by_doc[d].replace("\n", " ").replace("|", "/") for d in docs]
        rows += f"| **{aspect}** | " + " | ".join(cells) + " |\n"
    return header + divider + rows


if __name__ == "__main__":
    names = input("Paper names separated by comma (e.g. paper1,paper2): ")
    docs = [n.strip() for n in names.split(",") if n.strip()]
    print("\nComparing, please wait...\n")
    result = compare_papers(docs, aspects=["Objective", "Method"])
    print(to_markdown(result, docs))