from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field

EmailField = str


class UserRegister(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=6, max_length=128)
    full_name: str = Field(min_length=2, max_length=120)
    role: Literal["student", "recruiter"] = "student"
    branch: str = "Computer Science"
    cgpa: float = Field(default=8.0, ge=0.0, le=10.0)


class UserLogin(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    branch: Optional[str] = Field(default=None, max_length=80)
    cgpa: Optional[float] = Field(default=None, ge=0.0, le=10.0)
    skills: Optional[list[str]] = None
    resume_url: Optional[str] = Field(default=None, max_length=500)


class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    branch: str
    cgpa: float
    skills: list[str]
    resume_url: str
    created_at: datetime

    model_config = {"from_attributes": True}


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    company: str = Field(min_length=2, max_length=120)
    location: str = "Remote / India"
    job_type: Literal["Full-Time", "Internship"] = "Full-Time"
    ctc_lpa: float = Field(default=8.0, ge=0.0)
    min_cgpa: float = Field(default=6.0, ge=0.0, le=10.0)
    eligible_branches: list[str] = Field(default_factory=list)
    required_skills: list[str] = Field(default_factory=list)
    description: str = Field(min_length=10)
    apply_deadline: str = ""


class ApplicationStatusUpdate(BaseModel):
    status: Literal["Applied", "Shortlisted", "Interview", "Offer", "Rejected"]
    notes: Optional[str] = None


class ScheduleCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    company: str = ""
    event_type: Literal["Test", "Interview", "Deadline", "Prep"] = "Interview"
    event_date: str = Field(min_length=4, max_length=64)
    location_or_link: str = ""
    notes: str = ""


class ScheduleUpdate(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    event_type: Optional[Literal["Test", "Interview", "Deadline", "Prep"]] = None
    event_date: Optional[str] = None
    location_or_link: Optional[str] = None
    status: Optional[Literal["Upcoming", "Completed", "Cancelled"]] = None
    notes: Optional[str] = None


class SentimentRequest(BaseModel):
    text: str = Field(min_length=3, max_length=4000)
