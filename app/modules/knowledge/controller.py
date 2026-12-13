from fastapi import APIRouter, Depends, status

from app.modules.auth.dependencies import get_current_user, require_role
from app.modules.auth.models import User
from app.modules.knowledge.dependencies import get_knowledge_service
from app.modules.knowledge.schemas import (
    KnowledgeIngestRequest,
    KnowledgeIngestResponse,
    KnowledgeSearchRequest,
    KnowledgeSearchResult,
    KnowledgeSourceSummary,
)
from app.modules.knowledge.service import KnowledgeService

router = APIRouter(prefix="/knowledge", tags=["Knowledge"])


@router.get("", response_model=list[KnowledgeSourceSummary])
async def list_knowledge_sources(
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
    current_user: User = Depends(get_current_user),
):
    return await knowledge_service.list_sources()


@router.post(
    "/ingest",
    status_code=status.HTTP_201_CREATED,
    response_model=KnowledgeIngestResponse,
)
async def ingest_knowledge_document(
    data: KnowledgeIngestRequest,
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
    current_user: User = Depends(require_role("admin")),
):
    return await knowledge_service.ingest(
        title=data.title,
        source=data.source,
        content=data.content,
    )


@router.post("/search", response_model=list[KnowledgeSearchResult])
async def search_knowledge(
    data: KnowledgeSearchRequest,
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
    current_user: User = Depends(get_current_user),
):
    return await knowledge_service.search(query=data.query, limit=data.limit)


@router.delete("/{source}")
async def delete_knowledge_source(
    source: str,
    knowledge_service: KnowledgeService = Depends(get_knowledge_service),
    current_user: User = Depends(require_role("admin")),
):
    await knowledge_service.delete_source(source)
    return {"message": f"Knowledge source '{source}' deleted successfully"}
