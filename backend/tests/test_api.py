import os
import sys

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.session import Base, get_db
from app.database.seed import seed_question_bank

# Setup an isolated test database
TEST_DB_FILE = "./test_interview_buddy.db"
SQLALCHEMY_DATABASE_URL = f"sqlite:///{TEST_DB_FILE}"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session", autouse=True)
def setup_test_db():
    if os.path.exists(TEST_DB_FILE):
        try:
            os.remove(TEST_DB_FILE)
        except Exception:
            pass
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    seed_question_bank(db)
    db.close()
    yield
    if os.path.exists(TEST_DB_FILE):
        try:
            os.remove(TEST_DB_FILE)
        except Exception:
            pass

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

# Helper credentials
USER1_DATA = {
    "email": "candidate1@example.com",
    "password": "Password123!",
    "full_name": "Sarah Connor",
    "target_role": "Full Stack Developer",
    "experience_level": "Intermediate"
}

USER2_DATA = {
    "email": "candidate2@example.com",
    "password": "Password123!",
    "full_name": "John Doe",
    "target_role": "Python Developer",
    "experience_level": "Advanced"
}

def get_auth_token(user_data):
    # Try register first; if exists, login
    reg_resp = client.post("/api/auth/register", json=user_data)
    if reg_resp.status_code == 201:
        return reg_resp.json()["access_token"]
    login_resp = client.post("/api/auth/login", json={"email": user_data["email"], "password": user_data["password"]})
    return login_resp.json()["access_token"]

def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_user_registration():
    response = client.post("/api/auth/register", json={
        "email": "alex@example.com",
        "password": "SuperSecretPassword123",
        "full_name": "Alex Mercer",
        "target_role": "Backend Developer",
        "experience_level": "Intermediate"
    })
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "alex@example.com"
    assert data["user"]["full_name"] == "Alex Mercer"

