from pydantic import BaseModel, ConfigDict
from datetime import datetime

class JobCreate(BaseModel):
    title: str
    department: str = ""
    description: str
    required_skills: str = ""

class JobOut(JobCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)

class StatusUpdate(BaseModel):
    status: str

class InterviewCreate(BaseModel):
    application_id: int
    scheduled_at: datetime
    interviewer: str = ""
    meeting_link: str = ""
    notes: str = ""

class InterviewOut(InterviewCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)
