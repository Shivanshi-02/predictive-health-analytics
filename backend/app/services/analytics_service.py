from collections import defaultdict
from datetime import datetime
from typing import Dict, List

from sqlalchemy.orm import Session

from app.models.prediction import Prediction
from app.schemas.analytics import (
    AnalyticsOverview,
    DiseaseDistributionItem,
    FeatureImportanceItem,
    TrendsResponse,
    TrendPoint,
)
from app.ml.loader import _load_single


def compute_overview(db: Session) -> AnalyticsOverview:
    total = db.query(Prediction).count()
    avg_prob: Dict[str, float] = defaultdict(float)
    counts: Dict[str, int] = defaultdict(int)
    risk_counts: Dict[str, Dict[str, int]] = defaultdict(lambda: {"Low": 0, "Medium": 0, "High": 0})

    for p in db.query(Prediction).all():
        for disease, payload in (p.outputs or {}).items():
            prob = float(payload.get("probability", 0.0))
            level = payload.get("risk_level", "Low")
            avg_prob[disease] += prob
            counts[disease] += 1
            risk_counts[disease][level] = risk_counts[disease].get(level, 0) + 1

    avg_prob_final: Dict[str, float] = {}
    for disease, total_p in avg_prob.items():
        avg_prob_final[disease] = total_p / max(counts[disease], 1)

    return AnalyticsOverview(
        total_predictions=total,
        avg_probabilities=avg_prob_final,
        by_risk_level=risk_counts,
    )


def disease_distribution(db: Session) -> List[DiseaseDistributionItem]:
    overview = compute_overview(db)
    items: List[DiseaseDistributionItem] = []
    for disease, levels in overview.by_risk_level.items():
        items.append(
            DiseaseDistributionItem(
                disease=disease,
                low=levels.get("Low", 0),
                medium=levels.get("Medium", 0),
                high=levels.get("High", 0),
            )
        )
    return items


def trends(db: Session) -> TrendsResponse:
    by_day: Dict[str, int] = {}
    for p in db.query(Prediction).all():
        day = p.created_at.date().isoformat()
        by_day[day] = by_day.get(day, 0) + 1
    points = [
        TrendPoint(date=day, count=count)
        for day, count in sorted(by_day.items(), key=lambda kv: kv[0])
    ]
    return TrendsResponse(total_by_day=points)


def feature_importance() -> List[FeatureImportanceItem]:
    items: List[FeatureImportanceItem] = []
    for disease in ["diabetes", "heart_disease", "hypertension"]:
        model = _load_single(disease)
        feats = model.feature_importance or {}
        items.append(FeatureImportanceItem(disease=disease, features=feats))
    return items

