import logging
from contextlib import asynccontextmanager
from pathlib import Path

import chromadb
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.chat import router as chat_router
from app.api.mock_erp import router as erp_router
from app.config import get_settings
from app.logging.logger import setup_logging

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
logger = logging.getLogger(__name__)

setup_logging()


def _validate_startup() -> None:
    """Check prerequisites and log warnings/errors."""
    settings = get_settings()
    if not settings.openai_api_key:
        logger.error("OPENAI_API_KEY is not set. Chat functionality will not work.")
    else:
        logger.info("OPENAI_API_KEY configured.")

    try:
        client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        client.get_collection("policy_docs")
        logger.info("ChromaDB collection 'policy_docs' found.")
    except Exception:
        logger.warning(
            "ChromaDB collection 'policy_docs' not found. "
            "Run 'pipenv run python scripts/ingest.py' to populate it."
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    _validate_startup()
    yield


app = FastAPI(title="Ops Policy & Procurement Copilot", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(erp_router)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/")
async def root():
    return FileResponse(str(STATIC_DIR / "index.html"))
