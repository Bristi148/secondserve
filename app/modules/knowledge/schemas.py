from pydantic import BaseModel, Field


class KnowledgeIngestRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    source: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)


class KnowledgeIngestResponse(BaseModel):
    title: str
    source: str
    chunks_created: int


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    limit: int = Field(default=4, ge=1, le=20)


class KnowledgeSearchResult(BaseModel):
    id: int
    title: str
    source: str
    chunk_index: int
    content: str
    similarity: float


class KnowledgeSourceSummary(BaseModel):
    source: str
    title: str
    chunk_count: int
