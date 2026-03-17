from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class PatientFeatures(BaseModel):
    age: int = Field(ge=0, le=120)
    gender: str
    blood_pressure: float = Field(ge=50, le=260)
    heart_rate: float = Field(ge=30, le=220)
    cholesterol: float = Field(ge=50, le=500)
    glucose: float = Field(ge=40, le=600)
    bmi: float = Field(ge=10, le=80)
    smoking_status: str
    family_history: bool
    physical_activity: str


class PredictionRequest(BaseModel):
    patient_id: Optional[int] = None
    features: PatientFeatures


class FeatureContribution(BaseModel):
    feature: str
    impact_direction: str
    normalized_importance: float
    explanation: str


class DiseasePrediction(BaseModel):
    disease: str
    probability: float
    risk_level: str
    model_name: str
    top_features: List[FeatureContribution]


class RecommendationSummary(BaseModel):
    diet: List[str]
    exercise: List[str]
    tests: List[str]
    doctor: List[str]
    habits: List[str]


class PredictionResponse(BaseModel):
    prediction_id: int
    patient_id: Optional[int]
    created_at: datetime
    predictions: List[DiseasePrediction]
    recommendation_summary: RecommendationSummary
    confidence_note: str


class PredictionOverviewItem(BaseModel):
    id: int
    patient_id: Optional[int]
    created_at: datetime
    avg_risk: Optional[float] = None
    diseases: Dict[str, float]

    class Config:
        from_attributes = True

