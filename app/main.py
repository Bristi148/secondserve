

from fastapi import FastAPI, APIRouter

from app.core.errors import register_error_handlers
from app.modules.auth.controller import router as auth_router


router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health_check():
    return {"status": "ok"}


router.include_router(auth_router)

app = FastAPI(title="SecondServe")

register_error_handlers(app)

app.include_router(router)
