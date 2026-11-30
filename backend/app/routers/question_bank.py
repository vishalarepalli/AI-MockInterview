import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database.session import get_db
from app.models.user import User
from app.models.question_bank import QuestionBankItem, FavoriteQuestion
from app.models.question_history import UserQuestionHistory
from app.schemas.question_bank import QuestionBankOut, FavoriteToggleResponse, GenerateQuestionsRequest
from app.routers.deps import get_current_user
from app.services.gemini_service import GeminiService
from app.utils.similarity import normalize_text

router = APIRouter(prefix="/api/question-bank", tags=["Question Bank"])

CATEGORIES = [
    "Python",
    "Java",
    "SQL",
    "DBMS",
    "Operating Systems",
    "Computer Networks",
    "Data Structures",
    "HTML/CSS/JavaScript",
    "HR",
    "Behavioral Questions"
]

@router.get("/categories", response_model=List[str])
def get_categories():
    return CATEGORIES

@router.get("", response_model=List[QuestionBankOut])
def list_questions(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    search: Optional[str] = None,
    favorites_only: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(QuestionBankItem)

    if category and category != "All":
        query = query.filter(QuestionBankItem.category == category)
    if difficulty and difficulty != "All":
        query = query.filter(QuestionBankItem.difficulty == difficulty)
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            or_(
                QuestionBankItem.title.ilike(search_filter),
                QuestionBankItem.question_text.ilike(search_filter),
                QuestionBankItem.category.ilike(search_filter)
            )
        )

    items = query.order_by(QuestionBankItem.created_at.asc()).all()

    # Get user favorite question IDs
    user_fav_ids = set(
        f.question_bank_id for f in
        db.query(FavoriteQuestion.question_bank_id).filter(FavoriteQuestion.user_id == current_user.id).all()
    )

    results = []
    for item in items:
        is_fav = item.id in user_fav_ids
        if favorites_only and not is_fav:
            continue

        key_concepts_list = []
        try:
            key_concepts_list = json.loads(item.key_concepts) if item.key_concepts else []
        except Exception:
            key_concepts_list = []

        results.append(QuestionBankOut(
            id=item.id,
            title=item.title,
            question_text=item.question_text,
            category=item.category,
            difficulty=item.difficulty,
            role_relevance=item.role_relevance,
            key_concepts=key_concepts_list,
            sample_answer=item.sample_answer,
            is_favorited=is_fav,
            created_at=item.created_at
        ))

    return results

@router.post("/generate", response_model=List[QuestionBankOut])
def generate_questions(
    payload: GenerateQuestionsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate dynamic LLM questions via Gemini API.
    - Category: specific category -> 10 questions.
    - Category: 'All' or 'All Categories' -> 20 questions evenly distributed across domains.
    - Avoid duplicates against all existing question bank items and user question history.
    - Store new questions in QuestionBankItem and record in UserQuestionHistory.
    """
    user_history_texts = [
        q[0] for q in db.query(UserQuestionHistory.question_text).filter(
            UserQuestionHistory.user_id == current_user.id
        ).all() if q[0]
    ]
    existing_bank_texts = [
        q[0] for q in db.query(QuestionBankItem.question_text).all() if q[0]
    ]
    exclude_list = list(set(user_history_texts + existing_bank_texts))

    is_all = (payload.category in ("All", "All Categories"))
    count = 20 if is_all else 10

    try:
        generated_data = GeminiService.generate_question_bank_batch(
            category=payload.category,
            difficulty=payload.difficulty or "All",
            count=count,
            exclude_questions=exclude_list
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate questions via AI service: {str(e)}"
        )

    saved_items: List[QuestionBankItem] = []
    for item in generated_data:
        key_concepts = item.get("key_concepts", [])
        if isinstance(key_concepts, list):
            key_concepts_str = json.dumps(key_concepts)
        else:
            key_concepts_str = json.dumps([])

        new_bank_item = QuestionBankItem(
            title=item.get("title", f"{item.get('category', 'Technical')} Concept"),
            question_text=item.get("question_text", ""),
            category=item.get("category", payload.category if not is_all else "Software Engineer"),
            difficulty=item.get("difficulty", payload.difficulty if payload.difficulty != "All" else "Intermediate"),
            role_relevance=item.get("role_relevance", "Software Engineer"),
            key_concepts=key_concepts_str,
            sample_answer=item.get("sample_answer", "")
        )
        db.add(new_bank_item)
        saved_items.append(new_bank_item)

        history_item = UserQuestionHistory(
            user_id=current_user.id,
            question_text=new_bank_item.question_text,
            normalized_text=normalize_text(new_bank_item.question_text),
            source="question_bank",
            category=new_bank_item.category,
            difficulty=new_bank_item.difficulty
        )
        db.add(history_item)

    db.commit()

    results = []
    for item in saved_items:
        db.refresh(item)
        key_concepts_list = []
        try:
            key_concepts_list = json.loads(item.key_concepts) if item.key_concepts else []
        except Exception:
            key_concepts_list = []

        results.append(QuestionBankOut(
            id=item.id,
            title=item.title,
            question_text=item.question_text,
            category=item.category,
            difficulty=item.difficulty,
            role_relevance=item.role_relevance,
            key_concepts=key_concepts_list,
            sample_answer=item.sample_answer,
            is_favorited=False,
            created_at=item.created_at
        ))

    return results

@router.get("/{item_id}", response_model=QuestionBankOut)
def get_question_item(
    item_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    item = db.query(QuestionBankItem).filter(QuestionBankItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    is_fav = db.query(FavoriteQuestion).filter(
        FavoriteQuestion.user_id == current_user.id,
        FavoriteQuestion.question_bank_id == item_id
    ).first() is not None

    key_concepts_list = []
    try:
        key_concepts_list = json.loads(item.key_concepts) if item.key_concepts else []
    except Exception:
        key_concepts_list = []

    return QuestionBankOut(
        id=item.id,
        title=item.title,
        question_text=item.question_text,
        category=item.category,
        difficulty=item.difficulty,
        role_relevance=item.role_relevance,
        key_concepts=key_concepts_list,
        sample_answer=item.sample_answer,
        is_favorited=is_fav,
        created_at=item.created_at
    )

@router.post("/{item_id}/favorite", response_model=FavoriteToggleResponse)
def toggle_favorite(
    item_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    item = db.query(QuestionBankItem).filter(QuestionBankItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found")

    existing_fav = db.query(FavoriteQuestion).filter(
        FavoriteQuestion.user_id == current_user.id,
        FavoriteQuestion.question_bank_id == item_id
    ).first()

    if existing_fav:
        db.delete(existing_fav)
        db.commit()
        return {
            "question_bank_id": item_id,
            "is_favorited": False,
            "message": "Removed from favorites."
        }
    else:
        new_fav = FavoriteQuestion(
            user_id=current_user.id,
            question_bank_id=item_id
        )
        db.add(new_fav)
        db.commit()
        return {
            "question_bank_id": item_id,
            "is_favorited": True,
            "message": "Saved to favorites."
        }
