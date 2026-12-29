import io
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, rate_limit
from app.models.models import AtsScan, SentimentAnalysis, User
from app.schemas.schemas import SentimentRequest
from app.services.gemini_service import analyze_ats, analyze_sentiment

router = APIRouter(prefix="/api/ai", tags=["AI"])


@router.post("/ats", dependencies=[Depends(rate_limit("ai", 15, 60))])
async def run_ats_check(
    job_description: str = Form(...),
    job_title: str = Form(default="Target Role"),
    resume_text: Optional[str] = Form(default=None),
    resume_file: Optional[UploadFile] = File(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    extracted_text = (resume_text or "").strip()

    if resume_file is not None:
        if not resume_file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only PDF files are supported")
        raw_bytes = await resume_file.read()
        if len(raw_bytes) > 5 * 1024 * 1024:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="PDF must be under 5 MB")
        if PdfReader is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="PDF parser unavailable; please paste resume text instead.",
            )
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            extracted_text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except Exception:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not parse PDF text")

    if len(extracted_text) < 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide resume text (at least 20 characters) or upload a readable PDF.",
        )

    if len(job_description.strip()) < 20:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide a job description (at least 20 characters).",
        )

    result = await analyze_ats(extracted_text, job_description.strip(), job_title.strip())

    scan = AtsScan(
        user_id=current_user.id,
        job_title=job_title.strip()[:160],
        ats_score=result["ats_score"],
        matched_keywords=result["matched_keywords"],
        missing_keywords=result["missing_keywords"],
        suggestions=result["suggestions"],
        summary=result["summary"],
        provider=result["provider"],
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)

    return {"scan": scan}


@router.get("/ats/history")
def get_ats_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scans = (
        db.query(AtsScan)
        .filter(AtsScan.user_id == current_user.id)
        .order_by(AtsScan.created_at.desc())
        .limit(20)
        .all()
    )
    return {"scans": scans}


@router.post("/sentiment", dependencies=[Depends(rate_limit("ai", 20, 60))])
async def run_sentiment(
    payload: SentimentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = await analyze_sentiment(payload.text.strip())

    record = SentimentAnalysis(
        user_id=current_user.id,
        input_text=payload.text.strip(),
        language=result["language"],
        sentiment=result["sentiment"],
        confidence=result["confidence"],
        tone_coaching=result["tone_coaching"],
        key_phrases=result["key_phrases"],
        provider=result["provider"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {"analysis": record}


@router.get("/sentiment/history")
def get_sentiment_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items = (
        db.query(SentimentAnalysis)
        .filter(SentimentAnalysis.user_id == current_user.id)
        .order_by(SentimentAnalysis.created_at.desc())
        .limit(20)
        .all()
    )
    return {"analyses": items}
