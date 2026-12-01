
"""
Smart Job Application Tracker & Resume Analyzer
Full Stack Application - FastAPI + HTML/CSS/JavaScript

Run locally:
uvicorn app.main:app --reload

Frontend:
http://127.0.0.1:8000/

API Documentation:
http://127.0.0.1:8000/docs
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app.routers import (
    auth_routes,
    application_routes,
    match_routes,
    stats_routes,
)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Smart Job Application Tracker & Resume Analyzer",
    description=(
        "A full-stack application to track job applications "
        "and analyze resumes against job descriptions."
    ),
    version="1.0.0",
)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# API ROUTERS
# --------------------------------------------------

app.include_router(auth_routes.router)
app.include_router(application_routes.router)
app.include_router(match_routes.router)
app.include_router(stats_routes.router)


# --------------------------------------------------
# FRONTEND CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

FRONTEND_DIR = BASE_DIR / "frontend"


# Check whether frontend directory exists
if not FRONTEND_DIR.exists():
    raise RuntimeError(
        f"Frontend directory not found: {FRONTEND_DIR}"
    )


# --------------------------------------------------
# HEALTH CHECK ENDPOINT
# --------------------------------------------------

@app.get("/health", tags=["health"])
def health_check():
    return {
        "status": "healthy",
        "message": "Smart Job Application Tracker is running"
    }


# --------------------------------------------------
# SERVE FRONTEND
# --------------------------------------------------

# Keep this mount at the END so API routes remain accessible.
# It serves frontend/index.html at the root URL.

app.mount(
    "/",
    StaticFiles(
        directory=str(FRONTEND_DIR),
        html=True
    ),
    name="frontend"
)
