import asyncio
import sys
from pathlib import Path

# Allow running both `python -m scripts.ingest` and `python scripts/ingest.py`
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.core.database import SessionLocal
from app.modules.knowledge.service import KnowledgeService

KNOWLEDGE_DIR = ROOT_DIR / "docs" / "knowledge"


def extract_title(content: str, fallback: str) -> str:
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return fallback.replace("-", " ").replace("_", " ").title()


async def main() -> None:
    if not KNOWLEDGE_DIR.exists():
        print(f"Knowledge directory not found: {KNOWLEDGE_DIR}")
        return

    files = sorted(
        p for p in KNOWLEDGE_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".md", ".txt"}
    )
    if not files:
        print("No .md or .txt knowledge files found in docs/knowledge.")
        return

    async with SessionLocal() as session:
        service = KnowledgeService(session)
        total_chunks = 0
        for file_path in files:
            text = file_path.read_text(encoding="utf-8")
            title = extract_title(text, file_path.stem)
            result = await service.ingest(
                title=title,
                source=file_path.name,
                content=text,
            )
            total_chunks += result.chunks_created
            print(f"Ingested {file_path.name} ({result.chunks_created} chunks)")

    print(f"Knowledge ingestion complete! Total chunks stored: {total_chunks}")


if __name__ == "__main__":
    asyncio.run(main())
