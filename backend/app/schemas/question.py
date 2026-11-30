from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schemas.feedback import FeedbackOut

class AnswerSubmit(BaseModel):
    answer_text: str
    audio_duration_seconds: Optional[float] = None

class AnswerOut(BaseModel):
    id: str
    question_id: str
    interview_id: str
    answer_text: str
    audio_duration_seconds: Optional[float] = None
    submitted_at: datetime
    feedback: Optional[FeedbackOut] = None

    class Config:
        from_attributes = True

class QuestionOut(BaseModel):
    id: str
    interview_id: str
    question_text: str
    category: str
    difficulty: str
    sequence_order: int
    created_at: datetime
    answer: Optional[AnswerOut] = None

    class Config:
        from_attributes = True
