"""RAG knowledge base documents and pgvector chunk ORM models."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, GUID, StringArrayCompat, VectorCompat


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class RagDocument(Base):
    """Approved scientific/regulatory document ingested into the RAG knowledge base."""

    __tablename__ = "rag_documents"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    source_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("scientific_sources.id", ondelete="RESTRICT"), nullable=False
    )
    collection_name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    document_version: Mapped[str] = mapped_column(String(64), nullable=False)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=_utcnow, nullable=False
    )

    chunks: Mapped[list["RagChunk"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
    )


class RagChunk(Base):
    """Chunked text and 768-dim embedding stored in PostgreSQL + pgvector."""

    __tablename__ = "rag_chunks"

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)
    document_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("rag_documents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    section_or_page: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    topic_tags: Mapped[Optional[list[str]]] = mapped_column(StringArrayCompat(), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[Optional[list[float]]] = mapped_column(VectorCompat(768), nullable=True)

    document: Mapped["RagDocument"] = relationship(back_populates="chunks")
