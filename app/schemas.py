"""
Pydantic schemas — define what API requests/responses look like,
separate from the DB models (good practice: never expose DB models directly).
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, ConfigDict

from app.models import ApplicationStatus


# ---------- User ----------

class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Application ----------

class ApplicationCreate(BaseModel):
    company: str
    role: str
    status: ApplicationStatus = ApplicationStatus.APPLIED
    deadline: Optional[datetime] = None
    notes: Optional[str] = None


class ApplicationUpdate(BaseModel):
    company: Optional[str] = None
    role: Optional[str] = None
    status: Optional[ApplicationStatus] = None
    deadline: Optional[datetime] = None
    notes: Optional[str] = None


class ApplicationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company: str
    role: str
    status: ApplicationStatus
    deadline: Optional[datetime]
    notes: Optional[str]
    match_score: Optional[float]
    created_at: datetime


# ---------- Resume matcher ----------

class MatchRequest(BaseModel):
    resume_text: str
    job_description: str
    application_id: Optional[int] = None  # optionally attach score to an application


class MatchResponse(BaseModel):
    match_score: float
    missing_keywords: list[str]
