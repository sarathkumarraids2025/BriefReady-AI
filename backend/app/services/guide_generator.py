"""Accurate 25-Section Project Guide Generator (English, Tamil, Tanglish).

Rules enforced:
- Uses ONLY actual project requirements, confirmed decisions, and unresolved items.
- Never recommends ML/DL models or datasets for ordinary websites or CRUD apps.
- Never invents APIs, research papers, dataset sizes, or URLs.
- Clearly separates Confirmed Decisions, AI Recommendations, and Unresolved Assumptions.
- Tailors REST API endpoints, DB tables, security, frontend/backend design to actual project features.
"""

from __future__ import annotations

from typing import Any, Dict, List

from app.models import ClarificationQuestion, ConflictItem, Decision, Project, Requirement


SECTION_TITLES = {
    "en": {
        "1_project_overview": "1. Project Overview",
        "2_problem_statement": "2. Problem Statement",
        "3_project_objectives": "3. Project Objectives",
        "4_target_users": "4. Target Users",
        "5_functional_requirements": "5. Functional Requirements",
        "6_non_functional_requirements": "6. Non-Functional Requirements",
        "7_confirmed_requirements": "7. Confirmed Requirements & Decisions",
        "8_unresolved_requirements": "8. Unresolved Requirements & Open Questions",
        "9_recommended_tech_stack": "9. Recommended Technology Stack",
        "10_system_architecture": "10. System Architecture",
        "11_frontend_design": "11. Frontend Design",
        "12_backend_design": "12. Backend Design",
        "13_database_design": "13. Database Design",
        "14_folder_and_file_structure": "14. Folder and File Structure",
        "15_api_design": "15. API Design",
        "16_ai_ml_model_recommendations": "16. AI/ML Model Recommendations",
        "17_dataset_recommendations": "17. Dataset Recommendations",
        "18_research_paper_recommendations": "18. Research Paper Recommendations",
        "19_workflow_diagrams": "19. Workflow Diagrams",
        "20_implementation_roadmap": "20. Implementation Roadmap",
        "21_development_steps": "21. Development Steps",
        "22_testing_strategy": "22. Testing Strategy",
        "23_deployment_guide": "23. Deployment Guide",
        "24_security_considerations": "24. Security Considerations",
        "25_risks_and_limitations": "25. Risks and Limitations",
    },
    "ta": {
        "1_project_overview": "1. திட்டக் கண்ணோட்டம்",
        "2_problem_statement": "2. சிக்கல் விளக்கம்",
        "3_project_objectives": "3. திட்ட நோக்கங்கள்",
        "4_target_users": "4. இலக்கு பயனர்கள்",
        "5_functional_requirements": "5. செயல்பாட்டுத் தேவைகள்",
        "6_non_functional_requirements": "6. செயல்பாடல்லாத தேவைகள்",
        "7_confirmed_requirements": "7. உறுதிப்படுத்தப்பட்ட தேவைகள் மற்றும் முடிவுகள்",
        "8_unresolved_requirements": "8. தீர்க்கப்படாத தேவைகள் மற்றும் கேள்விகள்",
        "9_recommended_tech_stack": "9. பரிந்துரைக்கப்பட்ட தொழில்நுட்பங்கள்",
        "10_system_architecture": "10. அமைப்புக் கட்டமைப்பு (System Architecture)",
        "11_frontend_design": "11. முன்பக்க வடிவமைப்பு (Frontend Design)",
        "12_backend_design": "12. பின்பக்க வடிவமைப்பு (Backend Design)",
        "13_database_design": "13. தரவுத்தள வடிவமைப்பு (Database Design)",
        "14_folder_and_file_structure": "14. கோப்புறை மற்றும் கோப்பு அமைப்பு",
        "15_api_design": "15. API வடிவமைப்பு",
        "16_ai_ml_model_recommendations": "16. AI/ML மாதிரி பரிந்துரைகள்",
        "17_dataset_recommendations": "17. தரவுத்தொகுப்பு (Dataset) பரிந்துரைகள்",
        "18_research_paper_recommendations": "18. ஆய்வுக் கட்டுரை பரிந்துரைகள்",
        "19_workflow_diagrams": "19. பணிப்பாய்வு வரைபடங்கள் (Workflow Diagrams)",
        "20_implementation_roadmap": "20. செயல்படுத்தல் காலத்திட்டம் (Roadmap)",
        "21_development_steps": "21. உருவாக்கப் படிகள்",
        "22_testing_strategy": "22. சோதனை உத்தி (Testing Strategy)",
        "23_deployment_guide": "23. வெளியீட்டு வழிகாட்டி (Deployment Guide)",
        "24_security_considerations": "24. பாதுகாப்பு பரிசீலனைகள்",
        "25_risks_and_limitations": "25. அபாயங்கள் மற்றும் வரம்புகள்",
    },
    "tanglish": {
        "1_project_overview": "1. Project Overview",
        "2_problem_statement": "2. Problem Statement",
        "3_project_objectives": "3. Project Objectives",
        "4_target_users": "4. Target Users",
        "5_functional_requirements": "5. Functional Requirements",
        "6_non_functional_requirements": "6. Non-Functional Requirements",
        "7_confirmed_requirements": "7. Confirmed Requirements & Decisions",
        "8_unresolved_requirements": "8. Unresolved Requirements & Open Questions",
        "9_recommended_tech_stack": "9. Recommended Tech Stack",
        "10_system_architecture": "10. System Architecture",
        "11_frontend_design": "11. Frontend Design",
        "12_backend_design": "12. Backend Design",
        "13_database_design": "13. Database Design",
        "14_folder_and_file_structure": "14. Folder & File Structure",
        "15_api_design": "15. API Design",
        "16_ai_ml_model_recommendations": "16. AI/ML Model Recommendations",
        "17_dataset_recommendations": "17. Dataset Recommendations",
        "18_research_paper_recommendations": "18. Research Paper Recommendations",
        "19_workflow_diagrams": "19. Workflow Diagrams",
        "20_implementation_roadmap": "20. Implementation Roadmap",
        "21_development_steps": "21. Development Steps",
        "22_testing_strategy": "22. Testing Strategy",
        "23_deployment_guide": "23. Deployment Guide",
        "24_security_considerations": "24. Security Considerations",
        "25_risks_and_limitations": "25. Risks & Limitations",
    },
}


