# Predictive Healthcare Analytics Backend (SQLite / FastAPI)

This backend provides APIs for **Machine Learning in Predictive Healthcare Analytics**:

- Patient data intake
- ML-based disease risk prediction
- Explainability and recommendations
- Prediction history and analytics
- Search API
- Rule-based healthcare chatbot

It is designed to run **locally on Windows** with **no Docker** and **no auth pages**.

---

## 1. Quick start on Windows

From the `backend` folder:

```powershell
cd "C:\Users\hj307\OneDrive\Desktop\research project 2\backend"

python -m venv .venv
.\.venv\Scripts\activate

pip install --upgrade pip
pip install -r requirements.txt

python -m uvicorn app.main:app --reload --port 8000
```

Then open:

- Swagger UI: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

The SQLite database file `health_risk.db` will be created in this folder on first run.

---

## 2. No authentication (MVP)

There is **no login/register** flow required. All endpoints are directly usable from Swagger.

If you want to simulate roles in the future, you can add headers like:

- `x-user-role: doctor`
- `x-user-id: demo-user-1`

but the current MVP does not require them.

---

## 3. Main API endpoints

### Prediction and history

- `POST /api/predict`
  - Body:

```json
{
  "patient_id": null,
  "features": {
    "age": 52,
    "gender": "female",
    "blood_pressure": 132,
    "heart_rate": 72,
    "cholesterol": 210,
    "glucose": 118,
    "bmi": 27.2,
    "smoking_status": "never",
    "family_history": true,
    "physical_activity": "moderate"
  }
}
```

  - Returns:
    - probabilities & risk levels for diabetes / heart disease / hypertension
    - top contributing features
    - recommendation summary
    - prediction id and timestamp

- `GET /api/patients/history`
  - Paginated list of recent predictions for all patients.

- `GET /api/patients/{patient_id}/history`
  - History for one patient.

- `GET /api/predictions/{prediction_id}` *(can be added easily by querying the `Prediction` model)*.

### Analytics

- `GET /api/analytics/overview`
- `GET /api/analytics/disease-distribution`
- `GET /api/analytics/trends`
- `GET /api/analytics/feature-importance`

These return JSON structures ready to be plugged into charts (total counts, risk buckets, time trends, feature importance).

### Search

- `GET /api/search?q=...`
  - Searches across:
    - patients
    - prediction history (disease names)
    - disease names
    - model names

### Chatbot

- `POST /api/chat`

Example body:

```json
{
  "message": "Can you explain my blood pressure and how to improve it?",
  "context": {
    "user_role": "patient"
  }
}
```

If you also include a `last_prediction` object (for example, from `/api/predict`), the chatbot will use it when you ask to “explain my result”.

Response includes:

- `summary`
- `recommendations` (bullet suggestions)
- `warning` (disclaimer: not medical advice)
- `suggested_followups`

---

## 4. Database (SQLite + SQLAlchemy)

- File: `health_risk.db`
- ORM models:
  - `Patient` (`app/models/patient.py`)
  - `Prediction` (`app/models/prediction.py`)

Tables are created automatically on startup (`Base.metadata.create_all`).

No separate `users` table is needed for this MVP.

---

## 5. ML models and training pipeline

Training scripts are in `training/`:

- `prepare_sample_data.py` – generates a synthetic but realistic dataset in `data/raw/synthetic_health.csv` if none exists.
- `train_diabetes.py`
- `train_heart.py`
- `train_hypertension.py`

Each training script:

1. Loads `data/raw/synthetic_health.csv` (or generates it on first run).
2. Builds a preprocessing pipeline with:
   - numeric scaling (`StandardScaler`)
   - categorical encoding (`OneHotEncoder`)
3. Trains a classifier:
   - Diabetes: `LogisticRegression`
   - Heart disease: `RandomForestClassifier`
   - Hypertension: `DecisionTreeClassifier`
4. Evaluates with:
   - accuracy / precision / recall / f1 (printed via `classification_report`)
   - ROC AUC (printed)
5. Saves artifacts into `models/`:
   - `{disease}_model.joblib`
   - `{disease}_preprocessor.joblib`
   - `{disease}_feature_importance.json`

### Running training

Activate your venv and then:

```powershell
cd backend
.\.venv\Scripts\activate

python -m training.prepare_sample_data
python -m training.train_diabetes
python -m training.train_heart
python -m training.train_hypertension
```

After this, the API will use real sklearn models instead of the built‑in heuristic fallback.

---

## 6. Model loading and fallbacks

At API import time:

- `app/ml/loader.py` tries to load each disease model and its preprocessor from `models/`.
- If these files are missing, it **does not crash**:
  - it falls back to `heuristic_fallback.py`, which computes safe, rule-based probabilities and feature importance.

This means:

- You can run the API **immediately after installing requirements**, without any training step.
- When you train models later, the API will automatically start using them on the next restart.

---

## 7. CORS and frontend integration

CORS is enabled for:

- `http://localhost:5173`
- `http://127.0.0.1:5173`

You can adjust this in `app/config.py` (`cors_origins` list).

Your React frontend can call:

- `POST /api/predict` for risk estimation
- `GET /api/analytics/*` for dashboard charts
- `GET /api/patients/history` and `/api/patients/{id}/history` for tables
- `GET /api/search` for command‑palette search
- `POST /api/chat` for the side‑panel health assistant

---

## 8. Helpful commands summary

Create venv and install:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

Run server:

```powershell
python -m uvicorn app.main:app --reload --port 8000
```

Generate synthetic data + train models:

```powershell
python -m training.prepare_sample_data
python -m training.train_diabetes
python -m training.train_heart
python -m training.train_hypertension
```

Then explore everything via `http://localhost:8000/docs`.



SQLite database working,ml prediction, db saved,backend works

model training:
python -m training.prepare_sample_data
python -m training.train_diabetes
python -m training.train_heart
python -m training.train_hypertension


ML preprocessor expects a 2D table (DataFrame), but the backend is sending a Python dictionary, which becomes a 1D object array.