## Predictive Healthcare Analytics – Full Stack App

This repository contains a production-leaning demo app for **“Machine Learning in Predictive Healthcare Analytics”**.

It provides:
- **React + TypeScript + Vite + Tailwind + Recharts** frontend.
- **FastAPI + MongoDB** backend with JWT auth and role-based access.
- **Synthetic ML core** that estimates risk probabilities for *diabetes*, *heart disease*, and *hypertension* and exposes simple explainability.

### High-level features

- Login with roles: `patient`, `doctor`, `admin`.
- Patient form for vitals & lifestyle.
- Risk predictions with **probability, risk level, and top contributing features**.
- Personalized recommendations (diet, exercise, consultation, prevention).
- History per user.
- Analytics dashboard for doctors/admins with aggregated charts & feature importance.

### Running with Docker

Prerequisites:
- Docker & docker-compose installed.

Steps:

```bash
docker-compose up --build
```

- Frontend: `http://localhost:5173`
- Backend (docs): `http://localhost:8000/docs`
- MongoDB: `mongodb://localhost:27017`

### Local development (without Docker)

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev -- --host 0.0.0.0 --port 5173
```

### Demo user

To create a demo user, after the backend is running:

1. Open `http://localhost:8000/docs`.
2. Call `POST /api/auth/register` with:
   - `{ "name": "Demo Doctor", "email": "doctor@example.com", "password": "password123", "role": "doctor" }`
3. Then login from the frontend `/login` page using that email/password.

You can also create a `patient` user for exploring history.

### Architecture (simplified)

- **User Interface (React)**: routes `/login`, `/predict`, `/result`, `/dashboard`, `/history`.
- **API (FastAPI)**:
  - `POST /api/auth/register`
  - `POST /api/auth/login`
  - `POST /api/predict`
  - `GET /api/patients/me/history`
  - `GET /api/analytics/overview`
  - `GET /api/models/feature-importance`
- **ML Layer**: synthetic logistic-style models over core numeric features; structured so real sklearn models can be swapped in later.
- **DB (MongoDB)**: collections `users` and `predictions`.

### Sample “screenshots” (descriptions)

- **Login page**: Centered card on soft slate background, medical-themed accent, inline validation for email/password, helper text with demo credentials.
- **Predict page**: Two-column responsive card with grouped fields (vitals on the left, lifestyle on the right), inline hints under each input, clear “Run prediction” primary button.
- **Result page**: Three cards (one per disease) showing % probability, colored risk badge, progress bar, and a “What influenced this?” list of top features. Below, a recommendation section with four columns (diet, exercise, doctor, prevention).
- **Dashboard page**: KPI cards for total predictions, average risk, tracked diseases; stacked bar chart for risk level distribution; bar chart for average probability; horizontal bar for top feature importance.
- **History page**: Table with date, diseases, and colored risk chips; search bar and pagination controls at the bottom.




py-0
py -3.11 -m venv .venv
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
pip show fastapi

