from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatMessageInput(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=4000)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    history: list[ChatMessageInput] = Field(default_factory=list, max_length=20)


class ToolCallTrace(BaseModel):
    name: str
    arguments: dict[str, Any]
    result_preview: str | None = None


class ChatResponse(BaseModel):
    reply: str
    tools_used: list[ToolCallTrace] = Field(default_factory=list)
    model: str
