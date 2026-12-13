from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.knowledge.models import KnowledgeDocument


class KnowledgeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def delete_by_source(self, source: str) -> int:
        result = await self.session.execute(
            delete(KnowledgeDocument).where(KnowledgeDocument.source == source)
        )
        await self.session.commit()
        return result.rowcount or 0

    async def create_chunks(self, chunks: list[KnowledgeDocument]) -> list[KnowledgeDocument]:
        self.session.add_all(chunks)
        await self.session.commit()
        return chunks

    async def list_sources(self) -> list[dict]:
        query = (
            select(
                KnowledgeDocument.source,
                func.min(KnowledgeDocument.title).label("title"),
                func.count(KnowledgeDocument.id).label("chunk_count"),
            )
            .group_by(KnowledgeDocument.source)
            .order_by(KnowledgeDocument.source)
        )
        result = await self.session.execute(query)
        return [
            {
                "source": row.source,
                "title": row.title,
                "chunk_count": row.chunk_count,
            }
            for row in result.all()
        ]

    async def search_similar(
        self,
        query_embedding: list[float],
        limit: int = 4,
    ) -> list[tuple[KnowledgeDocument, float]]:
        distance_expr = KnowledgeDocument.embedding.cosine_distance(query_embedding)
        query = (
            select(KnowledgeDocument, distance_expr.label("distance"))
            .order_by(distance_expr)
            .limit(limit)
        )
        result = await self.session.execute(query)
        rows = result.all()
        return [(doc, max(0.0, 1.0 - float(distance))) for doc, distance in rows]
