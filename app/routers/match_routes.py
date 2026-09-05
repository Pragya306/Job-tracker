"""
/match routes: the NLP-flavored differentiator feature.

Two ways in: paste text directly (/match/), or upload a PDF resume (/match/upload).
Both share the same underlying TF-IDF matching logic.
"""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from app import models, schemas, auth, matcher
from app.database import get_db

router = APIRouter(prefix="/match", tags=["match"])


def _attach_score_to_application(
    application_id: Optional[int], score: float, db: Session, current_user: models.User
):
    if application_id is None:
        return
    application = (
        db.query(models.Application)
        .filter(
            models.Application.id == application_id,
            models.Application.owner_id == current_user.id,
        )
        .first()
    )
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    application.match_score = score
    db.commit()


@router.post("/", response_model=schemas.MatchResponse)
def match_resume_to_job(
    request: schemas.MatchRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    """Match using pasted resume text (original text-based flow)."""
    score, missing_keywords = matcher.compute_match(
        request.resume_text, request.job_description
    )
    _attach_score_to_application(request.application_id, score, db, current_user)
    return schemas.MatchResponse(match_score=score, missing_keywords=missing_keywords)


@router.post("/upload", response_model=schemas.MatchResponse)
def match_resume_file_to_job(
    job_description: str = Form(...),
    resume_file: UploadFile = File(...),
    application_id: Optional[int] = Form(None),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    """Match using an uploaded PDF resume file instead of pasted text."""
    if resume_file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_bytes = resume_file.file.read()
    try:
        resume_text = matcher.extract_text_from_pdf(file_bytes)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read the PDF file")

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No extractable text found in the PDF (it may be a scanned image)",
        )

    score, missing_keywords = matcher.compute_match(resume_text, job_description)
    _attach_score_to_application(application_id, score, db, current_user)
    return schemas.MatchResponse(match_score=score, missing_keywords=missing_keywords)
