from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException,
    Response
)

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from src.api.dependencies import get_db
from src.api.schemas import (
    DocumentResponse,
    IngestionResponse,
    SearchRequest,
    SearchResult
)
from src.database.models import Document
from src.ingestion.pipeline import ingest_pdf
from src.retrieval.retriever import search_documents

from langgraph.errors import GraphRecursionError

from src.agents.agent import run_agent
from src.api.schemas import ChatRequest, ChatResponse

router = APIRouter()

@router.get("/health")
def health(db: Session = Depends(get_db)):

    db.execute(text("SELECT 1"))

    return {
        "status": "ok",
        "database": "connected"
    }


@router.post(
    "/documents",
    response_model=IngestionResponse,
    status_code=201
)
def upload_document(file: UploadFile = File(...)):

    filename = Path(file.filename or "").name

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    max_size = 20 * 1024 * 1024

    content = file.file.read(max_size + 1)

    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail="Maximum file size is 20 MB"
        )

    with TemporaryDirectory() as tmp_dir:

        file_path = Path(tmp_dir) / filename
        file_path.write_bytes(content)

        try:
            result = ingest_pdf(file_path)

        except (ValueError, pymupdf.FileDataError) as e:
            raise HTTPException(
                status_code=422,
                detail="Invalid PDF or no extractable text"
            ) from e

    return result


@router.get(
    "/documents",
    response_model=list[DocumentResponse]
)
def list_documents(db: Session = Depends(get_db)):

    stmt = select(Document).order_by(Document.id)

    return db.scalars(stmt).all()


@router.delete(
    "/documents/{document_id}",
    status_code=204
)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):

    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    db.delete(document)
    db.commit()

    return Response(status_code=204)


@router.post(
    "/search",
    response_model=list[SearchResult]
)
def semantic_search(
    request: SearchRequest,
    db: Session = Depends(get_db)
):

    return search_documents(
        session=db,
        query=request.query,
        top_k=request.top_k
    )

@router.post(
    "/chat",
    response_model=ChatResponse
)
def chat(request: ChatRequest):

    try:
        return run_agent(request.question)

    except GraphRecursionError as e:

        raise HTTPException(
            status_code=503,
            detail="Agent execution limit reached"
        ) from e