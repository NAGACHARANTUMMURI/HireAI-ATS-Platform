from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import desc
from .database import Base, engine, get_db
from . import models, schemas
from .services.resume_parser import extract_text, extract_email, extract_name
from .services.matcher import extract_skills, calculate_match

Base.metadata.create_all(bind=engine)
app = FastAPI(title="HireAI ATS API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"message": "HireAI ATS API is running"}

@app.post("/api/jobs", response_model=schemas.JobOut)
def create_job(payload: schemas.JobCreate, db: Session = Depends(get_db)):
    job = models.Job(**payload.model_dump())
    db.add(job); db.commit(); db.refresh(job)
    return job

@app.get("/api/jobs", response_model=list[schemas.JobOut])
def list_jobs(db: Session = Depends(get_db)):
    return db.query(models.Job).order_by(desc(models.Job.id)).all()

@app.post("/api/jobs/{job_id}/resumes")
async def upload_resume(job_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    job = db.query(models.Job).filter(models.Job.id == job_id).first()
    if not job: raise HTTPException(404, "Job not found")
    try:
        content = await file.read()
        text = extract_text(file.filename or "", content)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    if not text.strip(): raise HTTPException(400, "No readable text found in resume")
    candidate = models.Candidate(name=extract_name(text), email=extract_email(text), resume_text=text, skills=", ".join(extract_skills(text)))
    db.add(candidate); db.flush()
    score, matched, missing = calculate_match(text, job.description, job.required_skills)
    application = models.Application(candidate_id=candidate.id, job_id=job.id, match_score=score, matched_skills=", ".join(matched), missing_skills=", ".join(missing))
    db.add(application); db.commit()
    return {"candidate_id": candidate.id, "application_id": application.id, "name": candidate.name, "email": candidate.email, "skills": candidate.skills, "match_score": score, "matched_skills": matched, "missing_skills": missing, "status": application.status}

@app.get("/api/applications")
def list_applications(job_id: int | None = None, db: Session = Depends(get_db)):
    q = db.query(models.Application, models.Candidate, models.Job).join(models.Candidate, models.Application.candidate_id == models.Candidate.id).join(models.Job, models.Application.job_id == models.Job.id)
    if job_id: q = q.filter(models.Application.job_id == job_id)
    return [{"id":a.id,"candidate_id":c.id,"candidate_name":c.name,"email":c.email,"job_id":j.id,"job_title":j.title,"match_score":a.match_score,"matched_skills":a.matched_skills,"missing_skills":a.missing_skills,"status":a.status} for a,c,j in q.order_by(desc(models.Application.match_score)).all()]

@app.patch("/api/applications/{application_id}/status")
def update_status(application_id: int, payload: schemas.StatusUpdate, db: Session = Depends(get_db)):
    allowed = {"Applied","Screening","Shortlisted","Interview","Hired","Rejected"}
    if payload.status not in allowed: raise HTTPException(400, "Invalid application status")
    item = db.query(models.Application).filter(models.Application.id == application_id).first()
    if not item: raise HTTPException(404, "Application not found")
    item.status = payload.status; db.commit()
    return {"id":item.id,"status":item.status}

@app.post("/api/interviews", response_model=schemas.InterviewOut)
def schedule_interview(payload: schemas.InterviewCreate, db: Session = Depends(get_db)):
    application = db.query(models.Application).filter(models.Application.id == payload.application_id).first()
    if not application: raise HTTPException(404, "Application not found")
    item = models.Interview(**payload.model_dump()); application.status = "Interview"
    db.add(item); db.commit(); db.refresh(item)
    return item

@app.get("/api/interviews", response_model=list[schemas.InterviewOut])
def list_interviews(db: Session = Depends(get_db)):
    return db.query(models.Interview).order_by(models.Interview.scheduled_at).all()

@app.get("/api/analytics")
def analytics(db: Session = Depends(get_db)):
    apps = db.query(models.Application).all()
    pipeline = {}
    for a in apps: pipeline[a.status] = pipeline.get(a.status, 0) + 1
    return {"total_jobs":db.query(models.Job).count(),"total_candidates":db.query(models.Candidate).count(),"total_applications":len(apps),"pipeline":pipeline,"average_match_score":round(sum(a.match_score for a in apps)/len(apps),1) if apps else 0}
