# BriefReady AI — Architecture

## High-Level System Flow

```
React + Vite + Tailwind + Recharts UI
        │  (REST JSON / Multipart Upload / PDF Download)
        ▼
FastAPI Backend (Pydantic Validation + CORS)
        ├── Language Service (English / தமிழ் / Tanglish detection + semantic normalization)
        ├── Requirement Analyzer + Assumption Firewall (Verbatim quote verification)
        ├── Multi-Provider LLM Client (Gemini / OpenAI / Groq / OpenRouter) + Deterministic NLP Engine
        ├── Persistent Memory Engine (project_id scoped TF-IDF + cosine similarity retrieval)
        ├── Clarification Engine (Priority ranking, duplicate prevention, conflict override check)
        ├── Conflict & Scope Diff Engine (Contradiction rules + version snapshots)
        ├── Readiness Validator (Transparent disclosed scoring formula + hard blockers)
        ├── 25-Section Project Guide Generator (Conditional ML + Mermaid diagrams)
        ├── Live Research Service (arXiv API + Semantic Scholar API)
        └── Document Extraction & PDF Export (PyMuPDF, python-docx, Pillow/Tesseract, ReportLab)
        │
        ▼
SQLAlchemy ORM (PostgreSQL w/ pgvector ready; SQLite local dev fallback)
```

## Key Data Isolation Invariant

Every child record (`Requirement`, `ClarificationQuestion`, `ChatMessage`, `MemoryItem`, `Decision`, `ProjectVersion`, `ConflictItem`, `ProjectGuide`) carries a non-nullable indexed `project_id` foreign key with `ON DELETE CASCADE`. Every retrieval query filters by `project_id` before ranking.

## Assumption Firewall

Information is strictly tagged as one of:
- `user_fact` — explicitly quoted verbatim from user input.
- `user_approved` — confirmed by the user during clarification or manual edit.
- `ai_suggestion` — optional recommendation (never silently converted into a fact).
- `unresolved_assumption` — missing or ambiguous information explicitly labelled `To be confirmed`.
