"""FastAPI application entrypoint for AIPT-RF (loopback-only local research API)."""

from __future__ import annotations

from contextlib import asynccontextmanager
import os
import shutil
from pathlib import Path

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from backend.db import get_engine, init_db
from backend.routes import experiments, ground_truth, lab, manual, models, observations, reviews, runs


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="AIPT-RF Research API",
    version="0.1.0",
    description="Local-only API for AIPT-RF evidence import, runs, blinded review, and evaluation.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(observations.router)
app.include_router(experiments.router)
app.include_router(models.router)
app.include_router(runs.router)
app.include_router(reviews.router)
app.include_router(ground_truth.router)
app.include_router(lab.router)
app.include_router(manual.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "aipt-rf"}


@app.get("/health/dependencies")
def health_dependencies() -> dict[str, object]:
    """Honest dependency readiness check (never false-green)."""
    db_status = "ok"
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:
        db_status = f"error: {exc}"

    disk = shutil.disk_usage(".")
    free_gb = round(disk.free / (1024 ** 3), 2)

    ollama_url = os.environ.get("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    ollama_status = "offline"
    try:
        with httpx.Client(timeout=2.0) as client:
            r = client.get(f"{ollama_url}/api/tags")
            ollama_status = "ok" if r.status_code == 200 else f"http_{r.status_code}"
    except Exception:
        ollama_status = "offline"

    artifacts_dir = Path("artifacts")
    return {
        "database": db_status,
        "disk_free_gb": free_gb,
        "ollama": ollama_status,
        "forest_artifact_present": (artifacts_dir / "run_forest" / "manifest.json").exists(),
        "neural_artifact_present": (artifacts_dir / "run_neural" / "manifest.json").exists(),
        "rag_index_present": (artifacts_dir / "rag_index" / "corpus_manifest.json").exists(),
    }
