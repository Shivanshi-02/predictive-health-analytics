from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.analytics import (
    AnalyticsOverview,
    DiseaseDistributionItem,
    FeatureImportanceItem,
    TrendsResponse,
)
from app.services.analytics_service import (
    compute_overview,
    disease_distribution,
    feature_importance,
    trends,
)


router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/overview", response_model=AnalyticsOverview)
def overview(db: Session = Depends(get_db)):
    return compute_overview(db)


@router.get("/disease-distribution", response_model=list[DiseaseDistributionItem])
def distribution(db: Session = Depends(get_db)):
    return disease_distribution(db)


@router.get("/trends", response_model=TrendsResponse)
def trends_endpoint(db: Session = Depends(get_db)):
    return trends(db)


@router.get("/feature-importance", response_model=list[FeatureImportanceItem])
def feature_importance_endpoint():
    return feature_importance()

