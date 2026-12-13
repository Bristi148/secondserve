from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.modules.knowledge.service import KnowledgeService


def get_knowledge_service(
    session: AsyncSession = Depends(get_db),
) -> KnowledgeService:
    return KnowledgeService(session)
