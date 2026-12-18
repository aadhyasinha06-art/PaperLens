import os
import chromadb
from sentence_transformers import SentenceTransformer
from chunker import pdf_to_chunks

PDF_FOLDER = "pdfs"
EMBED_MODEL = "BAAI/bge-small-en-v1.5"


def get_collection():
    """Open (or create) the saved database. Does NOT erase anything."""
    client = chromadb.PersistentClient(path="data/index")
    return client.get_or_create_collection("papers")


def index_pdf(pdf_path, doc_name, model, collection):
    """Chunk, embed and store one PDF. Replaces it if already indexed."""
    # remove old chunks of this document so we never get duplicates
    collection.delete(where={"doc": doc_name})

    chunks = pdf_to_chunks(pdf_path, doc_name)
    if not chunks:
        return 0

    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, normalize_embeddings=True).tolist()

    collection.add(
        ids=[f"{doc_name}_{i}" for i in range(len(chunks))],
        documents=texts,
        embeddings=embeddings,
        metadatas=[{"doc": c["doc"], "page": c["page"]} for c in chunks],
    )
    return len(chunks)


if __name__ == "__main__":
    print("Loading embedding model...")
    model = SentenceTransformer(EMBED_MODEL)
    collection = get_collection()

    for file in sorted(os.listdir(PDF_FOLDER)):
        if file.lower().endswith(".pdf"):
            name = os.path.splitext(file)[0]          # "paper1.pdf" -> "paper1"
            count = index_pdf(os.path.join(PDF_FOLDER, file), name, model, collection)
            print(f"Indexed {name}: {count} chunks")

    print("Done. Total chunks in database:", collection.count())