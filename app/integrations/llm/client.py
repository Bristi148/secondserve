from openai import APIConnectionError, APIError, AsyncOpenAI, AuthenticationError, RateLimitError

from app.core.config import settings
from app.core.errors import AppError


def get_llm_client() -> AsyncOpenAI:
    """Create an AsyncOpenAI client configured for the active LLM provider."""
    if not settings.llm_api_key:
        raise AppError(
            503,
            "LLM API key is not configured. Set LLM_API_KEY in your environment or .env file.",
        )
    return AsyncOpenAI(
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
        timeout=30.0,
    )


async def create_chat_completion(messages: list[dict], tools: list[dict] | None = None):
    """Send a chat completion request with optional OpenAI-format tool definitions."""
    client = get_llm_client()
    kwargs: dict = {
        "model": settings.llm_model,
        "messages": messages,
    }
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = "auto"

    try:
        return await client.chat.completions.create(**kwargs)
    except AuthenticationError as exc:
        raise AppError(502, "LLM authentication failed. Check your LLM_API_KEY.") from exc
    except RateLimitError as exc:
        raise AppError(429, "LLM rate limit exceeded. Please try again shortly.") from exc
    except APIConnectionError as exc:
        raise AppError(502, "Unable to reach the LLM provider.") from exc
    except APIError as exc:
        raise AppError(502, f"LLM provider error: {exc.message}") from exc


def get_embedding_client() -> AsyncOpenAI:
    """Create an AsyncOpenAI client for embeddings, falling back to LLM settings."""
    api_key = settings.embedding_api_key or settings.llm_api_key
    base_url = settings.embedding_base_url or settings.llm_base_url
    if not api_key:
        raise AppError(
            503,
            "Embedding API key is not configured. Set LLM_API_KEY or EMBEDDING_API_KEY in .env.",
        )
    return AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=30.0)


async def create_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate vector embeddings for a batch of texts."""
    client = get_embedding_client()
    kwargs: dict = {
        "model": settings.llm_embedding_model,
        "input": texts,
    }
    if settings.llm_embedding_model.startswith(("gemini-embedding", "text-embedding-3")):
        kwargs["dimensions"] = settings.llm_embedding_dimensions
    try:
        response = await client.embeddings.create(**kwargs)
        ordered = sorted(response.data, key=lambda item: item.index)
        return [list(item.embedding) for item in ordered]
    except AuthenticationError as exc:
        raise AppError(502, "LLM authentication failed. Check your LLM_API_KEY.") from exc
    except RateLimitError as exc:
        raise AppError(429, "LLM rate limit exceeded. Please try again shortly.") from exc
    except APIConnectionError as exc:
        raise AppError(502, "Unable to reach the LLM provider.") from exc
    except APIError as exc:
        raise AppError(502, f"Embedding provider error: {exc.message}") from exc


async def create_embedding(text: str) -> list[float]:
    """Generate a vector embedding for a single text."""
    return (await create_embeddings([text]))[0]
