import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.models.interview import Interview
from app.models.feedback import PerformanceReport
from app.schemas.interview import InterviewCreate, InterviewOut, InterviewDetailOut
from app.schemas.feedback import PerformanceReportOut
from app.services.interview_service import InterviewService
from app.routers.deps import get_current_user

router = APIRouter(prefix="/api/interviews", tags=["Interviews"])

@router.post("", response_model=InterviewOut, status_code=status.HTTP_201_CREATED)
def create_interview(
    payload: InterviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return InterviewService.create_interview(db=db, user_id=current_user.id, payload=payload)

@router.get("", response_model=List[InterviewOut])
def list_interviews(
    role: Optional[str] = None,
    status_filter: Optional[str] = Query(None, alias="status"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Interview).filter(Interview.user_id == current_user.id)
    if role:
        query = query.filter(Interview.job_role == role)
    if status_filter:
        query = query.filter(Interview.status == status_filter)
    return query.order_by(Interview.created_at.desc()).all()

@router.get("/{interview_id}")
def get_interview(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    interview = InterviewService.get_interview(db, interview_id, current_user.id)
    
    # Format questions and answers for clean JSON response
    questions_data = []
    for q in interview.questions:
        q_dict = {
            "id": q.id,
            "interview_id": q.interview_id,
            "question_text": q.question_text,
            "category": q.category,
            "difficulty": q.difficulty,
            "sequence_order": q.sequence_order,
            "created_at": q.created_at,
            "answer": None
        }
        if q.answer:
            fb_dict = None
            if q.answer.feedback:
                fb = q.answer.feedback
                fb_dict = {
                    "id": fb.id,
                    "technical_score": fb.technical_score,
                    "communication_score": fb.communication_score,
                    "relevance_score": fb.relevance_score,
                    "completeness_score": fb.completeness_score,
                    "problem_solving_score": fb.problem_solving_score,
                    "overall_score": fb.overall_score,
                    "strengths": json.loads(fb.strengths) if fb.strengths else [],
                    "weaknesses": json.loads(fb.weaknesses) if fb.weaknesses else [],
                    "missing_concepts": json.loads(fb.missing_concepts) if fb.missing_concepts else [],
                    "sample_answer": fb.sample_answer,
                    "follow_up_prompt": fb.follow_up_prompt,
                    "created_at": fb.created_at
                }
            q_dict["answer"] = {
                "id": q.answer.id,
                "question_id": q.answer.question_id,
                "interview_id": q.answer.interview_id,
                "answer_text": q.answer.answer_text,
                "audio_duration_seconds": q.answer.audio_duration_seconds,
                "submitted_at": q.answer.submitted_at,
                "feedback": fb_dict
            }
        questions_data.append(q_dict)

    report_data = None
    if interview.performance_report:
        pr = interview.performance_report
        report_data = {
            "id": pr.id,
            "interview_id": pr.interview_id,
            "user_id": pr.user_id,
            "technical_avg": pr.technical_avg,
            "communication_avg": pr.communication_avg,
            "relevance_avg": pr.relevance_avg,
            "completeness_avg": pr.completeness_avg,
            "problem_solving_avg": pr.problem_solving_avg,
            "final_score": pr.final_score,
            "executive_summary": pr.executive_summary,
            "key_strengths": json.loads(pr.key_strengths) if pr.key_strengths else [],
            "key_weaknesses": json.loads(pr.key_weaknesses) if pr.key_weaknesses else [],
            "recommended_topics": json.loads(pr.recommended_topics) if pr.recommended_topics else [],
            "created_at": pr.created_at
        }

    return {
        "id": interview.id,
        "user_id": interview.user_id,
        "job_role": interview.job_role,
        "interview_type": interview.interview_type,
        "difficulty": interview.difficulty,
        "mode": interview.mode,
        "total_questions": interview.total_questions,
        "current_question_index": interview.current_question_index,
        "status": interview.status,
        "overall_score": interview.overall_score,
        "summary": interview.summary,
        "created_at": interview.created_at,
        "completed_at": interview.completed_at,
        "questions": questions_data,
        "performance_report": report_data
    }

@router.get("/{interview_id}/report")
def get_interview_report(
    interview_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    interview = InterviewService.get_interview(db, interview_id, current_user.id)
    report = db.query(PerformanceReport).filter(PerformanceReport.interview_id == interview.id).first()
    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Performance report not yet generated.")

    return {
        "id": report.id,
        "interview_id": report.interview_id,
        "user_id": report.user_id,
        "technical_avg": report.technical_avg,
        "communication_avg": report.communication_avg,
        "relevance_avg": report.relevance_avg,
        "completeness_avg": report.completeness_avg,
        "problem_solving_avg": report.problem_solving_avg,
        "final_score": report.final_score,
        "executive_summary": report.executive_summary,
        "key_strengths": json.loads(report.key_strengths) if report.key_strengths else [],
        "key_weaknesses": json.loads(report.key_weaknesses) if report.key_weaknesses else [],
        "recommended_topics": json.loads(report.recommended_topics) if report.recommended_topics else [],
        "created_at": report.created_at
    }
