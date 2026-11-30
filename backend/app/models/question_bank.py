import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database.session import Base

class QuestionBankItem(Base):
    __tablename__ = "question_bank_items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False)
    question_text = Column(Text, nullable=False)
    category = Column(String(100), nullable=False, index=True)
    difficulty = Column(String(50), nullable=False, index=True)
    role_relevance = Column(String(255), default="Software Engineer")
    key_concepts = Column(Text, default="[]")  # JSON list
    sample_answer = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    favorites = relationship("FavoriteQuestion", back_populates="question_item", cascade="all, delete-orphan")


class FavoriteQuestion(Base):
    __tablename__ = "favorite_questions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    question_bank_id = Column(String(36), ForeignKey("question_bank_items.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("user_id", "question_bank_id", name="uq_user_favorite_question"),
    )

    # Relationships
    user = relationship("User", back_populates="favorite_questions")
    question_item = relationship("QuestionBankItem", back_populates="favorites")
