"""
/stats routes: aggregate data for the dashboard.

All queries are scoped to the current user, same as /applications.
"""
from collections import defaultdict
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, auth
from app.database import get_db

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/summary")
def get_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    """High-level counts: total applications, breakdown by status, response rate."""
    applications = (
        db.query(models.Application)
        .filter(models.Application.owner_id == current_user.id)
        .all()
    )

    total = len(applications)
    status_counts = defaultdict(int)
    for app_ in applications:
        status_counts[app_.status.value] += 1

    # "Response rate" = fraction of applications that moved past just "applied"
    # (i.e. got an interview, offer, or rejection response) rather than sitting idle.
    responded = total - status_counts.get("applied", 0)
    response_rate = round((responded / total) * 100, 1) if total > 0 else 0.0

    avg_match_scores = [a.match_score for a in applications if a.match_score is not None]
    avg_match_score = round(sum(avg_match_scores) / len(avg_match_scores), 1) if avg_match_scores else None

    return {
        "total_applications": total,
        "status_breakdown": dict(status_counts),
        "response_rate_percent": response_rate,
        "average_match_score": avg_match_score,
    }


@router.get("/timeline")
def get_timeline(
    weeks: int = 8,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    """Applications submitted per week, for the last N weeks — powers a trend chart."""
    applications = (
        db.query(models.Application)
        .filter(models.Application.owner_id == current_user.id)
        .all()
    )

    now = datetime.utcnow()
    week_buckets = defaultdict(int)

    for app_ in applications:
        if app_.created_at is None:
            continue
        weeks_ago = (now - app_.created_at).days // 7
        if 0 <= weeks_ago < weeks:
            week_start = (now - timedelta(days=weeks_ago * 7)).strftime("%Y-%m-%d")
            week_buckets[weeks_ago] += 1

    # Build an ordered list from oldest to newest, filling gaps with 0.
    timeline = []
    for i in range(weeks - 1, -1, -1):
        label_date = now - timedelta(days=i * 7)
        timeline.append({
            "week_label": label_date.strftime("%b %d"),
            "count": week_buckets.get(i, 0),
        })

    return {"weeks": timeline}
