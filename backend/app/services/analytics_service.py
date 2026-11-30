import json
from datetime import datetime, timedelta
from typing import Dict, Any, List
from collections import defaultdict
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.interview import Interview
from app.models.feedback import Feedback, PerformanceReport
from app.models.question import Answer

class AnalyticsService:
    @staticmethod
    def get_dashboard_analytics(db: Session, user_id: str) -> Dict[str, Any]:
        # 1. Total and completed interviews
        user_interviews = db.query(Interview).filter(Interview.user_id == user_id).order_by(Interview.created_at.desc()).all()
        total_interviews = len(user_interviews)
        completed_interviews = [i for i in user_interviews if i.status == "completed"]
        completed_count = len(completed_interviews)

        # 2. Average performance score
        scores = [i.overall_score for i in completed_interviews if i.overall_score is not None]
        avg_score = round(sum(scores) / len(scores), 1) if scores else 0.0

        # 3. Weekly performance trend (past 7 days)
        today = datetime.utcnow().date()
        days_map = {today - timedelta(days=i): [] for i in range(6, -1, -1)}

        for interview in completed_interviews:
            i_date = interview.created_at.date()
            if i_date in days_map and interview.overall_score is not None:
                days_map[i_date].append(interview.overall_score)

        weekly_scores = []
        day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        for date_obj, score_list in sorted(days_map.items()):
            score_avg = round(sum(score_list) / len(score_list), 1) if score_list else 0.0
            weekly_scores.append({
                "day": day_names[date_obj.weekday()],
                "date": date_obj.strftime("%b %d"),
                "score": score_avg,
                "interviews_count": len(score_list)
            })

        # 4. Dimension breakdown & strongest / weakest skills
        reports = db.query(PerformanceReport).filter(PerformanceReport.user_id == user_id).all()
        if reports:
            tech_avg = round(sum(r.technical_avg for r in reports) / len(reports), 1)
            comm_avg = round(sum(r.communication_avg for r in reports) / len(reports), 1)
            relev_avg = round(sum(r.relevance_avg for r in reports) / len(reports), 1)
            compl_avg = round(sum(r.completeness_avg for r in reports) / len(reports), 1)
            ps_avg = round(sum(r.problem_solving_avg for r in reports) / len(reports), 1)
        else:
            tech_avg = comm_avg = relev_avg = compl_avg = ps_avg = 0.0

        skills_dict = {
            "Technical Knowledge": tech_avg,
            "Communication": comm_avg,
            "Answer Relevance": relev_avg,
            "Completeness": compl_avg,
            "Problem Solving": ps_avg
        }

        skill_breakdown = [
            {"skill": k, "score": v, "fullMark": 100}
            for k, v in skills_dict.items()
        ]

        # Sort to find strongest and weakest
        sorted_skills = sorted(skills_dict.items(), key=lambda x: x[1], reverse=True)
        if any(v > 0 for _, v in sorted_skills):
            strongest_skills = [s[0] for s in sorted_skills[:2]]
            weakest_skills = [s[0] for s in sorted_skills[-2:]]
        else:
            strongest_skills = ["Technical Depth", "Clear Structure"]
            weakest_skills = ["System Design Trade-offs", "Edge Case Coverage"]

        # 5. Extract recommended topics from past reports
        all_topics = set()
        for r in reports[-3:]:
            try:
                topics = json.loads(r.recommended_topics)
                all_topics.update(topics)
            except Exception:
                pass

        if not all_topics:
            recommended_topics = [
                "Concurrency and Asynchronous I/O Patterns",
                "Distributed Caching Strategies & Cache-Aside Pattern",
                "Database Query Optimization & EXPLAIN Plans",
                "Behavioral Interviewing using the STAR Method"
            ]
        else:
            recommended_topics = list(all_topics)[:5]

        # 6. Role distribution
        role_counts = defaultdict(int)
        for i in user_interviews:
            role_counts[i.job_role] += 1

        role_distribution = [
            {"name": role, "value": count}
            for role, count in role_counts.items()
        ]

        # 7. Recent interview activity
        recent_interviews = []
        for i in user_interviews[:5]:
            recent_interviews.append({
                "id": i.id,
                "job_role": i.job_role,
                "interview_type": i.interview_type,
                "difficulty": i.difficulty,
                "mode": i.mode,
                "status": i.status,
                "overall_score": i.overall_score,
                "created_at": i.created_at.strftime("%Y-%m-%d %H:%M"),
                "total_questions": i.total_questions,
                "current_question_index": i.current_question_index
            })

        return {
            "total_interviews": total_interviews,
            "completed_interviews": completed_count,
            "average_score": avg_score,
            "weekly_scores": weekly_scores,
            "skill_breakdown": skill_breakdown,
            "strongest_skills": strongest_skills,
            "weakest_skills": weakest_skills,
            "recommended_topics": recommended_topics,
            "role_distribution": role_distribution,
            "recent_interviews": recent_interviews
        }
