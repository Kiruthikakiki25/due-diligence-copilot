import chromadb
from sentence_transformers import SentenceTransformer
from ingest import load_pdfs
from chunking import chunk_pages, add_headers, label_basis
model = SentenceTransformer("BAAI/bge-small-en-v1.5", device="cpu")
db = chromadb.PersistentClient(path="db")
collection = db.get_or_create_collection("docs", metadata={"hnsw:space": "cosine"})

if collection.count() == 0:
    chunks = label_basis(add_headers(chunk_pages(load_pdfs())))
    texts = [c["text"] for c in chunks]
    collection.add(
        ids=[str(i) for i in range(len(chunks))],
        documents=texts,
        embeddings=model.encode(texts, normalize_embeddings=True, show_progress_bar=True).tolist(),
        metadatas=[{"source": c["source"], "page": c["page"]} for c in chunks],
    )

def search(question, k=3):
    query = "Represent this sentence for searching relevant passages: " + question
    vector = model.encode([query], normalize_embeddings=True).tolist()
    return collection.query(query_embeddings=vector, n_results=k)

if __name__ == "__main__":
    r = search(input("Question: "))
    for text, meta, dist in zip(r["documents"][0], r["metadatas"][0], r["distances"][0]):
        print(f"\nPage {meta['page']} | similarity {1 - dist:.2f}")
        print(text[:300])