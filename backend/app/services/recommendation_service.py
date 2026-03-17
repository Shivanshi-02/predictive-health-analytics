from typing import List

from app.schemas.prediction import RecommendationSummary, DiseasePrediction


def build_recommendations(predictions: List[DiseasePrediction]) -> RecommendationSummary:
    diet: List[str] = []
    exercise: List[str] = []
    tests: List[str] = []
    doctor: List[str] = []
    habits: List[str] = []

    for p in predictions:
        if p.disease == "diabetes":
            if p.risk_level != "Low":
                diet.append("Prefer high-fiber carbohydrates and limit sugary drinks and desserts.")
                tests.append("Discuss HbA1c and fasting glucose monitoring with your clinician.")
                habits.append("Spread carbohydrate intake evenly across the day.")
        if p.disease == "heart_disease":
            if p.risk_level != "Low":
                diet.append("Adopt a heart-healthy pattern rich in vegetables, fruits, and whole grains.")
                exercise.append("Aim for 150+ minutes of moderate aerobic activity per week.")
                tests.append("Ask whether a lipid panel or additional cardiac risk testing is appropriate.")
                doctor.append("Review chest pain, breathlessness, or reduced exercise tolerance promptly.")
        if p.disease == "hypertension":
            if p.risk_level != "Low":
                diet.append("Reduce added salt and avoid highly processed, high-sodium foods.")
                habits.append("Monitor blood pressure at home if advised and log readings.")
                doctor.append("Share repeated elevated readings with your clinician.")

    if not diet:
        diet.append("Maintain a balanced diet emphasizing whole foods and adequate hydration.")
    if not exercise:
        exercise.append("Incorporate regular movement most days, even in short bouts.")
    if not habits:
        habits.append("Protect sleep, manage stress, and avoid tobacco exposure.")

    # De-duplicate while preserving order
    def uniq(seq: List[str]) -> List[str]:
        seen = set()
        out: List[str] = []
        for item in seq:
            if item not in seen:
                seen.add(item)
                out.append(item)
        return out

    return RecommendationSummary(
        diet=uniq(diet),
        exercise=uniq(exercise),
        tests=uniq(tests),
        doctor=uniq(doctor),
        habits=uniq(habits),
    )

