from langchain_core.tools import tool
from sqlalchemy import select

from src.database.connection import SessionLocal
from src.database.models import Document
from src.retrieval.retriever import search_documents


@tool
def search_document_content(
    query: str,
    top_k: int = 5
) -> list[dict]:
    """Search scientific documents for relevant information
    using semantic similarity."""

    top_k = max(1, min(top_k, 10))

    with SessionLocal() as session:

        return search_documents(
            session=session,
            query=query,
            top_k=top_k
        )


@tool
def list_documents() -> list[dict]:
    """List all available documents and their IDs."""

    with SessionLocal() as session:

        documents = session.scalars(
            select(Document).order_by(Document.id)
        ).all()

        return [
            {
                "id": doc.id,
                "filename": doc.filename
            }
            for doc in documents
        ]


@tool
def get_document_metadata(document_id: int) -> dict:
    """Get metadata about a specific document using its ID."""

    with SessionLocal() as session:

        document = session.get(Document, document_id)

        if document is None:
            return {"error": "Document not found"}

        return {
            "id": document.id,
            "filename": document.filename,
            "created_at": document.created_at.isoformat(),
            "total_chunks": len(document.chunks)
        }


TOOLS = [
    search_document_content,
    list_documents,
    get_document_metadata
]