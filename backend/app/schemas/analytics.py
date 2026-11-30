from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class WeeklyScoreItem(BaseModel):
    day: str
    date: str
    score: float
    interviews_count: int

class SkillScoreItem(BaseModel):
    skill: str
    score: float
    fullMark: float = 100

class DashboardAnalyticsOut(BaseModel):
    total_interviews: int
    completed_interviews: int
    average_score: float
    weekly_scores: List[WeeklyScoreItem]
    skill_breakdown: List[SkillScoreItem]
    strongest_skills: List[str]
    weakest_skills: List[str]
    recommended_topics: List[str]
    role_distribution: List[Dict[str, Any]]
    recent_interviews: List[Dict[str, Any]]
