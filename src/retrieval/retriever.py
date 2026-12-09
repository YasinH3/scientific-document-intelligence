from sqlalchemy import select
from sqlalchemy.orm import Session

from src.database.models import Document, Chunk
from src.ingestion.embeddings import generate_embeddings


def search_documents(
    session: Session,
    query: str,
    top_k: int = 5
) -> list[dict]:

    query_embedding = generate_embeddings([query])[0]

    distance = Chunk.embedding.cosine_distance(
        query_embedding
    )

    stmt = (
        select(
            Chunk,
            Document.filename,
            distance.label("distance")
        )
        .join(Document, Chunk.document_id == Document.id)
        .order_by(distance)
        .limit(top_k)
    )

    rows = session.execute(stmt).all()

    return [
        {
            "chunk_id": chunk.id,
            "document_id": chunk.document_id,
            "filename": filename,
            "content": chunk.content,
            "page_number": chunk.page_number,
            "similarity": 1.0 - float(distance)
        }
        for chunk, filename, distance in rows
    ]