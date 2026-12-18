import pymupdf

pdf = pymupdf.open("pdfs/paper1.pdf")

for page_number, page in enumerate(pdf, start=1):
    text = page.get_text()
    print(f"--- Page {page_number} ---")
    print(text[:300])