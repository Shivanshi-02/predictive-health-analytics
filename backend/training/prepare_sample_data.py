from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"


def generate_synthetic_dataset(name: str, n: int = 2000) -> Path:
    rng = np.random.default_rng(42)

    age = rng.integers(30, 80, size=n)
    gender = rng.choice(["male", "female"], size=n)
    blood_pressure = rng.normal(128, 18, size=n).clip(80, 220)
    heart_rate = rng.normal(72, 10, size=n).clip(45, 120)
    cholesterol = rng.normal(200, 35, size=n).clip(120, 320)
    glucose = rng.normal(110, 35, size=n).clip(70, 260)
    bmi = rng.normal(27, 4, size=n).clip(18, 40)
    smoking_status = rng.choice(["never", "former", "current"], size=n, p=[0.6, 0.25, 0.15])
    family_history = rng.choice([0, 1], size=n, p=[0.7, 0.3])
    physical_activity = rng.choice(["low", "moderate", "high"], size=n, p=[0.4, 0.4, 0.2])

    # Risk scores
    diabetes_score = (
        (glucose - 110) / 40
        + (bmi - 27) / 4
        + family_history * 1.5
        + (age - 50) / 15
    )
    heart_score = (
        (blood_pressure - 125) / 20
        + (cholesterol - 200) / 40
        + (smoking_status == "current") * 2.0
        + (age - 50) / 10
    )
    hyper_score = (blood_pressure - 125) / 15 + (bmi - 27) / 3 + (age - 50) / 10

    def logistic(x):
        return 1 / (1 + np.exp(-x))

    diabetes_prob = logistic(diabetes_score * 0.6)
    heart_prob = logistic(heart_score * 0.5)
    hyper_prob = logistic(hyper_score * 0.6)

    diabetes_label = rng.binomial(1, diabetes_prob)
    heart_label = rng.binomial(1, heart_prob)
    hyper_label = rng.binomial(1, hyper_prob)

    df = pd.DataFrame(
        {
            "age": age,
            "gender": gender,
            "blood_pressure": blood_pressure,
            "heart_rate": heart_rate,
            "cholesterol": cholesterol,
            "glucose": glucose,
            "bmi": bmi,
            "smoking_status": smoking_status,
            "family_history": family_history,
            "physical_activity": physical_activity,
            "diabetes": diabetes_label,
            "heart_disease": heart_label,
            "hypertension": hyper_label,
        }
    )

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RAW_DIR / f"{name}.csv"
    df.to_csv(out_path, index=False)
    return out_path


if __name__ == "__main__":
    path = generate_synthetic_dataset("synthetic_health")
    print("Generated synthetic dataset at", path)

