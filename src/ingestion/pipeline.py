from pathlib import Path

from src.ingestion.pdf_parser import extract_pages
from src.ingestion.chunking import create_chunks
from src.ingestion.embeddings import generate_embeddings

from src.database.connection import SessionLocal
from src.database.models import Document, Chunk


def ingest_pdf(file_path: str | Path) -> dict:

    path = Path(file_path)

    # 1. Extracción
    pages = extract_pages(path)

    # 2. Chunking
    chunks = create_chunks(pages)

    if not chunks:
        raise ValueError("No text found in document")

    # 3. Embeddings
    embeddings = generate_embeddings([
        chunk["content"] for chunk in chunks
    ])

    # 4. Persistencia
    with SessionLocal.begin() as session:

        document = Document(filename=path.name)

        for chunk, embedding in zip(chunks, embeddings):

            document.chunks.append(
                Chunk(
                    content=chunk["content"],
                    page_number=chunk["page_number"],
                    embedding=embedding
                )
            )

        session.add(document)
        session.flush()

        result = {
            "document_id": document.id,
            "filename": document.filename,
            "pages": len(pages),
            "chunks": len(chunks)
        }

    return result