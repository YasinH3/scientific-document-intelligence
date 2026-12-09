from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentResponse(BaseModel):

    id: int
    filename: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class IngestionResponse(BaseModel):

    document_id: int
    filename: str
    pages: int
    chunks: int


class SearchRequest(BaseModel):

    query: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=50)


class SearchResult(BaseModel):

    chunk_id: int
    document_id: int
    filename: str
    content: str
    page_number: int
    similarity: float


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=4000
    )


class ChatResponse(BaseModel):

    answer: str
    tools_used: list[str]