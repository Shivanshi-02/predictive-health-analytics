from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional, Tuple
import pandas as pd
import joblib
import numpy as np
from sklearn.base import BaseEstimator

from app.ml.feature_config import FEATURE_NAMES
from app.ml.heuristic_fallback import heuristic_probabilities, heuristic_top_features
from app.schemas.prediction import PatientFeatures, DiseasePrediction, FeatureContribution
from app.utils.risk_levels import risk_level

MODEL_DIR = Path(__file__).resolve().parent.parent.parent / "models"


class DiseaseModel:
    def __init__(
        self,
        name: str,
        estimator: Optional[BaseEstimator],
        preprocessor: Optional[BaseEstimator],
        feature_importance: Optional[Dict[str, float]],
    ) -> None:
        self.name = name
        self.estimator = estimator
        self.preprocessor = preprocessor
        self.feature_importance = feature_importance or {}

    def predict_probability(self, features: PatientFeatures) -> float:
        if self.estimator is None or self.preprocessor is None:
            return heuristic_probabilities(features)[self.name]
      #  x_dict = {k: getattr(features, k) for k in FEATURE_NAMES}
        x_dict = {
    "age": features.age,
    "gender": features.gender,
    "blood_pressure": features.blood_pressure,
    "heart_rate": features.heart_rate,
    "cholesterol": features.cholesterol,
    "glucose": features.glucose,
    "bmi": features.bmi,
    "smoking_status": features.smoking_status,
    "family_history": features.family_history,
    "physical_activity": features.physical_activity
}

       # X = self.preprocessor.transform([x_dict])


        # convert dictionary → pandas dataframe
        df = pd.DataFrame([x_dict])

         # apply preprocessing pipeline
        X = df
       
        if hasattr(self.estimator, "predict_proba"):
            proba = self.estimator.predict_proba(X)[0, 1]
        else:
            # Fallback for models without predict_proba
            logits = self.estimator.decision_function(X)
            proba = 1 / (1 + np.exp(-logits[0]))
        return float(proba)

    def explain(self, prob: float) -> Dict[str, float]:
        if self.feature_importance:
            return self.feature_importance
        return heuristic_top_features(self.name)


def _load_single(disease: str) -> DiseaseModel:
    model_path = MODEL_DIR / f"{disease}_model.joblib"
    prep_path = MODEL_DIR / f"{disease}_preprocessor.joblib"
    imp_path = MODEL_DIR / f"{disease}_feature_importance.json"
    estimator: Optional[BaseEstimator] = None
    preprocessor: Optional[BaseEstimator] = None
    feature_importance: Optional[Dict[str, float]] = None

    if model_path.exists() and prep_path.exists():
        estimator = joblib.load(model_path)
        preprocessor = joblib.load(prep_path)
    if imp_path.exists():
        import json

        with imp_path.open("r", encoding="utf-8") as f:
            feature_importance = json.load(f)

    return DiseaseModel(disease, estimator, preprocessor, feature_importance)


def load_all_models() -> Dict[str, DiseaseModel]:
    models = {}
    for disease in ["diabetes", "heart_disease", "hypertension"]:
        models[disease] = _load_single(disease)
    return models


def build_disease_prediction(
    disease: str, model: DiseaseModel, features: PatientFeatures
) -> DiseasePrediction:
    prob = model.predict_probability(features)
    risk = risk_level(prob)
    importances = model.explain(prob)
    total = sum(abs(v) for v in importances.values()) or 1.0
    contributions: list[FeatureContribution] = []
    for feat, val in importances.items():
        contributions.append(
            FeatureContribution(
                feature=feat,
                impact_direction="positive" if val >= 0 else "negative",
                normalized_importance=abs(val) / total,
                explanation=f"{feat.replace('_', ' ').title()} has a "
                f"{'higher' if val >= 0 else 'lower'} contribution to this risk.",
            )
        )
    contributions.sort(key=lambda c: c.normalized_importance, reverse=True)
    return DiseasePrediction(
        disease=disease,
        probability=prob,
        risk_level=risk,
        model_name="ml_model" if model.estimator is not None else "heuristic_fallback",
        top_features=contributions[:5],
    )

