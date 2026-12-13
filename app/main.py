

from fastapi import FastAPI, APIRouter
from fastapi.staticfiles import StaticFiles

from app.core.errors import register_error_handlers
from app.modules.auth.controller import router as auth_router
from app.modules.chat.controller import router as chat_router
from app.modules.donations.controller import router as donations_router
from app.modules.knowledge.controller import router as knowledge_router


router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health_check():
    return {"status": "ok"}


router.include_router(auth_router)
router.include_router(donations_router)
router.include_router(chat_router)
router.include_router(knowledge_router)

app = FastAPI(title="SecondServe")

register_error_handlers(app)

app.mount(
    "/app",
    StaticFiles(directory="frontend", html=True),
    name="frontend"
)

app.include_router(router)