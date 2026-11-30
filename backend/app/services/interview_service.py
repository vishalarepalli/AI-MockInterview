import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.interview import Interview
from app.models.question import Question, Answer
from app.models.feedback import Feedback, PerformanceReport
from app.models.question_history import UserQuestionHistory
from app.schemas.interview import InterviewCreate
from app.schemas.question import AnswerSubmit
from app.services.gemini_service import GeminiService
from app.utils.similarity import normalize_text

class InterviewService:
    @staticmethod
    def create_interview(db: Session, user_id: str, payload: InterviewCreate) -> Interview:
        # Create Interview entity
        interview = Interview(
            user_id=user_id,
            job_role=payload.job_role,
            interview_type=payload.interview_type,
            difficulty=payload.difficulty,
            mode=payload.mode,
            total_questions=payload.total_questions,
            current_question_index=0,
            status="in_progress",
        )
        db.add(interview)
        db.flush()

        # Fetch past user questions to guarantee novel non-repeating questions
        user_history_questions = [
            q[0] for q in db.query(UserQuestionHistory.question_text).filter(
                UserQuestionHistory.user_id == user_id
            ).all() if q[0]
        ]

        # Generate the first AI question dynamically with duplicate prevention
        initial_q_data = GeminiService.generate_initial_question(
            job_role=payload.job_role,
            interview_type=payload.interview_type,
            difficulty=payload.difficulty,
            exclude_questions=user_history_questions
        )

        first_question = Question(
            interview_id=interview.id,
            question_text=initial_q_data.get("question_text", "Please introduce yourself and explain your technical background."),
            category=initial_q_data.get("category", "Introduction"),
            difficulty=payload.difficulty,
            sequence_order=1
        )
        db.add(first_question)

        # Track question history for candidate
        first_history_entry = UserQuestionHistory(
            user_id=user_id,
            question_text=first_question.question_text,
            normalized_text=normalize_text(first_question.question_text),
            source="interview",
            category=first_question.category,
            difficulty=first_question.difficulty
        )
        db.add(first_history_entry)

        db.commit()
        db.refresh(interview)
        return interview

    @staticmethod
    def get_interview(db: Session, interview_id: str, user_id: str) -> Interview:
        interview = db.query(Interview).filter(
            Interview.id == interview_id,
            Interview.user_id == user_id
        ).first()
        if not interview:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Interview session not found or unauthorized access"
            )
        return interview

    @staticmethod
    def submit_answer(
        db: Session,
        interview_id: str,
        question_id: str,
        user_id: str,
        payload: AnswerSubmit
    ) -> Dict[str, Any]:
        interview = InterviewService.get_interview(db, interview_id, user_id)
        if interview.status == "completed":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Interview session has already been completed"
            )

        question = db.query(Question).filter(
            Question.id == question_id,
            Question.interview_id == interview_id
        ).first()

        if not question:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found in this interview session"
            )

        # Check if already answered
        existing_answer = db.query(Answer).filter(Answer.question_id == question_id).first()
        if existing_answer:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An answer has already been submitted for this question"
            )

        # Create Answer
        answer = Answer(
            question_id=question_id,
            interview_id=interview_id,
            user_id=user_id,
            answer_text=payload.answer_text,
            audio_duration_seconds=payload.audio_duration_seconds
        )
        db.add(answer)
        db.flush()

        # Build past history for Gemini evaluation context
        past_answers = db.query(Answer).filter(
            Answer.interview_id == interview_id,
            Answer.id != answer.id
        ).all()

        history_context = []
        for a in past_answers:
            q = db.query(Question).filter(Question.id == a.question_id).first()
            fb = db.query(Feedback).filter(Feedback.answer_id == a.id).first()
            if q:
                history_context.append({
                    "question": q.question_text,
                    "answer": a.answer_text,
                    "overall_score": fb.overall_score if fb else 70.0,
                    "technical_score": fb.technical_score if fb else 70.0,
                    "communication_score": fb.communication_score if fb else 70.0,
                    "relevance_score": fb.relevance_score if fb else 70.0,
                    "completeness_score": fb.completeness_score if fb else 70.0,
                    "problem_solving_score": fb.problem_solving_score if fb else 70.0,
                    "strengths": json.loads(fb.strengths) if fb else [],
                    "missing_concepts": json.loads(fb.missing_concepts) if fb else []
                })

        new_index = interview.current_question_index + 1
        is_last = (new_index >= interview.total_questions)

        # Retrieve user question history to prevent duplicate/repeated questions
        user_history_questions = [
            q[0] for q in db.query(UserQuestionHistory.question_text).filter(
                UserQuestionHistory.user_id == user_id
            ).all() if q[0]
        ]

        # Evaluate Answer via Gemini Engine with contextual awareness and duplicate prevention
        eval_result = GeminiService.evaluate_answer_and_generate_next(
            job_role=interview.job_role,
            interview_type=interview.interview_type,
            difficulty=interview.difficulty,
            current_question=question.question_text,
            user_answer=payload.answer_text,
            previous_history=history_context,
            is_last_question=is_last,
            exclude_questions=user_history_questions
        )

        # Store Feedback
        feedback = Feedback(
            answer_id=answer.id,
            technical_score=eval_result.get("technical_score", 75.0),
            communication_score=eval_result.get("communication_score", 75.0),
            relevance_score=eval_result.get("relevance_score", 75.0),
            completeness_score=eval_result.get("completeness_score", 75.0),
            problem_solving_score=eval_result.get("problem_solving_score", 75.0),
            overall_score=eval_result.get("overall_score", 75.0),
            strengths=json.dumps(eval_result.get("strengths", [])),
            weaknesses=json.dumps(eval_result.get("weaknesses", [])),
            missing_concepts=json.dumps(eval_result.get("missing_concepts", [])),
            sample_answer=eval_result.get("sample_answer", ""),
            follow_up_prompt=eval_result.get("follow_up_prompt", "")
        )
        db.add(feedback)

        interview.current_question_index = new_index

        next_q_obj = None
        performance_report_obj = None

        if not is_last:
            next_q_info = eval_result.get("next_question")
            if not next_q_info or not next_q_info.get("question_text"):
                # Adaptive generation fallback
                next_q_info = {
                    "question_text": f"Continuing for {interview.job_role}: Could you discuss how you approach performance tuning and error handling in your implementations?",
                    "category": "Architecture & Reliability",
                    "difficulty": interview.difficulty
                }

            next_q_obj = Question(
                interview_id=interview_id,
                question_text=next_q_info["question_text"],
                category=next_q_info.get("category", "Technical Knowledge"),
                difficulty=next_q_info.get("difficulty", interview.difficulty),
                sequence_order=new_index + 1
            )
            db.add(next_q_obj)

            # Record next question in user question history
            next_history_entry = UserQuestionHistory(
                user_id=user_id,
                question_text=next_q_obj.question_text,
                normalized_text=normalize_text(next_q_obj.question_text),
                source="interview",
                category=next_q_obj.category,
                difficulty=next_q_obj.difficulty
            )
            db.add(next_history_entry)
        else:
            # Last question reached -> Generate Comprehensive Final Report
            current_history_item = {
                "question": question.question_text,
                "answer": payload.answer_text,
                "overall_score": feedback.overall_score,
                "technical_score": feedback.technical_score,
                "communication_score": feedback.communication_score,
                "relevance_score": feedback.relevance_score,
                "completeness_score": feedback.completeness_score,
                "problem_solving_score": feedback.problem_solving_score,
                "strengths": eval_result.get("strengths", []),
                "missing_concepts": eval_result.get("missing_concepts", [])
            }
            all_history = history_context + [current_history_item]

            report_data = GeminiService.generate_final_report(
                job_role=interview.job_role,
                interview_type=interview.interview_type,
                difficulty=interview.difficulty,
                history=all_history
            )

            performance_report_obj = PerformanceReport(
                interview_id=interview_id,
                user_id=user_id,
                technical_avg=report_data.get("technical_avg", 75.0),
                communication_avg=report_data.get("communication_avg", 75.0),
                relevance_avg=report_data.get("relevance_avg", 75.0),
                completeness_avg=report_data.get("completeness_avg", 75.0),
                problem_solving_avg=report_data.get("problem_solving_avg", 75.0),
                final_score=report_data.get("final_score", 75.0),
                executive_summary=report_data.get("executive_summary", "Interview session completed."),
                key_strengths=json.dumps(report_data.get("key_strengths", [])),
                key_weaknesses=json.dumps(report_data.get("key_weaknesses", [])),
                recommended_topics=json.dumps(report_data.get("recommended_topics", []))
            )
            db.add(performance_report_obj)

            interview.status = "completed"
            interview.completed_at = datetime.utcnow()
            interview.overall_score = performance_report_obj.final_score
            interview.summary = performance_report_obj.executive_summary

        db.commit()
        db.refresh(answer)
        db.refresh(feedback)
        db.refresh(interview)
        if next_q_obj:
            db.refresh(next_q_obj)
        if performance_report_obj:
            db.refresh(performance_report_obj)

        return {
            "answer_id": answer.id,
            "feedback": {
                "id": feedback.id,
                "technical_score": feedback.technical_score,
                "communication_score": feedback.communication_score,
                "relevance_score": feedback.relevance_score,
                "completeness_score": feedback.completeness_score,
                "problem_solving_score": feedback.problem_solving_score,
                "overall_score": feedback.overall_score,
                "strengths": json.loads(feedback.strengths),
                "weaknesses": json.loads(feedback.weaknesses),
                "missing_concepts": json.loads(feedback.missing_concepts),
                "sample_answer": feedback.sample_answer,
                "follow_up_prompt": feedback.follow_up_prompt,
                "created_at": feedback.created_at
            },
            "is_completed": is_last,
            "current_question_index": interview.current_question_index,
            "total_questions": interview.total_questions,
            "next_question": {
                "id": next_q_obj.id,
                "interview_id": next_q_obj.interview_id,
                "question_text": next_q_obj.question_text,
                "category": next_q_obj.category,
                "difficulty": next_q_obj.difficulty,
                "sequence_order": next_q_obj.sequence_order,
                "created_at": next_q_obj.created_at
            } if next_q_obj else None,
            "performance_report": {
                "id": performance_report_obj.id,
                "interview_id": performance_report_obj.interview_id,
                "user_id": performance_report_obj.user_id,
                "technical_avg": performance_report_obj.technical_avg,
                "communication_avg": performance_report_obj.communication_avg,
                "relevance_avg": performance_report_obj.relevance_avg,
                "completeness_avg": performance_report_obj.completeness_avg,
                "problem_solving_avg": performance_report_obj.problem_solving_avg,
                "final_score": performance_report_obj.final_score,
                "executive_summary": performance_report_obj.executive_summary,
                "key_strengths": json.loads(performance_report_obj.key_strengths),
                "key_weaknesses": json.loads(performance_report_obj.key_weaknesses),
                "recommended_topics": json.loads(performance_report_obj.recommended_topics),
                "created_at": performance_report_obj.created_at
            } if performance_report_obj else None
        }
