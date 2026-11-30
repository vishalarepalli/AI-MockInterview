from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from app.schemas.question import QuestionOut
from app.schemas.feedback import PerformanceReportOut

class InterviewCreate(BaseModel):
    job_role: str = Field(..., example="Full Stack Developer")
    interview_type: str = Field("Technical", example="Technical") # Technical, HR, Behavioral
    difficulty: str = Field("Intermediate", example="Intermediate") # Beginner, Intermediate, Advanced
    mode: str = Field("Text", example="Text") # Text, Voice
    total_questions: int = Field(5, ge=1, le=20, example=5)

class InterviewOut(BaseModel):
    id: str
    user_id: str
    job_role: str
    interview_type: str
    difficulty: str
    mode: str
    total_questions: int
    current_question_index: int
    status: str
    overall_score: Optional[float] = None
    summary: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class InterviewDetailOut(InterviewOut):
    questions: List[QuestionOut] = []
    performance_report: Optional[PerformanceReportOut] = None

    class Config:
        from_attributes = True