def test_user_login():
    response = client.post("/api/auth/login", json={
        "email": "alex@example.com",
        "password": "SuperSecretPassword123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_user_login_invalid_password():
    response = client.post("/api/auth/login", json={
        "email": "alex@example.com",
        "password": "WrongPassword999"
    })
    assert response.status_code == 401

def test_protected_routes_without_token():
    response = client.get("/api/auth/me")
    assert response.status_code == 401

def test_protected_profile_with_token():
    token = get_auth_token(USER1_DATA)
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/api/auth/me", headers=headers)
    assert response.status_code == 200
    assert response.json()["email"] == USER1_DATA["email"].lower()

def test_interview_creation_and_question_generation():
    token = get_auth_token(USER1_DATA)
    headers = {"Authorization": f"Bearer {token}"}

    create_payload = {
        "job_role": "Python Developer",
        "interview_type": "Technical",
        "difficulty": "Intermediate",
        "mode": "Text",
        "total_questions": 2
    }
    response = client.post("/api/interviews", json=create_payload, headers=headers)
    assert response.status_code == 201
    interview = response.json()
    assert interview["job_role"] == "Python Developer"
    assert interview["status"] == "in_progress"

    # Fetch interview detail to verify initial question was generated
    detail_resp = client.get(f"/api/interviews/{interview['id']}", headers=headers)
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert len(detail["questions"]) == 1
    assert detail["questions"][0]["sequence_order"] == 1
    assert "question_text" in detail["questions"][0]

def test_answer_submission_and_evaluation_flow():
    token = get_auth_token(USER1_DATA)
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create a 2-question interview
    create_resp = client.post("/api/interviews", json={
        "job_role": "Full Stack Developer",
        "interview_type": "Technical",
        "difficulty": "Intermediate",
        "mode": "Text",
        "total_questions": 2
    }, headers=headers)
    assert create_resp.status_code == 201
    interview_id = create_resp.json()["id"]

    # 2. Get the first question
    detail = client.get(f"/api/interviews/{interview_id}", headers=headers).json()
    q1 = detail["questions"][0]

    # 3. Submit answer to question 1
    ans1_resp = client.post(
        f"/api/interviews/{interview_id}/questions/{q1['id']}/answer",
        json={
            "answer_text": "An HTTP request originates at the browser which resolves the DNS IP via recursive resolvers, initiates a TCP handshake and TLS negotiation, and transmits HTTP GET. The server routes via reverse proxy to application handler.",
            "audio_duration_seconds": 12.5
        },
        headers=headers
    )
    assert ans1_resp.status_code == 200
    ans1_data = ans1_resp.json()
    assert ans1_data["is_completed"] is False
    assert ans1_data["next_question"] is not None
    assert "feedback" in ans1_data
    assert ans1_data["feedback"]["overall_score"] > 0
    assert len(ans1_data["feedback"]["strengths"]) > 0

    # 4. Submit answer to question 2 (Last question)
    q2_id = ans1_data["next_question"]["id"]
    ans2_resp = client.post(
        f"/api/interviews/{interview_id}/questions/{q2_id}/answer",
        json={
            "answer_text": "To secure decoupled Single Page Apps, we use HttpOnly Secure SameSite=Strict cookies to store JWT access and refresh tokens, preventing XSS and CSRF token interception.",
            "audio_duration_seconds": 18.0
        },
        headers=headers
    )
    assert ans2_resp.status_code == 200
    ans2_data = ans2_resp.json()
    assert ans2_data["is_completed"] is True
    assert ans2_data["performance_report"] is not None
    assert ans2_data["performance_report"]["final_score"] > 0
    assert len(ans2_data["performance_report"]["recommended_topics"]) > 0

def test_user_data_isolation():
    """Ensure User 2 cannot access User 1's interview records."""
    token1 = get_auth_token(USER1_DATA)
    token2 = get_auth_token(USER2_DATA)

    # User 1 creates interview
    resp1 = client.post("/api/interviews", json={
        "job_role": "SQL Developer",
        "interview_type": "Technical",
        "difficulty": "Intermediate",
        "mode": "Text",
        "total_questions": 3
    }, headers={"Authorization": f"Bearer {token1}"})
    interview_id = resp1.json()["id"]

    # User 2 attempts to fetch User 1's interview
    resp2 = client.get(
        f"/api/interviews/{interview_id}",
        headers={"Authorization": f"Bearer {token2}"}
    )
    assert resp2.status_code == 404  # Unauthorized / Not found

def test_question_bank_and_favorites():
    token = get_auth_token(USER1_DATA)
    headers = {"Authorization": f"Bearer {token}"}

    # List questions
    q_list_resp = client.get("/api/question-bank", headers=headers)
    assert q_list_resp.status_code == 200
    questions = q_list_resp.json()
    assert len(questions) > 0

    first_q_id = questions[0]["id"]

    # Toggle favorite ON
    fav_resp1 = client.post(f"/api/question-bank/{first_q_id}/favorite", headers=headers)
    assert fav_resp1.status_code == 200
    assert fav_resp1.json()["is_favorited"] is True

    # Check favorites list
    favs_only_resp = client.get("/api/question-bank?favorites_only=true", headers=headers)
    assert favs_only_resp.status_code == 200
    fav_ids = [q["id"] for q in favs_only_resp.json()]
    assert first_q_id in fav_ids

    # Toggle favorite OFF
    fav_resp2 = client.post(f"/api/question-bank/{first_q_id}/favorite", headers=headers)
    assert fav_resp2.status_code == 200
    assert fav_resp2.json()["is_favorited"] is False

def test_dashboard_analytics():
    token = get_auth_token(USER1_DATA)
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/analytics/dashboard", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "total_interviews" in data
    assert "weekly_scores" in data
    assert "skill_breakdown" in data
    assert "strongest_skills" in data
    assert "weakest_skills" in data
    assert "recommended_topics" in data

def test_generate_questions_specific_category():
    """Verify Generate Questions returns exactly 10 fresh questions for a specific category."""
    token = get_auth_token(USER1_DATA)
    headers = {"Authorization": f"Bearer {token}"}

    resp = client.post(
        "/api/question-bank/generate",
        json={"category": "Python", "difficulty": "Intermediate"},
        headers=headers
    )
    assert resp.status_code == 200
    questions = resp.json()
    assert len(questions) == 10
    for q in questions:
        assert q["category"] == "Python"
        assert len(q["question_text"]) > 10
        assert len(q["sample_answer"]) > 20
        assert isinstance(q["key_concepts"], list)

def test_generate_questions_all_categories():
    """Verify Generate Questions returns exactly 20 questions distributed across categories when 'All' is selected."""
    token = get_auth_token(USER1_DATA)
    headers = {"Authorization": f"Bearer {token}"}

    resp = client.post(
        "/api/question-bank/generate",
        json={"category": "All", "difficulty": "All"},
        headers=headers
    )
    assert resp.status_code == 200
    questions = resp.json()
    assert len(questions) == 20
    categories = set(q["category"] for q in questions)
    assert len(categories) >= 3  # Diverse categories represented

def test_duplicate_prevention_on_consecutive_generations():
    """Verify consecutive generations produce novel non-repeating questions."""
    token = get_auth_token(USER2_DATA)
    headers = {"Authorization": f"Bearer {token}"}

    resp1 = client.post(
        "/api/question-bank/generate",
        json={"category": "SQL", "difficulty": "Intermediate"},
        headers=headers
    )
    assert resp1.status_code == 200
    batch1 = resp1.json()
    assert len(batch1) == 10
    batch1_texts = set(q["question_text"].strip().lower() for q in batch1)

    resp2 = client.post(
        "/api/question-bank/generate",
        json={"category": "SQL", "difficulty": "Intermediate"},
        headers=headers
    )
    assert resp2.status_code == 200
    batch2 = resp2.json()
    assert len(batch2) == 10
    batch2_texts = set(q["question_text"].strip().lower() for q in batch2)

    # Intersection of exact questions must be 0
    overlap = batch1_texts.intersection(batch2_texts)
    assert len(overlap) == 0

def test_interview_question_history_recording():
    """Verify interview questions are recorded in user question history."""
    token = get_auth_token(USER1_DATA)
    headers = {"Authorization": f"Bearer {token}"}

    # Start a 2-question interview
    create_resp = client.post("/api/interviews", json={
        "job_role": "Python Developer",
        "interview_type": "Technical",
        "difficulty": "Intermediate",
        "mode": "Text",
        "total_questions": 2
    }, headers=headers)
    assert create_resp.status_code == 201
    int_id = create_resp.json()["id"]

    detail = client.get(f"/api/interviews/{int_id}", headers=headers).json()
    first_q_id = detail["questions"][0]["id"]
    first_q_text = detail["questions"][0]["question_text"]

    # Submit an answer
    ans_resp = client.post(
        f"/api/interviews/{int_id}/questions/{first_q_id}/answer",
        json={"answer_text": "Python uses reference counting and a cyclic garbage collector to manage memory."},
        headers=headers
    )
    assert ans_resp.status_code == 200
    ans_data = ans_resp.json()
    next_q = ans_data["next_question"]
    assert next_q is not None
    # Follow-up must not repeat the first question
    assert next_q["question_text"] != first_q_text

