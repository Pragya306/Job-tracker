"""
Smart Job Application Tracker & Resume Analyzer — API entrypoint.

Run with: uvicorn app.main:app --reload
Docs at:  http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import auth_routes, application_routes, match_routes, stats_routes

# Creates tables on startup if they don't exist yet (fine for SQLite/dev;
# a real production app would use Alembic migrations instead).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Job Application Tracker & Resume Analyzer",
    description="Track job applications and score your resume against a job description.",
    version="1.0.0",
)

# Allow the frontend (served separately) to call this API during development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your actual frontend origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(application_routes.router)
app.include_router(match_routes.router)
app.include_router(stats_routes.router)


@app.get("/")
def root():
    return {"message": "Job Tracker API is running. See /docs for interactive API documentation."}
