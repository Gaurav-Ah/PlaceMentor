from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(120), nullable=False)
    role = Column(String(32), default="student", nullable=False)  # student | recruiter
    branch = Column(String(80), default="Computer Science")
    cgpa = Column(Float, default=8.0)
    skills = Column(JSON, default=list)
    resume_url = Column(String(500), default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    applications = relationship("JobApplication", back_populates="user", cascade="all, delete-orphan")
    schedule_events = relationship("ScheduleEvent", back_populates="user", cascade="all, delete-orphan")
    ats_scans = relationship("AtsScan", back_populates="user", cascade="all, delete-orphan")
    sentiment_analyses = relationship("SentimentAnalysis", back_populates="user", cascade="all, delete-orphan")


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    company = Column(String(120), nullable=False)
    location = Column(String(120), default="Remote / India")
    job_type = Column(String(50), default="Full-Time")  # Full-Time | Internship
    ctc_lpa = Column(Float, default=8.0)
    min_cgpa = Column(Float, default=6.5)
    eligible_branches = Column(JSON, default=list)
    required_skills = Column(JSON, default=list)
    description = Column(Text, nullable=False)
    apply_deadline = Column(String(40), default="")
    posted_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    applications = relationship("JobApplication", back_populates="job", cascade="all, delete-orphan")


class JobApplication(Base):
    __tablename__ = "job_applications"
    __table_args__ = (UniqueConstraint("user_id", "job_id", name="uq_user_job"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    status = Column(String(40), default="Saved", nullable=False)  # Saved | Applied | Shortlisted | Interview | Offer | Rejected
    bookmarked = Column(Boolean, default=False, nullable=False)
    notes = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    user = relationship("User", back_populates="applications")
    job = relationship("Job", back_populates="applications")


class ScheduleEvent(Base):
    __tablename__ = "schedule_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(160), nullable=False)
    company = Column(String(120), default="")
    event_type = Column(String(40), default="Interview")  # Test | Interview | Deadline | Prep
    event_date = Column(String(64), nullable=False)
    location_or_link = Column(String(255), default="")
    status = Column(String(40), default="Upcoming")  # Upcoming | Completed | Cancelled
    notes = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="schedule_events")


class AtsScan(Base):
    __tablename__ = "ats_scans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    job_title = Column(String(160), default="Target Role")
    ats_score = Column(Integer, nullable=False)
    matched_keywords = Column(JSON, default=list)
    missing_keywords = Column(JSON, default=list)
    suggestions = Column(JSON, default=list)
    summary = Column(Text, default="")
    provider = Column(String(32), default="demo")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="ats_scans")


class SentimentAnalysis(Base):
    __tablename__ = "sentiment_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    input_text = Column(Text, nullable=False)
    language = Column(String(40), default="English")
    sentiment = Column(String(32), nullable=False)  # Positive | Neutral | Negative
    confidence = Column(Integer, default=80)
    tone_coaching = Column(Text, default="")
    key_phrases = Column(JSON, default=list)
    provider = Column(String(32), default="demo")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    user = relationship("User", back_populates="sentiment_analyses")
