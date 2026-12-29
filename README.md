# PlaceMentor — Campus Placement Intelligence & AI Career Prep

Full-stack SaaS web application built with **React (Vite + Tailwind CSS)** and **FastAPI (Python + SQLAlchemy + PostgreSQL)**, powered by **Google Gemini 2.5 Flash**.

## Features
- **Dashboard:** KPI summary cards, ATS score progression chart, and upcoming interview/test timeline.
- **Placement Drives:** Browse, search, filter, bookmark, and apply to campus/off-campus jobs with application stage tracking (`Applied`, `Shortlisted`, `Interview`, `Offer`, `Rejected`).
- **Schedule:** Full CRUD for online tests, interviews, and deadlines.
- **ATS Resume Checker:** Upload a PDF or paste resume text + Job Description to get an ATS match %, matched/missing keywords, and actionable fixes (saved to PostgreSQL).
- **English/Hinglish Sentiment Coach:** Analyze interview answers in English or Hinglish for tone coaching (saved to PostgreSQL).
- **Security:** JWT access/refresh tokens, bcrypt password hashing, rate limiting on auth/AI routes, CORS, and backend-only `GEMINI_API_KEY` with graceful Demo mode fallback.

## Local Development
### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
Demo student account (auto-seeded): `student@placementor.app` / `Student@123`

### Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

## Deployment
- **Backend on Render:** Connect this repo using [render.yaml](render.yaml) (`rootDir: backend`) and set `DATABASE_URL`, `JWT_SECRET`, `FRONTEND_URL`, and `GEMINI_API_KEY`.
- **Frontend on Vercel:** Import the repo with **Root Directory = `frontend`**, **Build Command = `npm run build`**, **Output Directory = `dist`**, and set `VITE_API_URL` to your Render backend URL.

## Maintainer
- **Gaurav Ahire** — [gauravahire098@gmail.com](mailto:gauravahire098@gmail.com)