def _feature_flags(requirements: List[Requirement], project: Project) -> Dict[str, bool]:
    blob = " ".join(r.title.lower() + " " + r.description.lower() for r in requirements) + f" {project.domain.lower()}"
    return {
        "auth": any(w in blob for w in ("login", "auth", "register", "credential", "account", "role")),
        "payment": any(w in blob for w in ("payment", "checkout", "razorpay", "stripe", "upi", "pay")),
        "catalog": any(w in blob for w in ("product", "marketplace", "e-commerce", "shop", "agriculture", "crop", "listing")),
        "order": any(w in blob for w in ("order", "cart", "checkout")),
        "booking": any(w in blob for w in ("booking", "appointment", "schedule")),
        "chat": any(w in blob for w in ("chat", "message", "messaging")),
        "upload": any(w in blob for w in ("upload", "document", "file", "pdf")),
        "admin": any(w in blob for w in ("admin", "moderation", "approval")),
        "ml": bool(project.needs_ml),
    }


def _build_stack(project: Project, flags: Dict[str, bool]) -> Dict[str, Any]:
    constraints = list(project.tech_constraints or [])
    stack = {
        "frontend": "React.js + Vite + Tailwind CSS (fast responsive UI with reusable components and easy mobile layout)",
        "backend": "Python + FastAPI + Pydantic (strict input validation, automatic OpenAPI docs, clean async support)",
        "database": "PostgreSQL (reliable ACID relational integrity for structured records; SQLite acceptable only for local dev)",
        "deployment": "Vercel (frontend CDN) + Render (backend API) + Managed PostgreSQL",
    }
    if flags["auth"]:
        stack["authentication"] = "HTTP-only session cookies or JWT + Argon2/bcrypt password hashing (never store plain-text passwords)"
    if flags["payment"]:
        stack["payments"] = "Gateway NOT assumed — lock chosen provider (e.g., Razorpay/Stripe) before integrating SDK & webhooks"
    if flags["ml"]:
        stack["ml_runtime"] = "scikit-learn (tabular baseline) / PyTorch only if deep learning is justified by real data"
    stack["recommendation_status"] = (
        f"User constraints honored: {', '.join(constraints)}. Other entries are AI recommendations."
        if constraints
        else "AI Recommendation only — no mandatory tech stack was locked by the user."
    )
    return stack


