import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.database.session import Base, engine, SessionLocal
from app.database.seed import seed_question_bank
from app.routers import auth, users, interviews, questions, question_bank, analytics

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("ai_interview_buddy")

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Production AI Interview Preparation Platform Backend powered by Google Gemini, FastAPI, and SQLAlchemy.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Permits local dev and deployment environments
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    logger.info("Initializing database tables and seed data...")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_question_bank(db)
    finally:
        db.close()
    logger.info(f"{settings.PROJECT_NAME} backend started successfully.")

@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
        "gemini_configured": bool(settings.GEMINI_API_KEY and len(settings.GEMINI_API_KEY.strip()) > 5)
    }

# Register API Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(interviews.router)
app.include_router(questions.router)
app.include_router(question_bank.router)
app.include_router(analytics.router)
