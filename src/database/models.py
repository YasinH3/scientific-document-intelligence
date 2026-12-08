from datetime import datetime

from sqlalchemy import (
    String, Text, ForeignKey, DateTime, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector

from src.database.connection import Base


class Document(Base):

    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(primary_key=True)

    filename: Mapped[str] = mapped_column(String(255))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    chunks: Mapped[list["Chunk"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan"
    )


class Chunk(Base):

    __tablename__ = "chunks"

    id: Mapped[int] = mapped_column(primary_key=True)

    document_id: Mapped[int] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        index=True
    )

    content: Mapped[str] = mapped_column(Text)

    page_number: Mapped[int]

    embedding = mapped_column(
        Vector(384),
        nullable=False
    )

    document: Mapped["Document"] = relationship(
        back_populates="chunks"
    )