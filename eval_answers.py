import csv
import json
import os
import time
from answer import answer, NOT_FOUND

QUESTION_FILE = "tests/questions.json"
RESULT_FILE = "data/eval_answers.csv"

with open(QUESTION_FILE, encoding="utf-8") as f:
    questions = json.load(f)

limit = input(f"How many questions to run? (Enter = all {len(questions)}): ").strip()
if limit.isdigit():
    questions = questions[: int(limit)]

os.makedirs("data", exist_ok=True)
rows = []
stats = {"ans_total": 0, "ans_correct": 0, "cite_ok": 0, "bad_cite": 0,
         "un_total": 0, "un_refused": 0}
times = []

for i, q in enumerate(questions, start=1):
    print(f"[{i}/{len(questions)}] {q['question']}")
    start = time.time()
    result = answer(q["question"])           # each question is tested on its own
    times.append(time.time() - start)
    text = result["text"]

    if q.get("answerable"):
        stats["ans_total"] += 1
        expected = {(q["doc"], p) for p in q["pages"]}

        correct = q["keyword"].lower() in text.lower()
        cited = {(c["doc"], c["page"]) for c in result["sources"]}
        cite_ok = bool(cited & expected) and NOT_FOUND not in text
        has_bad = bool(result["warning"] and "removed" in result["warning"])

        stats["ans_correct"] += correct
        stats["cite_ok"] += cite_ok
        stats["bad_cite"] += has_bad
        rows.append([q["question"], "answerable", correct, cite_ok, has_bad, text])
    else:
        stats["un_total"] += 1
        refused = NOT_FOUND.lower() in text.lower()
        stats["un_refused"] += refused
        rows.append([q["question"], "unanswerable", refused, "", "", text])

# ---------- summary ----------
print("\n" + "=" * 55)
if stats["ans_total"]:
    n = stats["ans_total"]
    print(f"Answer contains the correct keyword : {stats['ans_correct']}/{n}"
          f"  ({stats['ans_correct'] / n:.0%})")
    print(f"Citation points to a correct page   : {stats['cite_ok']}/{n}"
          f"  ({stats['cite_ok'] / n:.0%})")
    print(f"Answers with invented citations     : {stats['bad_cite']}/{n}")
if stats["un_total"]:
    n = stats["un_total"]
    print(f"Unanswerable correctly refused      : {stats['un_refused']}/{n}"
          f"  ({stats['un_refused'] / n:.0%})")
print(f"Average time per question           : {sum(times) / len(times):.1f} s")
print("=" * 55)

with open(RESULT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["question", "type", "correct_or_refused", "citation_ok",
                     "invented_citation", "answer"])
    writer.writerows(rows)
print(f"Full answers saved to {RESULT_FILE}")
print("Open the CSV in Excel and read the answers. Keyword matching is only a rough check.")