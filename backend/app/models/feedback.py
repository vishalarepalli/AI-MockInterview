import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database.session import Base

class Feedback(Base):
    __tablename__ = "feedbacks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    answer_id = Column(String(36), ForeignKey("answers.id", ondelete="CASCADE"), nullable=False, unique=True)
    technical_score = Column(Float, nullable=False, default=0.0)
    communication_score = Column(Float, nullable=False, default=0.0)
    relevance_score = Column(Float, nullable=False, default=0.0)
    completeness_score = Column(Float, nullable=False, default=0.0)
    problem_solving_score = Column(Float, nullable=False, default=0.0)
    overall_score = Column(Float, nullable=False, default=0.0)
    strengths = Column(Text, nullable=False, default="[]")         # JSON list
    weaknesses = Column(Text, nullable=False, default="[]")        # JSON list
    missing_concepts = Column(Text, nullable=False, default="[]")  # JSON list
    sample_answer = Column(Text, nullable=True)
    follow_up_prompt = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    answer = relationship("Answer", back_populates="feedback")


class PerformanceReport(Base):
    __tablename__ = "performance_reports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    interview_id = Column(String(36), ForeignKey("interviews.id", ondelete="CASCADE"), nullable=False, unique=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    technical_avg = Column(Float, nullable=False, default=0.0)
    communication_avg = Column(Float, nullable=False, default=0.0)
    relevance_avg = Column(Float, nullable=False, default=0.0)
    completeness_avg = Column(Float, nullable=False, default=0.0)
    problem_solving_avg = Column(Float, nullable=False, default=0.0)
    final_score = Column(Float, nullable=False, default=0.0)
    executive_summary = Column(Text, nullable=False)
    key_strengths = Column(Text, nullable=False, default="[]")       # JSON list
    key_weaknesses = Column(Text, nullable=False, default="[]")      # JSON list
    recommended_topics = Column(Text, nullable=False, default="[]")  # JSON list
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    interview = relationship("Interview", back_populates="performance_report")
    user = relationship("User", back_populates="performance_reports")
