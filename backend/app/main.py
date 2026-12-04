from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import Base, engine
from app.models import Analysis, Project  # noqa: F401 (registers tables)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Illuminati Code Reviewer",
    version="0.1.0",
    description=(
        "Platform to run Pre-Development and Pre-Deployment analyses on GitHub repos, "
        "branch-wise or per-PR."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN, "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok", "llm_provider": settings.LLM_PROVIDER}


app.include_router(api_router)
