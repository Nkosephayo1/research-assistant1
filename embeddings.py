# embeddings.py
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
import os
from config import HF_EMBEDDINGS_MODEL, FAISS_INDEX_PATH

# Load embedding model
embed_model = SentenceTransformer(HF_EMBEDDINGS_MODEL)


def embed_text(text: str) -> np.ndarray:
    return embed_model.encode([text], normalize_embeddings=True)[0]


def save_faiss_index(index: faiss.IndexFlatIP, path=FAISS_INDEX_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    faiss.write_index(index, path)


def load_faiss_index(path=FAISS_INDEX_PATH):
    if os.path.exists(path):
        return faiss.read_index(path)
    else:
        return faiss.IndexFlatIP(embed_model.get_sentence_embedding_dimension())
