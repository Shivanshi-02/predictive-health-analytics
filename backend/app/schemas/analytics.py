from typing import Dict, List
from pydantic import BaseModel


class AnalyticsOverview(BaseModel):
    total_predictions: int
    avg_probabilities: Dict[str, float]
    by_risk_level: Dict[str, Dict[str, int]]


class DiseaseDistributionItem(BaseModel):
    disease: str
    low: int
    medium: int
    high: int


class TrendPoint(BaseModel):
    date: str
    count: int


class TrendsResponse(BaseModel):
    total_by_day: List[TrendPoint]


class FeatureImportanceItem(BaseModel):
    disease: str
    features: Dict[str, float]

