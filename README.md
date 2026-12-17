# HireAI — AI-powered Applicant Tracking System

## Requirements
Python 3.10+, Node.js 18+, PostgreSQL.

## 1. Create database
```sql
CREATE DATABASE hireai;
```

## 2. Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/hireai"
uvicorn app.main:app --reload
```
API docs: http://localhost:8000/docs

## 3. Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## MVP features
- Job creation and listing
- PDF/DOCX/TXT resume parsing
- Basic candidate name/email extraction
- Skill extraction and explainable keyword-overlap matching
- Candidate ranking and hiring status updates
- Pipeline overview
- Interview scheduling
- Basic analytics

## Production notes
This is a starter MVP. The matcher is transparent keyword/skill overlap, not a trained or validated hiring model. Resume name extraction is basic and may need improvement for varied layouts. Add authentication, role-based access, file size/type validation, malware scanning, audit logs, retention/deletion controls, and human review before production. Do not use match scores as the sole basis for hiring decisions.
