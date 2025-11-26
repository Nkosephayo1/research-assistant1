# knowledge_base.py
from embeddings import embed_text, load_faiss_index, save_faiss_index
import os
import pickle
import numpy as np

INDEX_PATH = "data/faiss_index"
META_PATH = "data/faiss_meta.pkl"

# Load index and metadata
index = load_faiss_index(INDEX_PATH)
if os.path.exists(META_PATH):
    with open(META_PATH, "rb") as f:
        metadata = pickle.load(f)
else:
    metadata = []


def add_to_kb(text: str, source: str):
    vector = embed_text(text)
    index.add(np.array([vector], dtype="float32"))
    metadata.append({"source": source, "text": text})
    save_faiss_index(index, INDEX_PATH)
    with open(META_PATH, "wb") as f:
        pickle.dump(metadata, f)


def search_kb(query: str, top_k=5):
    vector = embed_text(query)
    D, I = index.search(np.array([vector], dtype="float32"), top_k)
    results = [metadata[i] for i in I[0] if i < len(metadata)]
    return results