def _build_db_design(flags: Dict[str, bool]) -> List[Dict[str, Any]]:
    tables: List[Dict[str, Any]] = []
    if flags["auth"] or flags["catalog"] or flags["booking"] or flags["order"]:
        tables.append({"table": "users", "columns": ["id (PK)", "name", "email (UNIQUE)", "password_hash", "role", "created_at"], "note": "Accounts, credentials, and role-based access"})
    if flags["catalog"]:
        tables.append({"table": "listings", "columns": ["id (PK)", "owner_id (FK users)", "title", "category", "price", "quantity", "status", "created_at"], "note": "Products or marketplace listings"})
    if flags["order"]:
        tables.append({"table": "orders", "columns": ["id (PK)", "buyer_id (FK users)", "total_amount", "status", "created_at"], "note": "Customer order lifecycle"})
    if flags["payment"]:
        tables.append({"table": "payments", "columns": ["id (PK)", "order_id (FK orders)", "provider (TBD)", "provider_ref", "amount", "status", "verified_at"], "note": "Verified payment webhook receipts"})
    if flags["booking"]:
        tables.append({"table": "appointments", "columns": ["id (PK)", "user_id (FK users)", "provider_id (FK users)", "scheduled_at", "status"], "note": "Scheduling & booking records"})
    if flags["chat"]:
        tables.append({"table": "messages", "columns": ["id (PK)", "thread_id", "sender_id (FK users)", "content", "created_at"], "note": "Persistent conversation history"})
    if not tables:
        tables.append({"table": "records", "columns": ["id (PK)", "title", "payload_json", "status", "created_at"], "note": "Placeholder entity — refine once core Website Purpose & Features are confirmed"})
    return tables


def _build_api_design(flags: Dict[str, bool]) -> List[Dict[str, str]]:
    apis = [{"method": "GET", "path": "/api/health", "purpose": "Service and database health probe"}]
    if flags["auth"]:
        apis.extend([
            {"method": "POST", "path": "/api/auth/register", "purpose": "Validate input, hash password, create user"},
            {"method": "POST", "path": "/api/auth/login", "purpose": "Authenticate credentials and issue secure session/token"},
            {"method": "GET", "path": "/api/auth/me", "purpose": "Fetch current authenticated user profile"},
        ])
    if flags["catalog"]:
        apis.extend([
            {"method": "GET", "path": "/api/listings", "purpose": "List/search/filter items with pagination"},
            {"method": "POST", "path": "/api/listings", "purpose": "Create listing (authorized role only)"},
        ])
    if flags["order"]:
        apis.extend([
            {"method": "POST", "path": "/api/orders", "purpose": "Create order from validated cart/items"},
            {"method": "GET", "path": "/api/orders/{id}", "purpose": "Read order status for authorized owner"},
        ])
    if flags["payment"]:
        apis.append({"method": "POST", "path": "/api/payments/webhook", "purpose": "Verify gateway signature and mark payment confirmed"})
    if flags["booking"]:
        apis.extend([
            {"method": "GET", "path": "/api/appointments", "purpose": "List upcoming appointments"},
            {"method": "POST", "path": "/api/appointments", "purpose": "Book appointment slot with conflict check"},
        ])
    if flags["ml"]:
        apis.append({"method": "POST", "path": "/api/predict", "purpose": "Run validated model inference on structured inputs"})
    if len(apis) == 1:
        apis.append({"method": "TBD", "path": "/api/resources", "purpose": "Specific business endpoints depend on confirmed Website Purpose & Core Features"})
    return apis


