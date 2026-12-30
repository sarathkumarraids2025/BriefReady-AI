# BriefReady AI — Deployment Guide

## 1. Database (Managed PostgreSQL)
1. Provision a PostgreSQL instance (e.g., Neon, Supabase, or Render PostgreSQL).
2. Enable `pgvector` extension if you plan to add dense embeddings later.
3. Copy the SQLAlchemy URL: `postgresql+psycopg2://USER:PASS@HOST:5432/DBNAME`.

## 2. Backend (Render)
1. Connect your GitHub repository and set root directory to `BriefReady/backend`.
2. Build command:
   ```
   pip install -r requirements.txt
   ```
3. Start command:
   ```
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
4. Environment variables:
   - `DATABASE_URL` — your managed PostgreSQL connection string
   - `LLM_PROVIDER` — `gemini` | `openai` | `groq` | `openrouter` | `none`
   - `LLM_API_KEY` — your secret provider key (server-side only)
   - `LLM_MODEL` — optional model override
   - `CORS_ORIGINS` — your deployed Vercel frontend URL (comma-separated)
   - `APP_ENV` — `production`

## 3. Frontend (Vercel)
1. Import your GitHub repository and set root directory to `BriefReady/frontend`.
2. Framework preset: **Vite** (`npm run build`, output directory `dist`).
3. Set environment variable:
   - `VITE_API_BASE` — your Render backend URL (e.g., `https://briefready-api.onrender.com`).

> **Note:** Never place `LLM_API_KEY` or `DATABASE_URL` in Vercel frontend environment variables.
