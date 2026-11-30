from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.schemas.question import AnswerSubmit
from app.services.interview_service import InterviewService
from app.routers.deps import get_current_user

router = APIRouter(prefix="/api/interviews", tags=["Answers & Evaluation"])

@router.post("/{interview_id}/questions/{question_id}/answer")
def submit_question_answer(
    interview_id: str,
    question_id: str,
    payload: AnswerSubmit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return InterviewService.submit_answer(
        db=db,
        interview_id=interview_id,
        question_id=question_id,
        user_id=current_user.id,
        payload=payload
    )
