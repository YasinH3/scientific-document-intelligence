from sqlalchemy import select

from src.database.connection import SessionLocal
from src.database.models import Document, Chunk


with SessionLocal() as session:

    document = Document(filename="example.pdf")

    chunk = Chunk(
        content="Deep learning applied to biology.",
        page_number=1,
        embedding=[0.1] * 384
    )

    document.chunks.append(chunk)

    session.add(document)
    session.commit()

    query_vector = [0.1] * 384

    stmt = (
        select(Chunk)
        .order_by(
            Chunk.embedding.cosine_distance(query_vector)
        )
        .limit(3)
    )

    results = session.scalars(stmt).all()

    for result in results:
        print(result.content)
        print(result.document.filename)