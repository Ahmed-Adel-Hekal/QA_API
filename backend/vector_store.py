import os
import pickle
import faiss
import numpy as np
import google.generativeai as genai  


VECTOR_FOLDER = "vector_store"
os.makedirs(VECTOR_FOLDER, exist_ok=True)

def get_embedding(text):
    """Generate an embedding vector for a given text string."""
    text = text.replace("\n", " ")
    resp = genai.embed_content(  
        model="models/text-embedding-004",  
        content=text
    )
    return np.array(resp["embedding"], dtype="float32")  
 
def save_to_faiss(user_id, texts):

    index_path = os.path.join(VECTOR_FOLDER, f"{user_id}_index.faiss")
    meta_path = os.path.join(VECTOR_FOLDER, f"{user_id}_metadata.pkl")

    if os.path.exists(index_path):
        index = faiss.read_index(index_path)
        with open(meta_path, "rb") as f:
            metadata = pickle.load(f)
    else:
        index = faiss.IndexFlatL2(768) 
        metadata = []

    for text in texts:
        emb = get_embedding(text)
        index.add(np.array([emb]))
        metadata.append(text)

    faiss.write_index(index, index_path)
    with open(meta_path, "wb") as f:
        pickle.dump(metadata, f)

def search_faiss(user_id, query, top_k=3):

    index_path = os.path.join(VECTOR_FOLDER, f"{user_id}_index.faiss")
    meta_path = os.path.join(VECTOR_FOLDER, f"{user_id}_metadata.pkl")

    if not os.path.exists(index_path):
        return []

    index = faiss.read_index(index_path)
    with open(meta_path, "rb") as f:
        metadata = pickle.load(f)

    query_emb = get_embedding(query)
    D, I = index.search(np.array([query_emb]), top_k)

    return [metadata[i] for i in I[0] if i < len(metadata)]
