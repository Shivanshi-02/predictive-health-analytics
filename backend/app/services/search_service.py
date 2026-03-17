from typing import List

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.patient import Patient
from app.models.prediction import Prediction
from app.schemas.search import SearchResponse, SearchResultItem


def search(db: Session, q: str) -> SearchResponse:
    term = f"%{q.lower()}%"
    results: List[SearchResultItem] = []

    # Patients
    for p in (
        db.query(Patient)
        .filter(or_(Patient.name.ilike(term), Patient.gender.ilike(term)))
        .limit(20)
        .all()
    ):
        results.append(
            SearchResultItem(
                id=f"patient-{p.id}",
                type="patient",
                label=p.name or f"Patient {p.id}",
                description=f"Age {p.age}, {p.gender}",
            )
        )

    # Predictions
    for pred in db.query(Prediction).order_by(Prediction.created_at.desc()).limit(50).all():
        diseases = ", ".join((pred.outputs or {}).keys())
        if q.lower() in diseases.lower():
            results.append(
                SearchResultItem(
                    id=f"prediction-{pred.id}",
                    type="prediction",
                    label=f"Prediction {pred.id}",
                    description=f"Diseases: {diseases}",
                )
            )

    # Diseases and models (static)
    for disease in ["diabetes", "heart disease", "hypertension"]:
        if q.lower() in disease:
            results.append(
                SearchResultItem(
                    id=f"disease-{disease}",
                    type="disease",
                    label=disease.title(),
                    description="Tracked risk condition",
                )
            )

    for model in ["logistic-regression", "random-forest", "decision-tree", "svm"]:
        if q.lower() in model:
            results.append(
                SearchResultItem(
                    id=f"model-{model}",
                    type="model",
                    label=model.replace("-", " ").title(),
                    description="Trained classifier (per disease)",
                )
            )

    return SearchResponse(query=q, results=results)

