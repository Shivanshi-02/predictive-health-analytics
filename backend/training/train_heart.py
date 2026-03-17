from __future__ import annotations

from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from training.prepare_sample_data import generate_synthetic_dataset, RAW_DIR

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = PROJECT_ROOT / "models"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def main() -> None:
    csv_path = RAW_DIR / "synthetic_health.csv"
    if not csv_path.exists():
        generate_synthetic_dataset("synthetic_health")
    df = pd.read_csv(csv_path)

    target = "heart_disease"
    X = df.drop(columns=["diabetes", "heart_disease", "hypertension"])
    y = df[target]

    numeric_cols = [
        "age",
        "blood_pressure",
        "heart_rate",
        "cholesterol",
        "glucose",
        "bmi",
    ]
    cat_cols = ["gender", "smoking_status", "family_history", "physical_activity"]

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numeric_cols),
            ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
        ]
    )

    model = RandomForestClassifier(
        n_estimators=200, max_depth=6, random_state=42, class_weight="balanced"
    )

    pipe = Pipeline(steps=[("preprocessor", preprocessor), ("model", model)])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    pipe.fit(X_train, y_train)

    y_pred = pipe.predict(X_test)
    y_proba = pipe.predict_proba(X_test)[:, 1]
    print(classification_report(y_test, y_pred))
    print("ROC AUC:", roc_auc_score(y_test, y_proba))

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(pipe, MODEL_DIR / "heart_disease_model.joblib")
    joblib.dump(pipe.named_steps["preprocessor"], MODEL_DIR / "heart_disease_preprocessor.joblib")

    # Feature importance from RF
    importances = pipe.named_steps["model"].feature_importances_
    n_num = len(numeric_cols)
    num_importances = importances[:n_num]
    importance = {name: float(val) for name, val in zip(numeric_cols, num_importances)}

    import json

    with (MODEL_DIR / "heart_disease_feature_importance.json").open(
        "w", encoding="utf-8"
    ) as f:
        json.dump(importance, f, indent=2)


if __name__ == "__main__":
    main()

