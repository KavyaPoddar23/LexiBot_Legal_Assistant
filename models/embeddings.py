from sentence_transformers import SentenceTransformer


model = None


def load_embedding_model():
    try:
        global model
        if model is None:
            model = SentenceTransformer("all-MiniLM-L6-v2")
        return model
    except Exception as e:
        print(f"Error loading embedding model: {str(e)}")
        return None


def get_embeddings(texts):
    try:
        embedding_model = load_embedding_model()
        if embedding_model is None:
            raise ValueError("Embedding model could not be loaded")
        
        embeddings = embedding_model.encode(texts, convert_to_numpy=True)
        return embeddings

    except Exception as e:
        print(f"Error generating embeddings: {str(e)}")
        return None