def _build_folder_structure(project: Project, flags: Dict[str, bool]) -> List[Dict[str, str]]:
    slug = "".join(c if c.isalnum() else "_" for c in (project.name or "project").lower()).strip("_")[:28] or "project"
    files = [
        {"path": f"{slug}/frontend/src/App.jsx", "purpose": "Root layout, routing, theme, and state shell"},
        {"path": f"{slug}/frontend/src/pages/", "purpose": "Screens matching confirmed Version 1 page list"},
        {"path": f"{slug}/frontend/src/components/", "purpose": "Reusable UI components, forms, and cards"},
        {"path": f"{slug}/frontend/src/api/client.js", "purpose": "Centralized REST API wrapper with error handling"},
        {"path": f"{slug}/backend/app/main.py", "purpose": "FastAPI application entry point & route wiring"},
        {"path": f"{slug}/backend/app/database.py", "purpose": "Database engine, session lifecycle, and migrations"},
        {"path": f"{slug}/backend/app/models.py", "purpose": "ORM schema definitions matching Database Design"},
        {"path": f"{slug}/backend/app/schemas.py", "purpose": "Pydantic input/output validation schemas"},
        {"path": f"{slug}/backend/app/services/", "purpose": "Isolated domain logic separated from route handlers"},
        {"path": f"{slug}/tests/", "purpose": "Automated unit & integration test suite"},
        {"path": f"{slug}/.env.example", "purpose": "Documented environment variables template (no secrets)"},
    ]
    if flags["ml"]:
        files.insert(9, {"path": f"{slug}/backend/app/ml/pipeline.py", "purpose": "Model training, evaluation, and inference pipeline"})
    return files


def _build_diagrams(project: Project, tables: List[Dict[str, Any]], flags: Dict[str, bool]) -> Dict[str, str]:
    svc = "ML Inference + Domain API" if flags["ml"] else "Domain REST Services"
    arch = f"""flowchart LR
    U["Users ({', '.join(project.target_users[:2]) or 'TBD Roles'})"] --> FE["React + Vite UI"]
    FE -->|HTTPS / JSON| API["FastAPI Backend"]
    API --> AUTH["{'Auth & RBAC Layer' if flags['auth'] else 'Input Validation Layer'}"]
    AUTH --> SVC["{svc}"]
    SVC --> DB[("PostgreSQL Database")]"""
    if flags["payment"]:
        arch += '\n    SVC --> PAY["Payment Gateway (TBD)"]'

    workflow = """flowchart TD
    A["1. User opens app"] --> B["2. Validation & Auth check"]
    B --> C["3. Core business action executed"]
    C --> D["4. State saved in database"]
    D --> E["5. Verified response rendered in UI"]"""

    er_lines = ["erDiagram"]
    for t in tables:
        name = t["table"].upper()
        er_lines.append(f"    {name} {{")
        for col in t["columns"][:5]:
            cname = col.split()[0].replace("-", "_")
            ctype = "float" if cname in ("price", "amount", "total_amount") else "string"
            er_lines.append(f"        {ctype} {cname}")
        er_lines.append("    }")
    if len(tables) >= 2:
        er_lines.append(f"    {tables[0]['table'].upper()} ||--o{{ {tables[1]['table'].upper()} : relates_to")

    return {"architecture_mermaid": arch, "workflow_mermaid": workflow, "er_mermaid": "\n".join(er_lines)}


