from functools import lru_cache

from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model():

    return SentenceTransformer(
        MODEL_NAME,
        device="cpu"
    )


def generate_embeddings(texts: list[str]) -> list[list[float]]:

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        batch_size=32,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    return embeddings.tolist()