from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.prediction import Prediction
from app.schemas.prediction import (
    PredictionOverviewItem,
    PredictionRequest,
    PredictionResponse,
)
from app.services.prediction_service import create_prediction, list_history


router = APIRouter(prefix="/api", tags=["predict"])


@router.post("/predict", response_model=PredictionResponse)
def predict(payload: PredictionRequest, db: Session = Depends(get_db)):
    return create_prediction(db, payload)


@router.get("/patients/history")
def history_all(skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    return list_history(db, patient_id=None, skip=skip, limit=limit)


@router.get("/patients/{patient_id}/history")
def history_patient(patient_id: int, skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    return list_history(db, patient_id=patient_id, skip=skip, limit=limit)


@router.get("/predictions/{prediction_id}", response_model=PredictionOverviewItem)
def get_prediction(prediction_id: int, db: Session = Depends(get_db)):
    obj = db.get(Prediction, prediction_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Prediction not found")
    diseases = {k: v.get("probability", 0.0) for k, v in (obj.outputs or {}).items()}
    return PredictionOverviewItem(
        id=obj.id,
        patient_id=obj.patient_id,
        created_at=obj.created_at,
        avg_risk=obj.avg_risk,
        diseases=diseases,
    )

