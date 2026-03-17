from datetime import datetime, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Depends

from .db import get_db
from .ml_core import DISEASE_MODELS, generate_recommendations, risk_level_from_probability
from .schemas import (
    AnalyticsOverview,
    DiseasePrediction,
    FeatureContribution,
    FeatureImportanceItem,
    PredictionHistoryItem,
    PredictionRequest,
    PredictionResponse,
)
from .security import get_current_user, role_required


router = APIRouter(prefix="/api", tags=["prediction"])


@router.post("/predict", response_model=PredictionResponse)
async def predict(
    payload: PredictionRequest,
    current_user: dict = Depends(get_current_user),
):
    db = get_db()
    now = datetime.now(timezone.utc)

    requested = [d for d in payload.diseases if d in DISEASE_MODELS]
    if not requested:
        requested = list(DISEASE_MODELS.keys())

    predictions: List[DiseasePrediction] = []
    model_info: Dict[str, Any] = {"model_type": payload.model_type or "synthetic_logistic"}

    for disease in requested:
        model = DISEASE_MODELS[disease]
        prob, contributions = model.predict_proba(payload.features)
        risk_level = risk_level_from_probability(prob)
        top_features: List[FeatureContribution] = contributions[:5]
        predictions.append(
            DiseasePrediction(
                disease=disease,
                probability=prob,
                risk_level=risk_level,
                top_features=top_features,
            )
        )

    recommendations = generate_recommendations(predictions)

    record = {
        "user_id": current_user.get("sub"),
        "patient_id": payload.patient_id,
        "created_at": now,
        "features": payload.features.model_dump(),
        "predictions": [p.model_dump() for p in predictions],
        "model_info": model_info,
    }
    db_doc = await db.predictions.insert_one(record)

    model_info["prediction_id"] = str(db_doc.inserted_id)

    return PredictionResponse(
        predictions=predictions,
        recommendations=recommendations,
        model_info=model_info,
        created_at=now,
    )


@router.get("/patients/me/history", response_model=List[PredictionHistoryItem])
async def my_history(current_user: dict = Depends(get_current_user)):
    db = get_db()
    cursor = (
        db.predictions.find({"user_id": current_user.get("sub")})
        .sort("created_at", -1)
        .limit(200)
    )
    items: List[PredictionHistoryItem] = []
    async for doc in cursor:
        items.append(
            PredictionHistoryItem(
                id=str(doc["_id"]),
                created_at=doc["created_at"],
                diseases=[DiseasePrediction(**p) for p in doc["predictions"]],
            )
        )
    return items


@router.get("/analytics/overview", response_model=AnalyticsOverview, dependencies=[Depends(role_required("doctor", "admin"))])
async def analytics_overview():
    db = get_db()
    total = await db.predictions.count_documents({})
    by_disease_risk: Dict[str, Dict[str, int]] = {}
    avg_probabilities_accum: Dict[str, float] = {}
    avg_probabilities_counts: Dict[str, int] = {}
    last_30_days_counts: Dict[str, int] = {}

    async for doc in db.predictions.find({}):
        created_at = doc["created_at"]
        day_key = created_at.date().isoformat()
        last_30_days_counts[day_key] = last_30_days_counts.get(day_key, 0) + 1

        for p in doc["predictions"]:
            disease = p["disease"]
            risk_level = p["risk_level"]
            prob = float(p["probability"])
            by_disease_risk.setdefault(disease, {})[risk_level] = by_disease_risk.setdefault(disease, {}).get(
                risk_level, 0
            ) + 1
            avg_probabilities_accum[disease] = avg_probabilities_accum.get(disease, 0.0) + prob
            avg_probabilities_counts[disease] = avg_probabilities_counts.get(disease, 0) + 1

    avg_probabilities: Dict[str, float] = {}
    for disease, total_prob in avg_probabilities_accum.items():
        avg_probabilities[disease] = total_prob / max(avg_probabilities_counts.get(disease, 1), 1)

    return AnalyticsOverview(
        total_predictions=total,
        by_disease_risk=by_disease_risk,
        avg_probabilities=avg_probabilities,
        last_30_days_counts=last_30_days_counts,
    )


@router.get("/models/feature-importance", response_model=List[FeatureImportanceItem])
async def feature_importance(
    _: dict = Depends(role_required("doctor", "admin")),
):
    items: List[FeatureImportanceItem] = []
    for disease, model in DISEASE_MODELS.items():
        feats = [
            FeatureContribution(name=f, value=0.0, impact=w)
            for f, w in model.weights.items()
        ]
        feats.sort(key=lambda c: abs(c.impact), reverse=True)
        items.append(
            FeatureImportanceItem(
                disease=disease,
                features=feats[:10],
            )
        )
    return items

