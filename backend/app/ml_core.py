from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np

from .schemas import DiseasePrediction, FeatureContribution, PatientFeatures, Recommendation


NUMERIC_FEATURES = [
    "age",
    "systolic_bp",
    "diastolic_bp",
    "heart_rate",
    "cholesterol",
    "glucose",
    "bmi",
]


@dataclass
class SyntheticDiseaseModel:
    name: str
    weights: Dict[str, float]
    bias: float

    def predict_proba(self, features: PatientFeatures) -> Tuple[float, List[FeatureContribution]]:
        x = np.array([getattr(features, f) for f in NUMERIC_FEATURES], dtype=float)
        w = np.array([self.weights.get(f, 0.0) for f in NUMERIC_FEATURES], dtype=float)
        linear = float(np.dot(x, w) + self.bias)
        prob = float(1.0 / (1.0 + np.exp(-linear)))

        contributions: List[FeatureContribution] = []
        for i, fname in enumerate(NUMERIC_FEATURES):
            impact = float(x[i] * w[i])
            contributions.append(
                FeatureContribution(
                    name=fname,
                    value=float(x[i]),
                    impact=impact,
                )
            )
        contributions.sort(key=lambda c: abs(c.impact), reverse=True)
        return prob, contributions


DISEASE_MODELS: Dict[str, SyntheticDiseaseModel] = {
    "diabetes": SyntheticDiseaseModel(
        name="diabetes",
        weights={
            "age": 0.01,
            "systolic_bp": 0.01,
            "diastolic_bp": 0.005,
            "heart_rate": 0.002,
            "cholesterol": 0.008,
            "glucose": 0.03,
            "bmi": 0.02,
        },
        bias=-10.0,
    ),
    "heart_disease": SyntheticDiseaseModel(
        name="heart_disease",
        weights={
            "age": 0.015,
            "systolic_bp": 0.015,
            "diastolic_bp": 0.01,
            "heart_rate": 0.005,
            "cholesterol": 0.012,
            "glucose": 0.01,
            "bmi": 0.015,
        },
        bias=-11.0,
    ),
    "hypertension": SyntheticDiseaseModel(
        name="hypertension",
        weights={
            "age": 0.02,
            "systolic_bp": 0.04,
            "diastolic_bp": 0.03,
            "heart_rate": 0.003,
            "cholesterol": 0.005,
            "glucose": 0.008,
            "bmi": 0.01,
        },
        bias=-12.0,
    ),
}


def risk_level_from_probability(prob: float) -> str:
    if prob < 0.33:
        return "Low"
    if prob < 0.66:
        return "Medium"
    return "High"


def generate_recommendations(predictions: List[DiseasePrediction]) -> Recommendation:
    diet: List[str] = []
    exercise: List[str] = []
    doctor: List[str] = []
    prevention: List[str] = []

    for pred in predictions:
        if pred.disease == "diabetes":
            if pred.risk_level in {"Medium", "High"}:
                diet.append("Reduce intake of refined sugars and processed carbohydrates.")
                exercise.append("Aim for at least 150 minutes of moderate exercise per week.")
                doctor.append("Consider consulting an endocrinologist for further evaluation.")
        if pred.disease == "heart_disease":
            if pred.risk_level in {"Medium", "High"}:
                diet.append("Adopt a heart-healthy diet rich in fruits, vegetables, and whole grains.")
                exercise.append("Incorporate regular aerobic exercises like brisk walking or cycling.")
                doctor.append("Discuss your cardiovascular risk with a cardiologist or primary doctor.")
        if pred.disease == "hypertension":
            if pred.risk_level in {"Medium", "High"}:
                diet.append("Limit sodium intake and avoid heavily salted or processed foods.")
                exercise.append("Practice stress-reduction techniques and regular physical activity.")
                doctor.append("Monitor blood pressure regularly and consult a physician if elevated.")

    if not diet:
        prevention.append("Maintain a balanced diet, regular exercise, and routine health check-ups.")
    else:
        prevention.append("Continue regular follow-up with your healthcare provider as advised.")

    return Recommendation(
        diet=list(dict.fromkeys(diet)),
        exercise=list(dict.fromkeys(exercise)),
        doctor=list(dict.fromkeys(doctor)),
        prevention=list(dict.fromkeys(prevention)),
    )

