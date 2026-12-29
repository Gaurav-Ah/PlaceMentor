import os
os.environ["DATABASE_URL"] = "sqlite:///./test_placementor.db"
os.environ["ENV"] = "test"

from fastapi.testclient import TestClient
from app.main import app


def test_full_api_flow():
    with TestClient(app) as client:
        # 1. Health check
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"

        # 2. Register & login
        reg = client.post(
            "/api/auth/register",
            json={
                "email": "testuser@placementor.app",
                "password": "Password123!",
                "full_name": "Test Student",
                "role": "student",
                "branch": "Computer Science",
                "cgpa": 8.7,
            },
        )
        assert reg.status_code in (201, 409)

        login = client.post(
            "/api/auth/login",
            json={"email": "testuser@placementor.app", "password": "Password123!"},
        )
        assert login.status_code == 200
        tokens = login.json()
        headers = {"Authorization": f"Bearer {tokens['access_token']}"}

        # Refresh
        ref = client.post("/api/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
        assert ref.status_code == 200
        assert "access_token" in ref.json()

        # 3. Profile update
        me = client.put("/api/auth/me", json={"skills": ["Python", "React", "SQL"]}, headers=headers)
        assert me.status_code == 200
        assert "Python" in me.json()["skills"]

        # 4. Jobs browse, bookmark, apply
        jobs_res = client.get("/api/jobs", headers=headers)
        assert jobs_res.status_code == 200
        jobs = jobs_res.json()["jobs"]
        assert len(jobs) >= 1
        job_id = jobs[0]["id"]

        bm = client.post(f"/api/jobs/{job_id}/bookmark", headers=headers)
        assert bm.status_code == 200

        apply_res = client.post(f"/api/jobs/{job_id}/apply", headers=headers)
        assert apply_res.status_code == 200
        app_id = apply_res.json()["application_id"]

        upd = client.put(f"/api/jobs/applications/{app_id}/status", json={"status": "Shortlisted"}, headers=headers)
        assert upd.status_code == 200

        # 5. Schedule CRUD
        ev = client.post(
            "/api/schedule",
            json={
                "title": "System Design Round",
                "company": "Atlassian",
                "event_type": "Interview",
                "event_date": "2027-01-20T14:00",
                "location_or_link": "Zoom",
            },
            headers=headers,
        )
        assert ev.status_code == 201
        ev_id = ev.json()["event"]["id"]

        assert client.get("/api/schedule", headers=headers).status_code == 200
        assert client.delete(f"/api/schedule/{ev_id}", headers=headers).status_code == 200

        # 6. ATS & Sentiment (Demo fallback mode)
        ats = client.post(
            "/api/ai/ats",
            data={
                "job_title": "Backend Engineer",
                "job_description": "Looking for Python FastAPI PostgreSQL Docker and REST APIs engineer.",
                "resume_text": "Built scalable Python FastAPI microservices with PostgreSQL and Docker.",
            },
            headers=headers,
        )
        assert ats.status_code == 200
        assert ats.json()["scan"]["ats_score"] >= 20
        assert len(client.get("/api/ai/ats/history", headers=headers).json()["scans"]) >= 1

        sent = client.post(
            "/api/ai/sentiment",
            json={"text": "Interview achha gaya yaar, I felt very confident about my Python project!"},
            headers=headers,
        )
        assert sent.status_code == 200
        assert sent.json()["analysis"]["language"] in ("Hinglish", "English")
        assert len(client.get("/api/ai/sentiment/history", headers=headers).json()["analyses"]) >= 1
