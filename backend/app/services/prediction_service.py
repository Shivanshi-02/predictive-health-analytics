from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy.orm import Session

from app.ml.loader import build_disease_prediction, load_all_models
from app.models.patient import Patient
from app.models.prediction import Prediction
from app.schemas.prediction import (
    DiseasePrediction,
    PredictionOverviewItem,
    PredictionRequest,
    PredictionResponse,
)
from app.services.recommendation_service import build_recommendations

_MODELS = load_all_models()


def ensure_patient(db: Session, request: PredictionRequest) -> Optional[Patient]:
    if request.patient_id is not None:
        return db.get(Patient, request.patient_id)
    # lightweight implicit patient creation for demo
    patient = Patient(
        age=request.features.age,
        gender=request.features.gender,
        name=None,
        external_id=None,
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


def create_prediction(db: Session, request: PredictionRequest) -> PredictionResponse:
    patient = ensure_patient(db, request)
    feats = request.features
    disease_predictions: List[DiseasePrediction] = []
    for disease, model in _MODELS.items():
        disease_predictions.append(build_disease_prediction(disease, model, feats))

    avg_risk = sum(p.probability for p in disease_predictions) / max(len(disease_predictions), 1)
    recs = build_recommendations(disease_predictions)
    created_at = datetime.now(timezone.utc)

    db_obj = Prediction(
        patient_id=patient.id if patient else None,
        created_at=created_at,
        input_features=feats.model_dump(),
        outputs={p.disease: p.model_dump() for p in disease_predictions},
        model_name="health-risk-ensemble",
        notes=None,
        avg_risk=avg_risk,
    )
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)

    confidence_note = (
        "These risk estimates are generated from a demonstration model and should "
        "be interpreted only in conjunction with clinical judgment."
    )

    return PredictionResponse(
        prediction_id=db_obj.id,
        patient_id=db_obj.patient_id,
        created_at=created_at,
        predictions=disease_predictions,
        recommendation_summary=recs,
        confidence_note=confidence_note,
    )


def list_history(
    db: Session, patient_id: Optional[int], skip: int = 0, limit: int = 20
) -> List[PredictionOverviewItem]:
    query = db.query(Prediction)
    if patient_id is not None:
        query = query.filter(Prediction.patient_id == patient_id)
    query = query.order_by(Prediction.created_at.desc()).offset(skip).limit(limit)
    items: List[PredictionOverviewItem] = []
    for p in query.all():
        diseases = {k: v.get("probability", 0.0) for k, v in (p.outputs or {}).items()}
        items.append(
            PredictionOverviewItem(
                id=p.id,
                patient_id=p.patient_id,
                created_at=p.created_at,
                avg_risk=p.avg_risk,
                diseases=diseases,
            )
        )
    return items

