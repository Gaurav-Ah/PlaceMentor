from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.models import Job, JobApplication, User
from app.schemas.schemas import ApplicationStatusUpdate, JobCreate

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


@router.get("")
def list_jobs(
    search: Optional[str] = Query(default=None),
    job_type: Optional[str] = Query(default=None),
    min_ctc: Optional[float] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Job)
    if job_type:
        query = query.filter(Job.job_type == job_type)
    if min_ctc is not None:
        query = query.filter(Job.ctc_lpa >= min_ctc)

    jobs = query.order_by(Job.created_at.desc()).all()
    if search:
        term = search.lower()
        jobs = [
            j
            for j in jobs
            if term in j.title.lower()
            or term in j.company.lower()
            or any(term in s.lower() for s in (j.required_skills or []))
        ]

    user_apps = {
        app.job_id: app
        for app in db.query(JobApplication).filter(JobApplication.user_id == current_user.id).all()
    }
    user_skills = {s.lower() for s in (current_user.skills or [])}

    results = []
    for job in jobs:
        req_skills = {s.lower() for s in (job.required_skills or [])}
        overlap = len(user_skills & req_skills)
        match_pct = int(round((overlap / len(req_skills)) * 100)) if req_skills else 75
        app = user_apps.get(job.id)
        results.append(
            {
                "id": job.id,
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "job_type": job.job_type,
                "ctc_lpa": job.ctc_lpa,
                "min_cgpa": job.min_cgpa,
                "eligible_branches": job.eligible_branches or [],
                "required_skills": job.required_skills or [],
                "description": job.description,
                "apply_deadline": job.apply_deadline,
                "match_percent": max(40, min(98, match_pct)) if user_skills else 75,
                "bookmarked": bool(app.bookmarked) if app else False,
                "application_status": app.status if (app and app.status != "Saved") else None,
                "application_id": app.id if app else None,
            }
        )
    return {"jobs": results}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_job(
    payload: JobCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = Job(**payload.model_dump(), posted_by_id=current_user.id)
    db.add(job)
    db.commit()
    db.refresh(job)
    return {"message": "Placement drive created", "job_id": job.id}


@router.post("/{job_id}/bookmark")
def toggle_bookmark(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    app = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id, JobApplication.job_id == job_id)
        .first()
    )
    if not app:
        app = JobApplication(user_id=current_user.id, job_id=job_id, status="Saved", bookmarked=True)
        db.add(app)
    else:
        app.bookmarked = not app.bookmarked
    db.commit()
    return {"bookmarked": app.bookmarked}


@router.post("/{job_id}/apply")
def apply_to_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    app = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id, JobApplication.job_id == job_id)
        .first()
    )
    if not app:
        app = JobApplication(user_id=current_user.id, job_id=job_id, status="Applied", bookmarked=True)
        db.add(app)
    else:
        if app.status == "Saved":
            app.status = "Applied"
    db.commit()
    db.refresh(app)
    return {"message": "Application submitted", "application_id": app.id, "status": app.status}


@router.get("/applications")
def list_applications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    apps = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id, JobApplication.status != "Saved")
        .order_by(JobApplication.updated_at.desc())
        .all()
    )
    return {
        "applications": [
            {
                "id": a.id,
                "job_id": a.job_id,
                "title": a.job.title,
                "company": a.job.company,
                "ctc_lpa": a.job.ctc_lpa,
                "status": a.status,
                "notes": a.notes,
                "updated_at": a.updated_at,
            }
            for a in apps
        ]
    }


@router.put("/applications/{application_id}/status")
def update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app = (
        db.query(JobApplication)
        .filter(JobApplication.id == application_id, JobApplication.user_id == current_user.id)
        .first()
    )
    if not app:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    app.status = payload.status
    if payload.notes is not None:
        app.notes = payload.notes
    db.commit()
    return {"message": "Status updated", "status": app.status}
