# Njia

KCSE/KUCCPS course guidance system for Kenyan students. Njia combines extracted KUCCPS programme data, KCSE grade rules, basket strategy, a 17-question career assessment, and an agentic AI counselor.

## What It Does

- Calculates best-7 KCSE aggregate points.
- Checks degree programme eligibility against extracted KUCCPS requirements and cutoffs.
- Shows cutoff trends and risk bands for programmes.
- Builds a KUCCPS-style basket strategy: stretch, competitive, realistic, and safety.
- Runs a 17-question career assessment inspired by the 80,000 Hours framework.
- Generates a counselor report using a free development provider:
  - `mock` by default.
  - `gemini` when `GEMINI_API_KEY` is configured.
- Prints the final counselor report so it can be saved as PDF from the browser.

## Project Structure

```text
backend/
  app/
    agents/       Agent orchestration for guidance
    llm/          Mock and Gemini counselor providers
    routes/       FastAPI routes
    services/     Grade, eligibility, assessment, basket, and data logic
    models/       Pydantic schemas
  tests/          Backend verification tests

frontend/
  src/
    api/          API client
    components/   React UI components
```

## Backend Setup

Use your Anaconda environment:

```bat
cd /d "C:\Users\Pio Skeff\Documents\KUCCPS PROJECT"
conda activate final
set PYTHONPATH=backend
uvicorn app.main:app --app-dir backend --reload
```

Backend runs at:

```text
http://127.0.0.1:8000
```

API docs:

```text
http://127.0.0.1:8000/docs
```

## Gemini Setup

Do not commit real API keys. Create a fresh Gemini key, then either set it in the terminal:

```bat
set LLM_PROVIDER=gemini
set GEMINI_API_KEY=your_fresh_key_here
set GEMINI_MODEL=gemini-2.5-flash-lite
```

Or create `backend/.env` using `backend/.env.example` as the template.

If Gemini is unavailable, the system falls back to the local mock counselor so the app keeps working.

## Environment Variables

Backend:

```text
LLM_PROVIDER=mock or gemini
GEMINI_API_KEY=only needed when LLM_PROVIDER=gemini
GEMINI_MODEL=gemini-2.5-flash-lite
ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
NJIA_VERSION=0.3.0
```

Frontend:

```text
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## Frontend Setup

In a second terminal:

```bat
cd /d "C:\Users\Pio Skeff\Documents\KUCCPS PROJECT\frontend"
npm run dev -- --port 5173
```

Frontend runs at:

```text
http://127.0.0.1:5173
```

## Run Tests

From the project root:

```bat
conda activate final
set PYTHONPATH=backend
python -m unittest discover backend\tests
```

Build the frontend:

```bat
cd /d "C:\Users\Pio Skeff\Documents\KUCCPS PROJECT\frontend"
npm run build
```

## Deployment Notes

Backend on Render:

1. Create a Render web service from this repository.
2. Keep the root directory as the repo root.
3. Build command:

```text
pip install -r backend/requirements.txt
```

4. Start command:

```text
uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port $PORT
```

5. Set environment variables in Render. Keep `GEMINI_API_KEY` in Render's dashboard, never in Git.

Frontend on Vercel:

1. Set the Vercel project root to `frontend`.
2. Build command:

```text
npm run build
```

3. Output directory:

```text
dist
```

4. Set `VITE_API_BASE_URL` to the Render backend URL.
5. Update backend `ALLOWED_ORIGINS` to include the Vercel URL.

Public deployment check:

```text
GET /api/health
GET /api/config/public
```

## Demo Flow

1. Start backend and frontend.
2. Enter at least 7 KCSE subject grades.
3. Check eligible programmes.
4. Save programmes into the basket.
5. Complete the 17-question career assessment.
6. Generate the Agentic Counselor report.
7. Use Print to save the report as PDF.

## Current Phase Status

- Phase 0: Data extraction baseline.
- Phase 1: KCSE rules engine.
- Phase 2: FastAPI backend.
- Phase 3: React frontend MVP.
- Phase 4: Programme intelligence and cutoff trends.
- Phase 5: Basket strategy advisor.
- Phase 6: 80,000 Hours-style career assessment.
- Phase 7: Agentic counselor with mock and Gemini providers.
- Phase 8: Demo-ready polish, print report, and runbook.
- Phase 9: Deployment readiness, environment config, and production runbook.
