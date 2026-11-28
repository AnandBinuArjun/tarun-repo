"""FastAPI application entrypoint for AIPT-RF (loopback-only local research API)."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.db import init_db
from backend.routes import experiments, ground_truth, observations, reviews, runs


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
app.include_router(runs.router)
app.include_router(reviews.router)
app.include_router(ground_truth.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "aipt-rf"}
