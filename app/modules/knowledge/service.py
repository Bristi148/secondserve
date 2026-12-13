from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.integrations.llm.client import create_embedding, create_embeddings
from app.modules.knowledge.models import KnowledgeDocument
from app.modules.knowledge.repository import KnowledgeRepository
from app.modules.knowledge.schemas import (
    KnowledgeIngestResponse,
    KnowledgeSearchResult,
    KnowledgeSourceSummary,
)


def chunk_text(text: str, chunk_size: int = 700, overlap: int = 120) -> list[str]:
    """Split text into overlapping chunks along paragraph/word boundaries."""
    cleaned = "\n".join(line.rstrip() for line in text.strip().splitlines())
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: list[str] = []
    start = 0
    length = len(cleaned)

    while start < length:
        end = min(start + chunk_size, length)
        if end < length:
            min_split = start + max(overlap + 1, chunk_size // 2)
            for sep in ("\n\n", "\n", " "):
                split_at = cleaned.rfind(sep, min_split, end)
                if split_at != -1:
                    end = split_at
                    break

        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)

        if end >= length:
            break
        start = max(end - overlap, start + 1)

    return chunks


class KnowledgeService:
    def __init__(self, session: AsyncSession):
        self.repository = KnowledgeRepository(session)

    async def ingest(self, title: str, source: str, content: str) -> KnowledgeIngestResponse:
        pieces = chunk_text(content)
        if not pieces:
            return KnowledgeIngestResponse(title=title, source=source, chunks_created=0)

        embeddings = await create_embeddings(pieces)

        await self.repository.delete_by_source(source)

        documents = [
            KnowledgeDocument(
                title=title,
                source=source,
                chunk_index=idx,
                content=piece,
                embedding=embedding,
            )
            for idx, (piece, embedding) in enumerate(zip(pieces, embeddings))
        ]
        await self.repository.create_chunks(documents)

        return KnowledgeIngestResponse(
            title=title,
            source=source,
            chunks_created=len(documents),
        )

    async def search(self, query: str, limit: int = 4) -> list[KnowledgeSearchResult]:
        query_embedding = await create_embedding(query)
        matches = await self.repository.search_similar(query_embedding, limit=limit)
        return [
            KnowledgeSearchResult(
                id=doc.id,
                title=doc.title,
                source=doc.source,
                chunk_index=doc.chunk_index,
                content=doc.content,
                similarity=round(similarity, 4),
            )
            for doc, similarity in matches
        ]

    async def list_sources(self) -> list[KnowledgeSourceSummary]:
        rows = await self.repository.list_sources()
        return [KnowledgeSourceSummary(**row) for row in rows]

    async def delete_source(self, source: str) -> None:
        deleted = await self.repository.delete_by_source(source)
        if deleted == 0:
            raise NotFoundError(f"Knowledge source '{source}' not found")
