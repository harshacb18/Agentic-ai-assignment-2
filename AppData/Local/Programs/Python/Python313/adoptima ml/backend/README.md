# Adoptima AI Backend

FastAPI service for the Adoptima AI prediction form.

## Run locally

From the workspace root:

```powershell
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

In a second terminal:

```powershell
Set-Location frontend
npm install
npm run dev
```

The frontend is available at `http://localhost:4173`. Requests to `/api/predict`
are proxied to the backend's `/predict` endpoint. Set `VITE_API_URL` when the
frontend needs to call a deployed backend directly.
