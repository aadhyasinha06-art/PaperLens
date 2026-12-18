import csv
import json
import os
from retriever import hybrid_search, MAX_DISTANCE

QUESTION_FILE = "tests/questions.json"
RESULT_FILE = "data/eval_retrieval.csv"
MODES = ["semantic", "bm25", "hybrid", "hybrid_rerank"]
K_VALUES = [1, 3, 5]


def load_questions():
    try:
        with open(QUESTION_FILE, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"Your questions.json has a syntax error: {e}")
        print("Check for a missing comma, a missing quote, or an extra comma at the end.")
        raise SystemExit


def first_hit_rank(chunks, expected):
    """Rank (1, 2, 3...) of the first chunk from a correct page, or None."""
    for rank, c in enumerate(chunks, start=1):
        if (c["doc"], c["page"]) in expected:
            return rank
    return None


questions = load_questions()
answerable = [q for q in questions if q.get("answerable")]
unanswerable = [q for q in questions if not q.get("answerable")]
print(f"{len(answerable)} answerable and {len(unanswerable)} unanswerable questions\n")

os.makedirs("data", exist_ok=True)
ranks = {mode: [] for mode in MODES}     # one rank (or None) per answerable question

for mode in MODES:
    print(f"Running mode: {mode} ...")
    for q in answerable:
        expected = {(q["doc"], p) for p in q["pages"]}
        chunks, _ = hybrid_search(q["question"], mode=mode)
        ranks[mode].append(first_hit_rank(chunks, expected))

# ---------- summary table ----------
n = len(answerable)
print("\n" + "=" * 62)
print(f"{'Method':<16}" + "".join(f"{'Hit@'+str(k):>9}" for k in K_VALUES) + f"{'MRR':>9}")
print("-" * 62)
for mode in MODES:
    row = f"{mode:<16}"
    for k in K_VALUES:
        hits = sum(1 for r in ranks[mode] if r is not None and r <= k)
        row += f"{hits / n:>9.2f}"
    mrr = sum(1 / r for r in ranks[mode] if r) / n
    row += f"{mrr:>9.2f}"
    print(row)
print("=" * 62)
print("Hit@k = share of questions where a correct page is in the top k results")
print("MRR   = average of 1/rank of the first correct result (1.0 is perfect)")

# ---------- refusal check (uses the distance threshold) ----------
if unanswerable:
    rejected = 0
    for q in unanswerable:
        _, best = hybrid_search(q["question"], mode="semantic")
        if best is None or best > MAX_DISTANCE:
            rejected += 1
    print(f"\nUnanswerable questions rejected by the distance filter: "
          f"{rejected} of {len(unanswerable)}")
    print("(the ones that pass are left for the LLM prompt rule to refuse)")

# ---------- save per-question results ----------
with open(RESULT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["question", "pages"] + MODES)
    for i, q in enumerate(answerable):
        writer.writerow([q["question"], q["pages"]] + [ranks[m][i] for m in MODES])
print(f"\nPer-question ranks saved to {RESULT_FILE}")

# ---------- show questions that failed everywhere ----------
print("\nQuestions where NO method found the right page (check your page numbers!):")
for i, q in enumerate(answerable):
    if all(ranks[m][i] is None for m in MODES):
        print("  -", q["question"])