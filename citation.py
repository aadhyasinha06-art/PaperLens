import re

# matches [paper1, p. 7]  [paper1, p.7]  [paper1, page 7]  [paper1, pp. 7]
CITATION_PATTERN = re.compile(
    r"\[\s*([^\[\],]+?)\s*,\s*(?:pp?\.|pages?)\s*(\d+)\s*\]", re.IGNORECASE
)
# matches page-only citations like [p. 3] (used by summaries and comparisons)
PAGE_ONLY_PATTERN = re.compile(r"\[\s*(?:pp?\.|pages?)\s*(\d+)\s*\]", re.IGNORECASE)


def validate_answer(answer_text, chunks):
    """
    Checks citations in an answer against the chunks that were given to the LLM.

    Returns a dict:
      text         the answer with fake citations replaced by [invalid citation]
      cited        chunks that were really cited (no duplicates)
      invalid      list of citation strings that were not in the context
      has_citation True if at least one valid citation exists
    """
    allowed = {(c["doc"].lower(), int(c["page"])) for c in chunks}

    invalid = []
    valid_pairs = set()

    def check(match):
        doc = match.group(1).strip()
        page = int(match.group(2))
        if (doc.lower(), page) in allowed:
            valid_pairs.add((doc.lower(), page))
            return match.group(0)             # keep it as it is
        invalid.append(match.group(0))
        return "[invalid citation]"

    cleaned = CITATION_PATTERN.sub(check, answer_text)

    # keep only the chunks that were really cited, one per (paper, page)
    cited, seen = [], set()
    for c in chunks:
        key = (c["doc"].lower(), int(c["page"]))
        if key in valid_pairs and key not in seen:
            cited.append(c)
            seen.add(key)

    return {
        "text": cleaned,
        "cited": cited,
        "invalid": invalid,
        "has_citation": len(valid_pairs) > 0,
    }


def validate_page_only(text, allowed_pages):
    """
    For summaries and comparisons, where citations look like [p. 3].
    allowed_pages: set of page numbers that really exist in the paper.
    """
    invalid = []

    def check(match):
        if int(match.group(1)) in allowed_pages:
            return match.group(0)
        invalid.append(match.group(0))
        return "[invalid citation]"

    return PAGE_ONLY_PATTERN.sub(check, text), invalid


if __name__ == "__main__":
    # quick self-test
    chunks = [
        {"doc": "paper1", "page": 2, "text": "tunable bandwidth of 30 MHz"},
        {"doc": "paper1", "page": 1, "text": "suppress spurious modes"},
    ]
    test = "The bandwidth is 30 MHz [paper1, p. 2]. It costs $5 [paper1, p. 12]."
    result = validate_answer(test, chunks)
    print("Text   :", result["text"])
    print("Invalid:", result["invalid"])
    print("Cited  :", [(c["doc"], c["page"]) for c in result["cited"]])