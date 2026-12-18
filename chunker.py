import pymupdf

CHUNK_SIZE = 800
OVERLAP = 100

LIGATURES = {"ﬁ": "fi", "ﬀ": "ff", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl"}


def clean_text(text):
    for bad, good in LIGATURES.items():
        text = text.replace(bad, good)
    text = text.replace("- ", "")        # fix words split across lines like "inte- gral"
    return " ".join(text.split())


def split_text(text, size, overlap):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))

        # move the cut back to the nearest space so we don't split a word
        if end < len(text):
            space = text.rfind(" ", start, end)
            if space > start:
                end = space

        chunks.append(text[start:end].strip())

        if end >= len(text):
            break

        # step back for overlap, then move forward to the next word start
        start = max(end - overlap, start + 1)
        next_space = text.find(" ", start)
        if next_space != -1 and next_space < end:
            start = next_space + 1
    return chunks


def pdf_to_chunks(pdf_path, doc_name):
    pdf = pymupdf.open(pdf_path)
    all_chunks = []

    for page_number, page in enumerate(pdf, start=1):
        text = clean_text(page.get_text())
        if len(text) < 50:
            continue

        for piece in split_text(text, CHUNK_SIZE, OVERLAP):
            all_chunks.append({
                "doc": doc_name,
                "page": page_number,
                "text": piece,
            })
    return all_chunks


if __name__ == "__main__":
    chunks = pdf_to_chunks("pdfs/paper1.pdf", "paper1")
    print("Total chunks:", len(chunks))
    for c in chunks[:3]:
        print(f"[{c['doc']}, page {c['page']}]")
        print(c["text"])
        print("-" * 60)