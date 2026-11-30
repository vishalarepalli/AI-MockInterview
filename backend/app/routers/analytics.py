from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.user import User
from app.schemas.analytics import DashboardAnalyticsOut
from app.services.analytics_service import AnalyticsService
from app.routers.deps import get_current_user

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])

@router.get("/dashboard", response_model=DashboardAnalyticsOut)
def get_dashboard_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return AnalyticsService.get_dashboard_analytics(db=db, user_id=current_user.id)
