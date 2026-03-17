from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    name: str
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(min_length=6)
    role: str = Field(pattern="^(patient|doctor|admin)$")


class UserOut(UserBase):
    id: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class PatientFeatures(BaseModel):
    age: int = Field(ge=0, le=120)
    gender: str = Field(pattern="^(male|female|other)$")
    systolic_bp: float = Field(ge=60, le=260)
    diastolic_bp: float = Field(ge=30, le=160)
    heart_rate: float = Field(ge=30, le=220)
    cholesterol: float = Field(ge=50, le=500)
    glucose: float = Field(ge=40, le=600)
    bmi: float = Field(ge=10, le=80)
    smoking_status: str
    family_history: bool
    physical_activity_level: str


class PredictionRequest(BaseModel):
    patient_id: Optional[str] = None
    features: PatientFeatures
    diseases: List[str] = Field(default_factory=lambda: ["diabetes", "heart_disease", "hypertension"])
    model_type: Optional[str] = None


class FeatureContribution(BaseModel):
    name: str
    value: float
    impact: float


class DiseasePrediction(BaseModel):
    disease: str
    probability: float
    risk_level: str
    top_features: List[FeatureContribution]


class Recommendation(BaseModel):
    diet: List[str]
    exercise: List[str]
    doctor: List[str]
    prevention: List[str]


class PredictionResponse(BaseModel):
    predictions: List[DiseasePrediction]
    recommendations: Recommendation
    model_info: Dict[str, Any]
    created_at: datetime


class PredictionHistoryItem(BaseModel):
    id: str
    created_at: datetime
    diseases: List[DiseasePrediction]


class AnalyticsOverview(BaseModel):
    total_predictions: int
    by_disease_risk: Dict[str, Dict[str, int]]
    avg_probabilities: Dict[str, float]
    last_30_days_counts: Dict[str, int]


class FeatureImportanceItem(BaseModel):
    disease: str
    features: List[FeatureContribution]