def generate_project_guide(
    project: Project,
    requirements: List[Requirement],
    questions: List[ClarificationQuestion],
    decisions: List[Decision],
    conflicts: List[ConflictItem],
    readiness: Dict[str, Any],
    language: str = "en",
) -> Dict[str, Any]:
    lang = language if language in ("en", "ta", "tanglish") else "en"
    titles = SECTION_TITLES[lang]

    cleared = [r for r in requirements if r.status == "cleared"]
    unclear = [r for r in requirements if r.status == "unclear"]
    missing = [r for r in requirements if r.status == "missing"]
    pending_qs = [q for q in questions if q.status == "pending"]
    open_conflicts = [c for c in conflicts if c.status == "open"]

    flags = _feature_flags(requirements, project)
    stack = _build_stack(project, flags)
    tables = _build_db_design(flags)
    apis = _build_api_design(flags)
    folders = _build_folder_structure(project, flags)
    diagrams = _build_diagrams(project, tables, flags)

    not_req_ml = {
        "en": "No AI/ML model is required for this project's current scope. Standard deterministic web/backend engineering is simpler, cheaper, and more reliable.",
        "ta": "இந்த திட்டத்தின் தற்போதைய நோக்கத்திற்கு AI/ML மாதிரி தேவையில்லை. நிலையான வலை மற்றும் பின்பக்க நிரலாக்கம் எளிமையானதும் நம்பகமானதுமாகும்.",
        "tanglish": "Indha project-oda current scope-ku AI/ML model thevai illa. Standard web/backend engineering dhaan simple, reliable & cost-effective.",
    }[lang]
    not_req_ds = {
        "en": "No ML dataset required for this project's current scope.",
        "ta": "இந்த திட்டத்தின் தற்போதைய நோக்கத்திற்கு ML தரவுத்தொகுப்பு (dataset) தேவையில்லை.",
        "tanglish": "Indha project-oda current scope-ku ML dataset thevai illa.",
    }[lang]

    ml_section = (
        {
            "applicable": True,
            "justification": project.ml_justification,
            "recommended_models": [
                {"model": "Simple Rule/Heuristic Baseline", "why": "Fast explainable benchmark before deploying any ML model."},
                {"model": "Random Forest / Gradient Boosted Trees", "why": "Strong starting point for structured tabular prediction/recommendation."},
            ],
            "note": "No accuracy metrics are claimed prior to training and evaluating on verified real data.",
        }
        if flags["ml"]
        else {"applicable": False, "status": not_req_ml, "recommended_models": []}
    )

    dataset_section = (
        {
            "applicable": True,
            "status": "Open the Datasets tab to view task profile (features, target variable, format) and verified official repository portals.",
            "note": "BriefReady never invents dataset names, row counts, download URLs, or licences.",
        }
        if flags["ml"]
        else {"applicable": False, "status": not_req_ds}
    )

    research_note = {
        "en": "Use the live Research tab (arXiv & Semantic Scholar APIs) to find papers directly matching this project's specific domain. If none meet the relevance bar, BriefReady honestly reports 'No highly relevant research papers found.'",
        "ta": "இந்த திட்டத்தின் துறைக்கு நேரடியாகப் பொருந்தும் ஆய்வுக் கட்டுரைகளைப் பெற Research தாவலைப் (arXiv & Semantic Scholar API) பயன்படுத்தவும். பொருத்தமான கட்டுரை இல்லையெனில் அதை வெளிப்படையாகத் தெரிவிக்கும்.",
        "tanglish": "Indha project domain-ku directly match aagura papers paakka Research tab (arXiv & Semantic Scholar live API) use pannunga. Relevant paper illana honest-ah 'No highly relevant research papers found' nu kaattum.",
    }[lang]

    raw_sections = {
        "1_project_overview": {
            "project_name": project.name,
            "domain": project.domain,
            "language": lang,
            "timeline": project.timeline or "To be confirmed",
            "budget": project.budget or "To be confirmed",
            "readiness": f"{readiness['label']} ({readiness['score']}/100)",
            "summary": project.summary,
        },
        "2_problem_statement": project.problem_statement or project.original_brief,
        "3_project_objectives": [project.objective] if project.objective else ["To be confirmed"],
        "4_target_users": project.target_users or ["To be confirmed — answer Target Audience clarification"],
        "5_functional_requirements": [
            {"title": r.title, "description": r.description, "priority": getattr(r, "priority", "medium"), "source": r.source_sentence}
            for r in cleared if r.category in ("functional", "feature", "objective", "security", "user_role")
        ],
        "6_non_functional_requirements": [
            {"title": r.title, "description": r.description, "status": r.status}
            for r in requirements if r.category in ("non_functional", "constraint", "timeline")
        ] or ["Responsive layout, accessible typography, HTTPS transport, clear error states"],
        "7_confirmed_requirements": [
            {"title": r.title, "approval": r.approval_state, "evidence": r.source_sentence}
            for r in cleared
        ] + [
            {"decision_topic": d.topic, "approved_value": d.decision_value}
            for d in decisions if not d.superseded_by
        ],
        "8_unresolved_requirements": [
            {"title": r.title, "status": r.status, "needed": r.clarification_needed or r.description}
            for r in (unclear + missing)
        ],
        "9_recommended_tech_stack": stack,
        "10_system_architecture": {
            "pattern": "3-tier web architecture (Frontend SPA → REST API → Relational Database)",
            "open_conflicts": [c.title for c in open_conflicts],
            "note": "External integrations (e.g., payment gateway, OTP/SMS) remain TBD until confirmed by user.",
        },
        "11_frontend_design": [
            "Responsive navigation & mobile drawer using Tailwind CSS",
            "Dedicated views for confirmed Version 1 screens (no unrequested bloat)",
            "Explicit loading, empty, error, and success UI states on every form/fetch",
            "Consistent Light/Dark theme and high-contrast accessible typography",
        ],
        "12_backend_design": [
            "Thin route controllers delegating business rules to service modules",
            "Strict Pydantic schema validation on every request body",
            "Parameterized SQLAlchemy ORM queries preventing SQL injection",
            "Environment-based configuration keeping all API keys server-side",
        ],
        "13_database_design": tables,
        "14_folder_and_file_structure": folders,
        "15_api_design": apis,
        "16_ai_ml_model_recommendations": ml_section,
        "17_dataset_recommendations": dataset_section,
        "18_research_paper_recommendations": research_note,
        "19_workflow_diagrams": diagrams,
        "20_implementation_roadmap": [
            {"phase": "Phase 1 — Scope & Clarifications", "goal": "Confirm missing critical requirements and resolve open conflicts"},
            {"phase": "Phase 2 — Schema & Backend API", "goal": "Implement database models, validation, and core REST endpoints"},
            {"phase": "Phase 3 — Frontend UI & Integration", "goal": "Connect confirmed screens to live API with responsive styling"},
            {"phase": "Phase 4 — QA & Automated Tests", "goal": "Verify edge cases, persistence, security, and cross-project isolation"},
            {"phase": "Phase 5 — Deployment", "goal": "Configure production environment variables, deploy, and smoke-test"},
        ],
        "21_development_steps": [
            "Copy `.env.example` to `.env` and confirm local database connection.",
            "Implement backend models & `/api/health` first.",
            "Build one vertical feature end-to-end (UI → API → DB → UI refresh).",
            "Add authentication & role checks before exposing protected endpoints." if flags["auth"] else "Validate all public inputs & rate limits.",
            "Write automated tests covering both happy paths and invalid inputs.",
        ],
        "22_testing_strategy": [
            "Unit tests for validation, permissions, and core business logic.",
            "API integration tests for 200, 400, 404, and 422 responses.",
            "Persistence test verifying records survive page reload & server restart.",
            "Mobile/tablet/desktop layout check in Light and Dark themes.",
            "Never mark code as tested until automated or manual verification actually passes.",
        ],
        "23_deployment_guide": [
            "Database: Provision managed PostgreSQL and copy `DATABASE_URL`.",
            "Backend (Render): Deploy FastAPI service with `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.",
            "Frontend (Vercel): Build Vite (`npm run build`, output `dist`) with `VITE_API_BASE` pointing to backend.",
            "Set `CORS_ORIGINS` strictly to your deployed frontend origin.",
        ],
        "24_security_considerations": [
            "Hash passwords with Argon2/bcrypt and enforce HTTPS-only secure cookies/tokens." if flags["auth"] else "Use HTTPS everywhere and restrict CORS origins.",
            "Keep all secret API keys and DB credentials exclusively in server environment variables.",
            "Validate file upload extensions and size limits before processing.",
            "Verify payment webhook signatures server-side before fulfilling orders." if flags["payment"] else "Sanitize all user-supplied text before rendering or exporting.",
        ],
        "25_risks_and_limitations": [
            f"{len(unclear) + len(missing)} unresolved requirement(s) remain — confirm before locking delivery schedule." if (unclear or missing) else "All extracted requirements are cleared.",
            f"{len(open_conflicts)} open conflict(s) detected and must be resolved." if open_conflicts else "No open requirement conflicts detected.",
            "AI recommendations and starter specifications require human engineering review before production.",
        ],
    }

    # Include localized display titles for UI & PDF rendering
    section_labels = {k: titles[k] for k in raw_sections}

    return {
        "sections": raw_sections,
        "section_labels": section_labels,
        "diagrams": diagrams,
        "has_unresolved_items": bool(unclear or missing or pending_qs or open_conflicts),
        "generation_mode": f"project_grounded_{lang}",
    }
