from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class QuestionBankItemBase(BaseModel):
    title: str
    question_text: str
    category: str
    difficulty: str
    role_relevance: Optional[str] = "Software Engineer"
    key_concepts: List[str] = []
    sample_answer: str

class QuestionBankCreate(QuestionBankItemBase):
    pass

class GenerateQuestionsRequest(BaseModel):
    category: str = "All"
    difficulty: Optional[str] = "All"

class QuestionBankOut(QuestionBankItemBase):
    id: str
    is_favorited: bool = False
    created_at: datetime

    class Config:
        from_attributes = True

class FavoriteToggleResponse(BaseModel):
    question_bank_id: str
    is_favorited: bool
    message: str
