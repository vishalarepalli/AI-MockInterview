import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database.session import Base

class Interview(Base):
    __tablename__ = "interviews"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_role = Column(String(100), nullable=False)
    interview_type = Column(String(50), nullable=False) # Technical, HR, Behavioral
    difficulty = Column(String(50), nullable=False)     # Beginner, Intermediate, Advanced
    mode = Column(String(50), nullable=False)           # Text, Voice
    total_questions = Column(Integer, nullable=False, default=5)
    current_question_index = Column(Integer, default=0, nullable=False)
    status = Column(String(50), default="in_progress", nullable=False) # in_progress, completed, abandoned
    overall_score = Column(Float, nullable=True)
    summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", back_populates="interviews")
    questions = relationship("Question", back_populates="interview", cascade="all, delete-orphan", order_by="Question.sequence_order")
    answers = relationship("Answer", back_populates="interview", cascade="all, delete-orphan")
    performance_report = relationship("PerformanceReport", back_populates="interview", uselist=False, cascade="all, delete-orphan")
