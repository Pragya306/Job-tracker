"""
/applications routes: full CRUD, scoped to the logged-in user.

Every route requires auth (get_current_user) and only touches
applications owned by that user — one user can never see another's data.
"""
from typing import Optional, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc

from app import models, schemas, auth
from app.database import get_db

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("/", response_model=schemas.ApplicationOut, status_code=status.HTTP_201_CREATED)
def create_application(
    app_in: schemas.ApplicationCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    application = models.Application(**app_in.model_dump(), owner_id=current_user.id)
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.get("/", response_model=List[schemas.ApplicationOut])
def list_applications(
    status_filter: Optional[models.ApplicationStatus] = None,
    sort_by: str = "created_at",  # "created_at" or "deadline"
    order: str = "desc",  # "asc" or "desc"
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    query = db.query(models.Application).filter(models.Application.owner_id == current_user.id)

    if status_filter:
        query = query.filter(models.Application.status == status_filter)

    sort_column = getattr(models.Application, sort_by, models.Application.created_at)
    query = query.order_by(asc(sort_column) if order == "asc" else desc(sort_column))

    return query.all()


def _get_owned_application(app_id: int, db: Session, current_user: models.User) -> models.Application:
    application = (
        db.query(models.Application)
        .filter(models.Application.id == app_id, models.Application.owner_id == current_user.id)
        .first()
    )
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    return application


@router.get("/{app_id}", response_model=schemas.ApplicationOut)
def get_application(
    app_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    return _get_owned_application(app_id, db, current_user)


@router.patch("/{app_id}", response_model=schemas.ApplicationOut)
def update_application(
    app_id: int,
    app_update: schemas.ApplicationUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    application = _get_owned_application(app_id, db, current_user)
    for field, value in app_update.model_dump(exclude_unset=True).items():
        setattr(application, field, value)
    db.commit()
    db.refresh(application)
    return application


@router.delete("/{app_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    app_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    application = _get_owned_application(app_id, db, current_user)
    db.delete(application)
    db.commit()
    return None
