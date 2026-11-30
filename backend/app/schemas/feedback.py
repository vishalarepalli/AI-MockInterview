from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class FeedbackOut(BaseModel):
    id: str
    technical_score: float
    communication_score: float
    relevance_score: float
    completeness_score: float
    problem_solving_score: float
    overall_score: float
    strengths: List[str]
    weaknesses: List[str]
    missing_concepts: List[str]
    sample_answer: Optional[str] = None
    follow_up_prompt: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class PerformanceReportOut(BaseModel):
    id: str
    interview_id: str
    user_id: str
    technical_avg: float
    communication_avg: float
    relevance_avg: float
    completeness_avg: float
    problem_solving_avg: float
    final_score: float
    executive_summary: str
    key_strengths: List[str]
    key_weaknesses: List[str]
    recommended_topics: List[str]
    created_at: datetime

    class Config:
        from_attributes = True
