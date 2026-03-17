from typing import Dict

from app.schemas.prediction import PatientFeatures
from app.utils.risk_levels import risk_level


def heuristic_probabilities(features: PatientFeatures) -> Dict[str, float]:
    """Simple rule-based fallback probabilities for three diseases."""
    probs: Dict[str, float] = {}

    # Diabetes: glucose, BMI, family history
    base = 0.1
    base += max(0.0, (features.glucose - 100) / 300)
    base += max(0.0, (features.bmi - 25) / 40)
    if features.family_history:
        base += 0.1
    probs["diabetes"] = max(0.0, min(base, 0.95))

    # Heart disease: BP, cholesterol, smoking, age
    base = 0.05
    base += max(0.0, (features.blood_pressure - 120) / 200)
    base += max(0.0, (features.cholesterol - 180) / 400)
    if features.smoking_status != "never":
        base += 0.1
    base += max(0.0, (features.age - 50) / 80)
    probs["heart_disease"] = max(0.0, min(base, 0.9))

    # Hypertension: BP, BMI
    base = 0.1
    base += max(0.0, (features.blood_pressure - 120) / 120)
    base += max(0.0, (features.bmi - 25) / 40)
    probs["hypertension"] = max(0.0, min(base, 0.98))

    return probs


def heuristic_top_features(disease: str) -> Dict[str, float]:
    """Very simple importance scores per disease, used when ML models are missing."""
    if disease == "diabetes":
        return {"glucose": 0.5, "bmi": 0.3, "family_history": 0.2}
    if disease == "heart_disease":
        return {"blood_pressure": 0.35, "cholesterol": 0.35, "smoking_status": 0.2, "age": 0.1}
    if disease == "hypertension":
        return {"blood_pressure": 0.6, "bmi": 0.25, "age": 0.15}
    return {}

