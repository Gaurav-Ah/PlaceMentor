from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.models import Job, ScheduleEvent, User


def seed_database():
    db = SessionLocal()
    try:
        demo_student = db.query(User).filter(User.email == "student@placementor.app").first()
        if not demo_student:
            demo_student = User(
                email="student@placementor.app",
                password_hash=hash_password("Student@123"),
                full_name="Aarav Sharma",
                role="student",
                branch="AI & Data Science",
                cgpa=8.45,
                skills=["Python", "React", "SQL", "FastAPI", "Machine Learning"],
                resume_url="",
            )
            db.add(demo_student)
            db.commit()
            db.refresh(demo_student)

        if db.query(Job).count() == 0:
            jobs = [
                Job(
                    title="Software Development Engineer - I",
                    company="Atlassian",
                    location="Bengaluru / Remote",
                    job_type="Full-Time",
                    ctc_lpa=24.0,
                    min_cgpa=7.5,
                    eligible_branches=["Computer Science", "IT", "AI & Data Science"],
                    required_skills=["Python", "Java", "React", "SQL", "REST APIs", "Docker"],
                    description="Build scalable collaboration tools, microservices, and modern React interfaces.",
                    apply_deadline="2027-01-25",
                ),
                Job(
                    title="Backend Engineer (Python / FastAPI)",
                    company="Razorpay",
                    location="Bengaluru",
                    job_type="Full-Time",
                    ctc_lpa=18.5,
                    min_cgpa=7.0,
                    eligible_branches=["Computer Science", "IT", "ENTC"],
                    required_skills=["Python", "FastAPI", "PostgreSQL", "Redis", "System Design"],
                    description="Design high-throughput payment APIs, webhook pipelines, and ledger services.",
                    apply_deadline="2027-01-20",
                ),
                Job(
                    title="Data Science & ML Intern",
                    company="Zepto",
                    location="Mumbai / Hybrid",
                    job_type="Internship",
                    ctc_lpa=9.6,
                    min_cgpa=7.0,
                    eligible_branches=["AI & Data Science", "Computer Science"],
                    required_skills=["Python", "Machine Learning", "SQL", "Pandas", "XGBoost"],
                    description="Work on demand forecasting, ETA prediction, and dynamic pricing models.",
                    apply_deadline="2027-01-18",
                ),
                Job(
                    title="Digital Specialist Engineer",
                    company="Infosys",
                    location="Pune",
                    job_type="Full-Time",
                    ctc_lpa=9.5,
                    min_cgpa=6.5,
                    eligible_branches=["All Branches"],
                    required_skills=["Java", "Python", "React", "SQL", "Cloud"],
                    description="Full-stack enterprise cloud engineering for global banking and retail clients.",
                    apply_deadline="2027-02-05",
                ),
                Job(
                    title="Systems Engineer (Digital)",
                    company="TCS",
                    location="Pune / Mumbai",
                    job_type="Full-Time",
                    ctc_lpa=7.5,
                    min_cgpa=6.0,
                    eligible_branches=["All Branches"],
                    required_skills=["Python", "SQL", "DSA", "Git"],
                    description="Campus placement drive for Digital cadre engineers working on modern web apps.",
                    apply_deadline="2027-02-10",
                ),
            ]
            db.add_all(jobs)
            db.commit()

        if db.query(ScheduleEvent).filter(ScheduleEvent.user_id == demo_student.id).count() == 0:
            events = [
                ScheduleEvent(
                    user_id=demo_student.id,
                    title="Online Coding Assessment",
                    company="Razorpay",
                    event_type="Test",
                    event_date="2027-01-12T10:00",
                    location_or_link="HackerRank Invite",
                    status="Upcoming",
                    notes="2 DSA medium problems + 1 SQL query",
                ),
                ScheduleEvent(
                    user_id=demo_student.id,
                    title="Technical Interview Round 1",
                    company="Zepto",
                    event_type="Interview",
                    event_date="2027-01-15T15:30",
                    location_or_link="Google Meet",
                    status="Upcoming",
                    notes="Review ML projects and Python fundamentals",
                ),
            ]
            db.add_all(events)
            db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
    print("PlaceMentor database seeded successfully.")
