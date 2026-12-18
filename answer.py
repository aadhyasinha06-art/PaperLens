import re
import ollama
from retriever import hybrid_search, MAX_DISTANCE
from citation import validate_answer

# ---------- Settings ----------
LLM_MODEL = "llama3.2"      # use "llama3.2:1b" if your PC is low on RAM
SHOW_DEBUG = False
NOT_FOUND = "The provided papers do not contain this information."
HISTORY_TURNS = 4           # how many recent messages to use for follow-ups
CONDENSE_OPTIONS = {"num_ctx": 2048, "num_predict": 80}
# ------------------------------

# words that suggest a question depends on earlier chat
FOLLOW_UP_WORDS = {
    "it", "its", "this", "that", "they", "them", "their", "these", "those",
    "he", "she", "his", "her", "also", "another", "former", "latter",
    "same", "more", "above", "previous", "paper", "one",
}


def looks_like_follow_up(question):
    """Cheap check so we skip the extra LLM call for clearly standalone questions."""
    words = re.findall(r"\w+", question.lower())
    if len(words) <= 6:
        return True
    return any(w in FOLLOW_UP_WORDS for w in words)


def condense_question(question, history):
    """Rewrite a follow-up question into a standalone one using recent chat."""
    if not history or not looks_like_follow_up(question):
        return question

    recent = history[-HISTORY_TURNS:]
    lines = ""
    for m in recent:
        who = "User" if m["role"] == "user" else "Assistant"
        lines += f"{who}: {m['text'][:300]}\n"

    prompt = f"""Rewrite the follow-up question so it can be understood without the conversation.
Replace words like "it", "this", "that paper" with what they refer to.
Do NOT answer the question. If it is already clear, return it unchanged.
Output ONLY the rewritten question.

Conversation:
{lines}
Follow-up question: {question}

Standalone question:"""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        options=CONDENSE_OPTIONS,
    )
    rewritten = response["message"]["content"].strip().split("\n")[0].strip('" ')

    # safety: if the rewrite is empty or strangely long, use the original
    if not rewritten or len(rewritten) > 300:
        return question
    return rewritten


def build_prompt(question, chunks):
    context = ""
    for c in chunks:
        context += f"[{c['doc']}, p. {c['page']}]\n{c['text']}\n\n"

    return f"""You are a research assistant. Answer the question using ONLY the context below.

Rules:
- After every claim, cite the source exactly like [paper1, p. 7].
- Only cite sources that appear in the context.
- If the context does not contain the answer, reply exactly: {NOT_FOUND}

Context:
{context}
Question: {question}

Answer:"""


def answer(question, docs=None, mode="hybrid_rerank", history=None):
    """
    history: list of {"role": "user"/"assistant", "text": "..."} (earlier messages only)

    Returns a dict:
      text        final answer (fake citations removed)
      sources     chunks that were really cited
      retrieved   all chunks given to the LLM
      warning     message if something was wrong, else None
      search_query  the standalone question actually used for searching
    """
    search_query = condense_question(question, history or [])

    chunks, best_distance = hybrid_search(search_query, docs, mode)

    if SHOW_DEBUG:
        print(f"\nDEBUG search query: {search_query}")
        print(f"DEBUG best semantic distance: {best_distance}")

    if not chunks or best_distance is None or best_distance > MAX_DISTANCE:
        return {"text": NOT_FOUND, "sources": [], "retrieved": [],
                "warning": None, "search_query": search_query}

    prompt = build_prompt(search_query, chunks)
    response = ollama.chat(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    raw = response["message"]["content"].strip()

    if NOT_FOUND.lower() in raw.lower():
        return {"text": NOT_FOUND, "sources": [], "retrieved": chunks,
                "warning": None, "search_query": search_query}

    check = validate_answer(raw, chunks)

    warning = None
    if check["invalid"]:
        warning = f"{len(check['invalid'])} citation(s) were not found in the retrieved text and were removed."
    elif not check["has_citation"]:
        warning = "The answer has no citations. Check it against the sources below."

    sources = check["cited"] or chunks

    return {
        "text": check["text"],
        "sources": sources,
        "retrieved": chunks,
        "warning": warning,
        "search_query": search_query,
    }


if __name__ == "__main__":
    chat = []   # remembers the conversation in the terminal too
    while True:
        q = input("\nAsk a question (or type 'quit'): ")
        if q.lower() == "quit":
            break

        result = answer(q, history=chat)

        print("\n(Searched for:", result["search_query"], ")")
        print("\nANSWER:\n", result["text"])
        if result["warning"]:
            print("\nWARNING:", result["warning"])
        print("\nSOURCES CITED:")
        for c in result["sources"]:
            print(f"  [{c['doc']}, p. {c['page']}]")

        chat.append({"role": "user", "text": q})
        chat.append({"role": "assistant", "text": result["text"]})