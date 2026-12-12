
from fastapi import FastAPI, APIRouter

from app.core.config import settings
from app.core.errors import register_error_handlers


router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health_check():
    return {"status": "ok"}


app = FastAPI(title="SecondServe")

register_error_handlers(app)

app.include_router(router)
