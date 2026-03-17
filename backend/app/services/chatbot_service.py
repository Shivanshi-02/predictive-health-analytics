from typing import List, Optional

from app.schemas.chat import ChatRequest, ChatResponse


def _contains_any(text: str, keywords: List[str]) -> bool:
    t = text.lower()
    return any(k in t for k in keywords)


def handle_chat(req: ChatRequest) -> ChatResponse:
    msg = req.message.strip()
    lower = msg.lower()
    last_pred = (req.context or {}).last_prediction if req.context else None

    summary = ""
    recommendations: List[str] = []
    followups: List[str] = []

    if "explain" in lower and "result" in lower and last_pred:
        parts = []
        for p in last_pred.get("predictions", []):
            disease = p.get("disease", "").replace("_", " ")
            prob = round(float(p.get("probability", 0.0)) * 100)
            level = p.get("risk_level", "Low")
            parts.append(f"{disease}: about {prob}% ({level} risk)")
        summary = "Here is a high-level summary of your latest estimated risks:\n- " + "\n- ".join(parts)
        recommendations.append(
            "Focus first on conditions labeled Medium or High risk, and discuss them with your clinician."
        )
        recommendations.append(
            "Use these estimates as a prompt for questions, not as a definitive diagnosis."
        )
        followups.append(
            "Ask your clinician which lifestyle changes or tests are most relevant for your top risks."
        )
    elif _contains_any(lower, ["bp", "blood pressure", "hypertension"]):
        summary = (
            "Blood pressure reflects how much force your blood exerts on artery walls. "
            "Persistently high values increase the chance of heart, brain, and kidney problems."
        )
        recommendations.extend(
            [
                "Reduce sodium from processed foods and restaurant meals where possible.",
                "Incorporate regular aerobic activity such as brisk walking on most days.",
                "Avoid tobacco and limit excessive alcohol intake."
            ]
        )
        followups.append(
            "If you see repeated readings above your target, share a log of home measurements with your clinician."
        )
    elif _contains_any(lower, ["glucose", "diabetes", "sugar"]):
        summary = (
            "Glucose values give a snapshot of how your body handles sugar. Repeatedly high readings "
            "may indicate increased diabetes risk or difficulty regulating blood sugar."
        )
        recommendations.extend(
            [
                "Favor high-fiber carbohydrates (vegetables, beans, whole grains) over sugary drinks and snacks.",
                "Avoid very large single meals that cause big glucose spikes.",
                "Pair carbohydrates with protein or healthy fats to slow absorption."
            ]
        )
        followups.append(
            "Ask your clinician whether longer-term tests like HbA1c or an oral glucose tolerance test are appropriate."
        )
    elif _contains_any(lower, ["cholesterol", "heart", "cardio"]):
        summary = (
            "Cholesterol and related lipids, combined with blood pressure, smoking, and age, "
            "contribute to long-term heart and vascular risk."
        )
        recommendations.extend(
            [
                "Emphasize a diet rich in vegetables, fruits, whole grains, and unsalted nuts.",
                "Keep trans fats minimal and limit foods very high in saturated fat.",
                "Stay active and avoid tobacco exposure."
            ]
        )
        followups.append(
            "Discuss with your clinician whether a full lipid panel or additional imaging (like coronary calcium scoring) is indicated."
        )
    elif _contains_any(lower, ["bmi", "weight"]):
        summary = (
            "BMI is a rough screening tool for body size. It can relate to cardiometabolic risk, "
            "but does not capture muscle mass, fat distribution, or overall fitness."
        )
        recommendations.extend(
            [
                "Focus on gradual, sustainable nutrition changes instead of rapid diets.",
                "Prioritize regular movement and strength-building activities.",
                "Track trends over months rather than fixating on single measurements."
            ]
        )
        followups.append(
            "Ask your clinician which targets and measurements (waist, fitness, labs) are most relevant for you."
        )
    elif _contains_any(lower, ["exercise", "activity", "workout"]):
        summary = "Regular activity supports blood pressure, glucose control, mood, and sleep."
        recommendations.extend(
            [
                "Aim for at least 150 minutes of moderate activity per week, broken into manageable chunks.",
                "Include strength training 2–3 times per week if it is safe for you.",
                "Start small and progress gradually if you have been inactive."
            ]
        )
        followups.append(
            "Confirm with your clinician what types and intensities of exercise are safe for your current health."
        )
    elif _contains_any(lower, ["diet", "food", "eat", "nutrition"]):
        summary = "Nutrition patterns over time have a strong impact on blood pressure, cholesterol, and glucose."
        recommendations.extend(
            [
                "Center most meals on vegetables, lean proteins, whole grains, and unsweetened beverages.",
                "Limit ultra-processed snacks and sugary drinks to occasional use.",
                "Plan meals and snacks ahead to reduce last-minute choices when tired or stressed."
            ]
        )
        followups.append(
            "Ask whether a referral to a registered dietitian would be useful for a personalized plan."
        )
    else:
        summary = (
            "I can help put risk estimates and health metrics into plain language and suggest discussion points "
            "for your next appointment."
        )
        recommendations.extend(
            [
                "Ask about a specific metric like blood pressure, glucose, cholesterol, or BMI.",
                "Request a walkthrough of how to interpret Low, Medium, or High risk labels.",
                "Write down questions you want to take to your clinician."
            ]
        )
        followups.append("Bring printouts or screenshots of your results to your clinical visits.")

    warning = (
        "This assistant provides general educational information only and is **not medical advice**. "
        "Always confirm decisions with a qualified clinician who knows your full history."
    )

    return ChatResponse(
        summary=summary,
        recommendations=recommendations,
        warning=warning,
        suggested_followups=followups,
    )

