from fastapi import APIRouter

from app.schemas.analytics import FeatureImportanceItem
from app.services.analytics_service import feature_importance


router = APIRouter(prefix="/api/models", tags=["models"])


@router.get("/feature-importance", response_model=list[FeatureImportanceItem])
def feature_importance_endpoint() -> list[FeatureImportanceItem]:
    return feature_importance()

