import os
import uuid
import chromadb
from chromadb.utils import embedding_functions

# ── ChromaDB Setup ───────────────────────────────────
CHROMA_PATH = "./chroma_db"   # local folder, Railway will persist this

client = chromadb.PersistentClient(path=CHROMA_PATH)

embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"   # small, fast, free model
)


# ── Extract Text from Files ──────────────────────────
def extract_text(file_bytes: bytes, file_type: str) -> str:
    if file_type == "txt":
        return file_bytes.decode("utf-8", errors="ignore")

    elif file_type == "pdf":
        import io
        import PyPDF2
        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    elif file_type == "docx":
        import io
        from docx import Document
        doc = Document(io.BytesIO(file_bytes))
        return "\n".join(p.text for p in doc.paragraphs)

    return ""


# ── Split Text into Chunks ───────────────────────────
def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
    return chunks


# ── Store Document in ChromaDB ───────────────────────
def store_document(text: str, collection_name: str):
    chunks = chunk_text(text)
    collection = client.get_or_create_collection(
        name=collection_name,
        embedding_function=embedding_fn
    )
    ids = [str(uuid.uuid4()) for _ in chunks]
    collection.add(documents=chunks, ids=ids)
    return len(chunks)


# ── Search ChromaDB for Relevant Chunks ─────────────
def search_document(query: str, collection_name: str, top_k: int = 4):
    collection = client.get_collection(
        name=collection_name,
        embedding_function=embedding_fn
    )
    results = collection.query(query_texts=[query], n_results=top_k)
    return results["documents"][0]   # list of relevant chunks


# ── Delete Document from ChromaDB ───────────────────
def delete_document(collection_name: str):
    try:
        client.delete_collection(name=collection_name)
    except Exception:
        pass