from fastapi import FastAPI, APIRouter
from app.core.config import settings


router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health_check():
    return {"status": "ok"}


app = FastAPI(title="SecondServe")

app.include_router(router)