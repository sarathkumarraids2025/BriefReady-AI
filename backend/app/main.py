"""BriefReady AI — FastAPI Application & Complete REST API."""

from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import Depends, FastAPI, File, Form, HTTPException, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db, init_db
from app.models import (
    ChatMessage,
    ClarificationQuestion,
    ConflictItem,
    Decision,
    DocumentUpload,
    MemoryItem,
    Project,
    ProjectGuide,
    ProjectVersion,
    Requirement,
)
from app.schemas import (
    AnswerQuestionRequest,
    ChatMessageOut,
    ChatSendRequest,
    ConflictOut,
    ConflictResolveRequest,
    DecisionOut,
    GuideGenerateRequest,
    GuideOut,
    GuideUpdateRequest,
    MemoryItemOut,
    ProjectCreateRequest,
    ProjectSummaryOut,
    ProjectUpdateRequest,
    QuestionOut,
    ReanalyzeRequest,
    RequirementCreateRequest,
    RequirementOut,
    RequirementUpdateRequest,
    ResearchSearchRequest,
    VersionOut,
)
from app.services.analyzer import analyze_brief
from app.services.clarification import apply_question_answer
from app.services.conflicts import compute_scope_diff, detect_conflicts
from app.services.documents import extract_text_from_bytes
from app.services.guide_generator import generate_project_guide
from app.services.language import detect_language, language_label, normalize_for_analysis
from app.services.llm_client import call_llm_text, get_llm_status
from app.services.memory import add_memory, retrieve_relevant_context
from app.services.pdf_export import build_project_pdf
from app.services.readiness import calculate_readiness
from app.services.research import build_project_research_query, get_dataset_portal_directory, search_research


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Intelligent Project Understanding & Execution Platform",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins + ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _get_project_or_404(db: Session, project_id: str) -> Project:
    prj = db.query(Project).filter(Project.id == project_id).first()
    if not prj:
        raise HTTPException(status_code=404, detail=f"Project '{project_id}' not found.")
    return prj


def _snapshot_requirements(reqs: List[Requirement]) -> List[Dict[str, Any]]:
    return [
        {
            "title": r.title,
            "description": r.description,
            "category": r.category,
            "status": r.status,
            "approval_state": r.approval_state,
            "source_sentence": r.source_sentence,
        }
        for r in reqs
    ]


def _serialize_project_detail(db: Session, project: Project) -> Dict[str, Any]:
    reqs = db.query(Requirement).filter(Requirement.project_id == project.id).order_by(Requirement.created_at.asc()).all()
    qs = db.query(ClarificationQuestion).filter(ClarificationQuestion.project_id == project.id).all()
    prio_rank = {"high": 0, "medium": 1, "low": 2}
    qs.sort(key=lambda q: (0 if q.status == "pending" else 1, prio_rank.get(q.priority, 3), q.created_at))
    decisions = db.query(Decision).filter(Decision.project_id == project.id).order_by(Decision.created_at.desc()).all()
    conflicts = db.query(ConflictItem).filter(ConflictItem.project_id == project.id).order_by(ConflictItem.created_at.desc()).all()
    versions = db.query(ProjectVersion).filter(ProjectVersion.project_id == project.id).order_by(ProjectVersion.version_number.desc()).all()
    memories = db.query(MemoryItem).filter(MemoryItem.project_id == project.id).order_by(MemoryItem.created_at.desc()).all()
    guides = (
        db.query(ProjectGuide)
        .filter(ProjectGuide.project_id == project.id)
        .order_by(ProjectGuide.version.desc())
        .all()
    )
    guide = guides[0] if guides else None
    thread_rows = (
        db.query(ChatMessage.thread_id)
        .filter(ChatMessage.project_id == project.id)
        .distinct()
        .all()
    )
    threads = [r[0] for r in thread_rows] or ["default"]
    readiness = calculate_readiness(reqs, qs, conflicts)
    suggested_query = build_project_research_query(
        project.name,
        project.domain,
        [r.title for r in reqs if r.status == "cleared"],
    )

    return {
        "id": project.id,
        "name": project.name,
        "original_brief": project.original_brief,
        "detected_language": project.detected_language,
        "detected_language_label": language_label(project.detected_language),
        "preferred_language": project.preferred_language,
        "domain": project.domain,
        "summary": project.summary,
        "objective": project.objective,
        "problem_statement": project.problem_statement,
        "target_users": project.target_users or [],
        "deliverables": project.deliverables or [],
        "tech_constraints": project.tech_constraints or [],
        "budget": project.budget or "To be confirmed",
        "timeline": project.timeline or "To be confirmed",
        "responsibilities": project.responsibilities or [],
        "acceptance_criteria": project.acceptance_criteria or [],
        "dependencies": project.dependencies or [],
        "analysis_mode": project.analysis_mode,
        "analysis_notes": project.analysis_notes,
        "current_version": project.current_version,
        "needs_ml": project.needs_ml,
        "ml_justification": project.ml_justification,
        "guide_outdated": bool(getattr(project, "guide_outdated", False)),
        "suggested_research_query": suggested_query,
        "threads": threads,
        "created_at": project.created_at,
        "updated_at": project.updated_at,
        "requirements": [RequirementOut.model_validate(r).model_dump() for r in reqs],
        "questions": [QuestionOut.model_validate(q).model_dump() for q in qs],
        "decisions": [DecisionOut.model_validate(d).model_dump() for d in decisions],
        "conflicts": [ConflictOut.model_validate(c).model_dump() for c in conflicts],
        "versions": [VersionOut.model_validate(v).model_dump() for v in versions],
        "memory_items": [MemoryItemOut.model_validate(m).model_dump() for m in memories],
        "readiness": readiness,
        "latest_guide": GuideOut.model_validate(guide).model_dump() if guide else None,
        "guides": [GuideOut.model_validate(g).model_dump() for g in guides],
    }


# ---------------------------------------------------------------------------
# Health & System Status
# ---------------------------------------------------------------------------

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database_backend": settings.db_backend,
        "llm": get_llm_status(),
        "max_upload_mb": settings.MAX_UPLOAD_MB,
    }


@app.get("/api/settings/status")
def settings_status():
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database_backend": settings.db_backend,
        "database_note": (
            "PostgreSQL connected."
            if settings.db_backend == "postgresql"
            else "Running SQLite local development fallback. Set DATABASE_URL to PostgreSQL (with pgvector) for production."
        ),
        "llm": get_llm_status(),
        "allowed_uploads": settings.ALLOWED_UPLOAD_EXTS,
        "max_upload_mb": settings.MAX_UPLOAD_MB,
    }


# ---------------------------------------------------------------------------
# Document Uploads
# ---------------------------------------------------------------------------

@app.post("/api/uploads/extract")
async def upload_and_extract(
    file: UploadFile = File(...),
    project_id: Optional[str] = Form(default=None),
    db: Session = Depends(get_db),
):
    content = await file.read()
    try:
        extracted = extract_text_from_bytes(file.filename or "", content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    ext = "." + (file.filename or "file").rsplit(".", 1)[-1].lower() if "." in (file.filename or "") else ""
    record = DocumentUpload(
        project_id=project_id,
        filename=file.filename or "upload",
        file_ext=ext,
        size_bytes=len(content),
        extraction_method=extracted["method"],
        extracted_text=extracted["text"],
        notes=extracted["notes"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "document_id": record.id,
        "filename": record.filename,
        "size_bytes": record.size_bytes,
        "extraction_method": record.extraction_method,
        "extracted_text": record.extracted_text,
        "notes": record.notes,
        "detected_language": detect_language(record.extracted_text) if record.extracted_text else "en",
    }


# ---------------------------------------------------------------------------
# Projects CRUD & Analysis
# ---------------------------------------------------------------------------

@app.get("/api/projects", response_model=List[ProjectSummaryOut])
def list_projects(q: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Project).order_by(Project.updated_at.desc())
    projects = query.all()
    if q:
        ql = q.lower().strip()
        projects = [p for p in projects if ql in p.name.lower() or ql in p.original_brief.lower() or ql in p.domain.lower()]

    out: List[ProjectSummaryOut] = []
    for p in projects:
        reqs = db.query(Requirement).filter(Requirement.project_id == p.id).all()
        pqs = db.query(ClarificationQuestion).filter(ClarificationQuestion.project_id == p.id, ClarificationQuestion.status == "pending").count()
        oc = db.query(ConflictItem).filter(ConflictItem.project_id == p.id, ConflictItem.status == "open").count()
        out.append(ProjectSummaryOut(
            id=p.id,
            name=p.name,
            original_brief=p.original_brief,
            detected_language=p.detected_language,
            preferred_language=p.preferred_language,
            domain=p.domain,
            summary=p.summary,
            analysis_mode=p.analysis_mode,
            current_version=p.current_version,
            cleared_count=sum(1 for r in reqs if r.status == "cleared"),
            unclear_count=sum(1 for r in reqs if r.status == "unclear"),
            missing_count=sum(1 for r in reqs if r.status == "missing"),
            pending_questions_count=pqs,
            open_conflicts_count=oc,
            created_at=p.created_at,
            updated_at=p.updated_at,
        ))
    return out


@app.post("/api/projects")
async def create_project(payload: ProjectCreateRequest, db: Session = Depends(get_db)):
    analysis = await analyze_brief(payload.brief, preferred_language=payload.preferred_language)

    project = Project(
        name=(payload.name or analysis["name"]).strip(),
        original_brief=payload.brief.strip(),
        detected_language=analysis["detected_language"],
        preferred_language=analysis["preferred_language"],
        domain=analysis["domain"],
        summary=analysis["summary"],
        objective=analysis["objective"],
        problem_statement=analysis["problem_statement"],
        target_users=analysis["target_users"],
        deliverables=analysis["deliverables"],
        tech_constraints=analysis["tech_constraints"],
        budget=analysis["budget"],
        timeline=analysis["timeline"],
        responsibilities=analysis["responsibilities"],
        acceptance_criteria=analysis["acceptance_criteria"],
        dependencies=analysis["dependencies"],
        analysis_mode=analysis["analysis_mode"],
        analysis_notes=analysis["analysis_notes"],
        current_version=1,
        needs_ml=analysis["needs_ml"],
        ml_justification=analysis["ml_justification"],
    )
    db.add(project)
    db.flush()

    # Link uploaded document if provided
    if payload.source_document_id:
        doc = db.query(DocumentUpload).filter(DocumentUpload.id == payload.source_document_id).first()
        if doc:
            doc.project_id = project.id

    # Create Requirements
    title_to_req: Dict[str, Requirement] = {}
    for r in analysis["requirements"]:
        req = Requirement(project_id=project.id, **r)
        db.add(req)
        db.flush()
        title_to_req[req.title.lower()] = req

    # Create prioritized Clarification Questions (deduplicated by question_key)
    existing_keys = set()
    for q in analysis["questions"]:
        qkey = q["question_key"]
        if qkey in existing_keys:
            continue
        existing_keys.add(qkey)
        linked_req = None
        if q.get("requirement_title"):
            linked_req = title_to_req.get(q["requirement_title"].lower())
        if not linked_req:
            # Smart fuzzy link by keyword
            for k, candidate in title_to_req.items():
                if qkey == "payment_gateway" and "gateway" in k:
                    linked_req = candidate
                    break
                if qkey == "exact_deadline" and ("deadline" in k or "timeline" in k):
                    linked_req = candidate
                    break
                if qkey == "required_pages" and "pages" in k:
                    linked_req = candidate
                    break
                if qkey == "acceptance_criteria" and "acceptance" in k:
                    linked_req = candidate
                    break
                if qkey == "budget" and "budget" in k:
                    linked_req = candidate
                    break
                if qkey == "design_style" and "design" in k:
                    linked_req = candidate
                    break
        db.add(ClarificationQuestion(
            project_id=project.id,
            requirement_id=linked_req.id if linked_req else None,
            question_key=qkey,
            question_text=q["question_text"],
            language=q["language"],
            priority=q["priority"],
            priority_reason=q["priority_reason"],
            impact_area=q["impact_area"],
            suggested_options=q.get("suggested_options") or [],
            input_type=q.get("input_type") or "choice",
            status="pending",
        ))

    # Detect conflicts in initial brief
    detected_conflicts = detect_conflicts([payload.brief])
    for c in detected_conflicts:
        db.add(ConflictItem(project_id=project.id, **c))

    # Seed Persistent Project Memory
    add_memory(
        db,
        project.id,
        content=f"Project '{project.name}' ({project.domain}). Original brief: {payload.brief.strip()}",
        memory_type="summary",
        title="Core Project Identity",
        source_ref="brief_v1",
        approval_state="user_fact",
        importance=1.0,
    )
    for r in analysis["requirements"]:
        if r["status"] == "cleared":
            add_memory(
                db,
                project.id,
                content=f"{r['title']}: {r['description']} (Source: {r['source_sentence']})",
                memory_type="feature",
                title=r["title"],
                source_ref="brief_v1",
                approval_state=r["approval_state"],
                importance=0.85,
            )

    # Seed initial Chat greeting + ACTUAL clarification questions inline so chat is immediately actionable!
    db.flush()
    seeded_qs = (
        db.query(ClarificationQuestion)
        .filter(ClarificationQuestion.project_id == project.id)
        .all()
    )
    prio_rank = {"high": 0, "medium": 1, "low": 2}
    seeded_qs.sort(key=lambda x: prio_rank.get(x.priority, 3))

    intro_map = {
        "en": (
            f"Project **'{project.name}'** analyzed — {len(analysis['requirements'])} requirements extracted "
            f"and {len(seeded_qs)} clarification question(s) prioritized below.\n"
            + (f"⚠️ {len(detected_conflicts)} potential conflict(s) detected in Requirements.\n" if detected_conflicts else "")
            + "Answer any question directly below (or in the Clarifications tab) — both views stay perfectly synced."
        ),
        "ta": (
            f"**'{project.name}'** திட்டம் பகுப்பாய்வு செய்யப்பட்டது — {len(analysis['requirements'])} தேவைகள் பிரித்தெடுக்கப்பட்டன, "
            f"{len(seeded_qs)} தெளிவுபடுத்தல் கேள்விகள் கீழே கொடுக்கப்பட்டுள்ளன.\n"
            + (f"⚠️ {len(detected_conflicts)} முரண்பாடு(கள்) கண்டறியப்பட்டன.\n" if detected_conflicts else "")
            + "கீழே உள்ள கேள்விகளுக்கு நேரடியாகப் பதிலளிக்கலாம் — Clarifications மற்றும் Chat இரண்டும் ஒன்றாகவே புதுப்பிக்கப்படும்."
        ),
        "tanglish": (
            f"**'{project.name}'** analyze aagiduchu — {len(analysis['requirements'])} requirements extract panniyachu, "
            f"{len(seeded_qs)} clarification questions keezha irukku.\n"
            + (f"⚠️ {len(detected_conflicts)} conflict(s) detect aagirukku.\n" if detected_conflicts else "")
            + "Keezha irukkura questions-ku direct-ah answer pannunga — Chat & Clarifications rendum sync la irukkum."
        ),
    }
    db.add(ChatMessage(
        project_id=project.id,
        thread_id="default",
        role="assistant",
        language=project.preferred_language,
        content=intro_map.get(project.preferred_language, intro_map["en"]),
        retrieved_context_ids=[],
        meta={"event": "project_created", "mode": project.analysis_mode},
    ))

    # Post the actual prioritized questions into chat (linked by question_id to prevent duplicates!)
    for q in seeded_qs:
        db.add(ChatMessage(
            project_id=project.id,
            thread_id="default",
            role="assistant",
            language=q.language,
            content=q.question_text,
            retrieved_context_ids=[],
            meta={"event": "clarification_question", "question_id": q.id, "priority": q.priority},
        ))

    # Create Version 1 snapshot
    all_reqs = db.query(Requirement).filter(Requirement.project_id == project.id).all()
    db.add(ProjectVersion(
        project_id=project.id,
        version_number=1,
        label="Initial Analysis",
        change_summary=f"Created v1 with {len(all_reqs)} extracted requirements.",
        added_items=[{"title": r.title, "status": r.status, "category": r.category} for r in all_reqs],
        modified_items=[],
        removed_items=[],
        impact_analysis="Baseline project specification.",
        snapshot={
            "brief": project.original_brief,
            "requirements": _snapshot_requirements(all_reqs),
        },
    ))

    db.commit()
    db.refresh(project)
    return _serialize_project_detail(db, project)


@app.get("/api/projects/{project_id}")
def get_project(project_id: str, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    return _serialize_project_detail(db, project)


@app.patch("/api/projects/{project_id}")
def update_project(project_id: str, payload: ProjectUpdateRequest, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(project, k, v)
    project.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(project)
    return _serialize_project_detail(db, project)


@app.delete("/api/projects/{project_id}")
def delete_project(project_id: str, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    db.delete(project)
    db.commit()
    return {"deleted": True, "project_id": project_id}


@app.post("/api/projects/{project_id}/reanalyze")
async def reanalyze_project(project_id: str, payload: ReanalyzeRequest, db: Session = Depends(get_db)):
    """Re-analyze an updated brief and track exact Scope Change Diff in a new ProjectVersion."""
    project = _get_project_or_404(db, project_id)
    old_reqs = db.query(Requirement).filter(Requirement.project_id == project.id).all()
    old_snap = _snapshot_requirements(old_reqs)
    # Preserve user_approved requirements so we NEVER silently overwrite them!
    approved_map = {r.title.lower(): r for r in old_reqs if r.approval_state == "user_approved"}

    analysis = await analyze_brief(payload.brief, preferred_language=payload.preferred_language or project.preferred_language)
    new_req_dicts = list(analysis["requirements"])
    # Retain approved requirements that aren't explicitly replaced
    new_titles = {r["title"].lower() for r in new_req_dicts}
    for k, ar in approved_map.items():
        if k not in new_titles:
            new_req_dicts.append({
                "title": ar.title,
                "description": ar.description,
                "category": ar.category,
                "status": ar.status,
                "source_sentence": ar.source_sentence,
                "classification_reason": ar.classification_reason + " [Preserved approved decision]",
                "evidence_quality": ar.evidence_quality,
                "clarification_needed": ar.clarification_needed,
                "approval_state": "user_approved",
                "is_critical": ar.is_critical,
            })

    diff = compute_scope_diff(old_snap, new_req_dicts)

    # Replace requirements safely while preserving approved ones
    db.query(Requirement).filter(Requirement.project_id == project.id).delete()
    db.flush()
    for r in new_req_dicts:
        db.add(Requirement(project_id=project.id, **r))

    # Avoid duplicating already-asked questions!
    existing_qkeys = {
        q.question_key for q in db.query(ClarificationQuestion).filter(ClarificationQuestion.project_id == project.id).all()
    }
    for q in analysis["questions"]:
        if q["question_key"] not in existing_qkeys:
            existing_qkeys.add(q["question_key"])
            db.add(ClarificationQuestion(
                project_id=project.id,
                question_key=q["question_key"],
                question_text=q["question_text"],
                language=q["language"],
                priority=q["priority"],
                priority_reason=q["priority_reason"],
                impact_area=q["impact_area"],
                suggested_options=q.get("suggested_options") or [],
                status="pending",
            ))

    # Detect new conflicts
    existing_conflict_titles = {c.title for c in db.query(ConflictItem).filter(ConflictItem.project_id == project.id).all()}
    for c in detect_conflicts([payload.brief]):
        if c["title"] not in existing_conflict_titles:
            db.add(ConflictItem(project_id=project.id, **c))

    project.original_brief = payload.brief.strip()
    project.detected_language = analysis["detected_language"]
    project.summary = analysis["summary"]
    project.objective = analysis["objective"]
    project.problem_statement = analysis["problem_statement"]
    project.needs_ml = analysis["needs_ml"]
    project.ml_justification = analysis["ml_justification"]
    project.current_version = (project.current_version or 1) + 1
    project.updated_at = datetime.now(timezone.utc)

    db.add(ProjectVersion(
        project_id=project.id,
        version_number=project.current_version,
        label=payload.label or f"Update v{project.current_version}",
        change_summary=diff["change_summary"],
        added_items=diff["added_items"],
        modified_items=diff["modified_items"],
        removed_items=diff["removed_items"],
        impact_analysis=diff["impact_analysis"],
        snapshot={"brief": project.original_brief, "requirements": new_req_dicts},
    ))
    add_memory(
        db,
        project.id,
        content=f"Project updated to v{project.current_version} ({diff['change_summary']}). Impact: {diff['impact_analysis']}",
        memory_type="change",
        title=f"Version {project.current_version} Scope Update",
        source_ref=f"v{project.current_version}",
        approval_state="user_fact",
        importance=0.9,
    )

    db.commit()
    db.refresh(project)
    return _serialize_project_detail(db, project)


# ---------------------------------------------------------------------------
# Requirements CRUD
# ---------------------------------------------------------------------------

@app.post("/api/projects/{project_id}/requirements")
def add_requirement(project_id: str, payload: RequirementCreateRequest, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    req = Requirement(project_id=project.id, **payload.model_dump())
    db.add(req)
    add_memory(
        db,
        project.id,
        content=f"Added requirement '{req.title}' ({req.status}): {req.description}",
        memory_type="feature",
        title=req.title,
        source_ref="manual",
        approval_state=req.approval_state,
        importance=0.85,
    )
    project.updated_at = datetime.now(timezone.utc)
    db.commit()
    return _serialize_project_detail(db, project)


@app.patch("/api/projects/{project_id}/requirements/{req_id}")
def update_requirement(project_id: str, req_id: str, payload: RequirementUpdateRequest, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    req = db.query(Requirement).filter(Requirement.id == req_id, Requirement.project_id == project.id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Requirement not found in this project.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(req, k, v)
    req.updated_at = datetime.now(timezone.utc)
    project.updated_at = datetime.now(timezone.utc)
    db.commit()
    return _serialize_project_detail(db, project)


@app.delete("/api/projects/{project_id}/requirements/{req_id}")
def delete_requirement(project_id: str, req_id: str, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    req = db.query(Requirement).filter(Requirement.id == req_id, Requirement.project_id == project.id).first()
    if not req:
        raise HTTPException(status_code=404, detail="Requirement not found in this project.")
    db.delete(req)
    project.updated_at = datetime.now(timezone.utc)
    db.commit()
    return _serialize_project_detail(db, project)


# ---------------------------------------------------------------------------
# Clarification Questions
# ---------------------------------------------------------------------------

@app.post("/api/projects/{project_id}/questions/{question_id}/answer")
def answer_question(
    project_id: str,
    question_id: str,
    payload: AnswerQuestionRequest,
    db: Session = Depends(get_db),
):
    project = _get_project_or_404(db, project_id)
    q = (
        db.query(ClarificationQuestion)
        .filter(ClarificationQuestion.id == question_id, ClarificationQuestion.project_id == project.id)
        .first()
    )
    if not q:
        raise HTTPException(status_code=404, detail="Question not found in this project.")
    try:
        outcome = apply_question_answer(
            db,
            project,
            q,
            answer=payload.answer,
            mark_unknown=payload.mark_unknown,
            skip=payload.skip,
            confirm_override=payload.confirm_override,
            is_edit=payload.is_edit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    # Persist any newly detected conflicts
    if outcome.get("detected_requirement_conflicts"):
        existing_titles = {c.title for c in db.query(ConflictItem).filter(ConflictItem.project_id == project.id).all()}
        for c in outcome["detected_requirement_conflicts"]:
            if c["title"] not in existing_titles:
                db.add(ConflictItem(project_id=project.id, **c))

    # Also log clarification in chat history for seamless memory continuity
    if outcome["status"] in ("answered", "unknown"):
        db.add(ChatMessage(
            project_id=project.id,
            thread_id="default",
            role="user",
            language=payload.language or project.preferred_language,
            content=f"[Clarification: {q.question_key}] {payload.answer or 'Marked as unknown'}",
            meta={"question_id": q.id},
        ))
        db.add(ChatMessage(
            project_id=project.id,
            thread_id="default",
            role="assistant",
            language=payload.language or project.preferred_language,
            content=(
                f"Recorded as an approved decision in project memory."
                + (f" Requirement '{outcome['updated_requirement']}' updated to CLEARED." if outcome.get("updated_requirement") else "")
                if outcome["status"] == "answered"
                else "Marked as unknown and preserved as an unresolved item (no assumption fabricated)."
            ),
            meta={"question_id": q.id, "event": "clarification_recorded"},
        ))

    db.commit()
    return {"outcome": outcome, "project": _serialize_project_detail(db, project)}


# ---------------------------------------------------------------------------
# Conflicts
# ---------------------------------------------------------------------------

@app.patch("/api/projects/{project_id}/conflicts/{conflict_id}")
def resolve_conflict(
    project_id: str,
    conflict_id: str,
    payload: ConflictResolveRequest,
    db: Session = Depends(get_db),
):
    project = _get_project_or_404(db, project_id)
    c = db.query(ConflictItem).filter(ConflictItem.id == conflict_id, ConflictItem.project_id == project.id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Conflict not found in this project.")
    c.status = payload.status
    c.resolution_note = payload.resolution_note.strip()
    if payload.status == "resolved" and payload.resolution_note:
        add_memory(
            db,
            project.id,
            content=f"Conflict resolved ({c.title}): {payload.resolution_note}",
            memory_type="decision",
            title=f"Resolved: {c.title}",
            source_ref=c.id,
            approval_state="user_approved",
            importance=0.9,
        )
    project.updated_at = datetime.now(timezone.utc)
    db.commit()
    return _serialize_project_detail(db, project)


# ---------------------------------------------------------------------------
# Persistent Project-Scoped Chat & Memory
# ---------------------------------------------------------------------------

@app.get("/api/projects/{project_id}/chat", response_model=List[ChatMessageOut])
def get_chat_messages(project_id: str, thread_id: Optional[str] = None, db: Session = Depends(get_db)):
    _get_project_or_404(db, project_id)
    q = db.query(ChatMessage).filter(ChatMessage.project_id == project_id)
    if thread_id:
        q = q.filter(ChatMessage.thread_id == thread_id)
    return q.order_by(ChatMessage.created_at.asc()).all()


@app.post("/api/projects/{project_id}/chat")
async def send_chat_message(project_id: str, payload: ChatSendRequest, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    msg_text = payload.message.strip()
    msg_lang = payload.language or detect_language(msg_text)

    # Retrieve ONLY relevant history for THIS project (strictly isolated!)
    context = retrieve_relevant_context(db, project.id, msg_text, top_k=6)

    user_msg = ChatMessage(
        project_id=project.id,
        thread_id=payload.thread_id,
        role="user",
        content=msg_text,
        language=msg_lang,
        retrieved_context_ids=context["retrieved_ids"],
    )
    db.add(user_msg)
    db.flush()

    norm = normalize_for_analysis(msg_text)
    side_effects: List[str] = []

    # Check if user is adding a new feature / scope change through chat
    is_feature_add = any(tok in norm for tok in ("add ", "include ", "also need", "serkanum", "podanum", "சேர்க்க", "feature"))
    if is_feature_add and len(msg_text.split()) >= 2:
        # Derive clean title without over-assuming
        cleaned_title = msg_text.strip().rstrip(".!?")
        if len(cleaned_title) > 90:
            cleaned_title = cleaned_title[:87] + "..."
        existing_titles = {r.title.lower() for r in db.query(Requirement).filter(Requirement.project_id == project.id).all()}
        if cleaned_title.lower() not in existing_titles:
            req = Requirement(
                project_id=project.id,
                title=cleaned_title,
                description=f"Added during project chat for '{project.name}'.",
                category="feature",
                status="cleared",
                source_sentence=msg_text,
                classification_reason="Explicitly requested in follow-up project chat.",
                evidence_quality="high",
                approval_state="user_approved",
                is_critical=False,
            )
            db.add(req)
            db.flush()
            add_memory(
                db,
                project.id,
                content=f"New feature added to {project.name}: {msg_text}",
                memory_type="feature",
                title=cleaned_title,
                source_ref=user_msg.id,
                approval_state="user_approved",
                importance=0.92,
            )
            side_effects.append(f"Added feature '{cleaned_title}' to Requirements & Project Memory.")
            # Update ML flag if user added crop recommendation / ML feature later!
            if any(w in norm for w in ("crop recommendation", "recommend", "predict", "forecast", "machine learning", "deep learning", "nlp")):
                project.needs_ml = True
                project.ml_justification = f"ML/AI became relevant after chat request: '{msg_text}'."
                side_effects.append("Updated ML relevance flag because an AI/prediction/recommendation feature was added.")
                existing_qkeys = {q.question_key for q in db.query(ClarificationQuestion).filter(ClarificationQuestion.project_id == project.id).all()}
                if "ml_scope" not in existing_qkeys:
                    db.add(ClarificationQuestion(
                        project_id=project.id,
                        question_key="ml_scope",
                        question_text="Do you already have a dataset or data source for this new recommendation/prediction feature?",
                        language=project.preferred_language,
                        priority="high",
                        priority_reason="New AI/ML feature depends directly on available training data.",
                        impact_area="data & ml",
                        suggested_options=["Need public/open dataset", "Have own CSV data", "Start with rule-based logic"],
                        status="pending",
                    ))
                    side_effects.append("Generated high-priority follow-up question about training data.")

    # Check if chat introduces a contradiction against existing requirements
    all_texts = [project.original_brief, msg_text] + [
        r.source_sentence or r.description
        for r in db.query(Requirement).filter(Requirement.project_id == project.id).all()
    ]
    new_conflicts = detect_conflicts(all_texts)
    existing_ct = {c.title for c in db.query(ConflictItem).filter(ConflictItem.project_id == project.id).all()}
    for c in new_conflicts:
        if c["title"] not in existing_ct:
            db.add(ConflictItem(project_id=project.id, **c))
            side_effects.append(f"⚠️ Potential conflict detected: {c['title']}.")

    # Persist general user message in project memory for future retrieval
    if not side_effects:
        add_memory(
            db,
            project.id,
            content=msg_text,
            memory_type="fact",
            title="Chat note",
            source_ref=user_msg.id,
            approval_state="user_fact",
            importance=0.72,
        )

    # Generate context-aware response (LLM if configured, otherwise grounded memory-aware response)
    retrieved_summary = "\n".join(
        f"- [{item['kind']}] {item['text']}" for item in context["retrieved_items"][:5]
    )
    decisions_summary = "\n".join(
        f"- {d['topic']}: {d['value']}" for d in context["active_decisions"][:6]
    )

    assistant_text = ""
    if settings.llm_configured:
        sys_p = (
            f"You are BriefReady AI assistant strictly scoped to project '{project.name}' ({project.domain}). "
            "Never mention or pull details from any other project. Clearly separate confirmed facts from AI suggestions. "
            f"Respond helpfully in language '{msg_lang}' while keeping technical terms accurate."
        )
        usr_p = (
            f"Retrieved Project Memory (ONLY this project):\n{retrieved_summary}\n\n"
            f"Approved Decisions:\n{decisions_summary or 'None yet'}\n\n"
            f"User message:\n{msg_text}"
        )
        llm_reply, err = await call_llm_text(sys_p, usr_p, temperature=0.25)
        if llm_reply and not err:
            assistant_text = llm_reply.strip()

    if not assistant_text:
        # Check for helpful conversational intents (pending questions / summary / decisions)
        ql = msg_text.lower()
        pending_qs = (
            db.query(ClarificationQuestion)
            .filter(ClarificationQuestion.project_id == project.id, ClarificationQuestion.status == "pending")
            .all()
        )
        if any(k in ql for k in ("pending question", "open question", "what is missing", "clarif", "கேள்வி")):
            if pending_qs:
                q_lines = "\n".join(f"- [{pq.priority.upper()}] {pq.question_text}" for pq in pending_qs[:6])
                if msg_lang == "ta":
                    assistant_text = f"**'{project.name}'** திட்டத்தில் நிலுவையில் உள்ள {len(pending_qs)} கேள்விகள்:\n{q_lines}"
                elif msg_lang == "tanglish":
                    assistant_text = f"**'{project.name}'** project-la pending ah irukkura {len(pending_qs)} questions:\n{q_lines}"
                else:
                    assistant_text = f"There are **{len(pending_qs)} pending clarification question(s)** for **{project.name}**:\n{q_lines}"
            else:
                assistant_text = {
                    "ta": f"**'{project.name}'** திட்டத்தில் நிலுவையில் உள்ள கேள்விகள் இல்லை!",
                    "tanglish": f"**'{project.name}'** project-la pending questions edhuvum illa!",
                }.get(msg_lang, f"All clarification questions for **{project.name}** are resolved!")
        elif any(k in ql for k in ("decision", "remember", "summary", "recap", "முடிவு", "நினைவு")):
            if context["active_decisions"]:
                d_lines = "\n".join(f"- **{d['topic']}**: {d['value']}" for d in context["active_decisions"])
                assistant_text = {
                    "ta": f"**'{project.name}'** திட்டத்தில் நினைவில் உள்ள அங்கீகரிக்கப்பட்ட முடிவுகள்:\n{d_lines}",
                    "tanglish": f"**'{project.name}'** project memory-la save aana approved decisions:\n{d_lines}",
                }.get(msg_lang, f"Approved decisions remembered for **{project.name}**:\n{d_lines}")
            else:
                assistant_text = {
                    "ta": f"**'{project.name}'** திட்டத்தில் இன்னும் அங்கீகரிக்கப்பட்ட முடிவுகள் பதிவு செய்யப்படவில்லை.",
                    "tanglish": f"**'{project.name}'** project-la innum approved decisions save aagala.",
                }.get(msg_lang, f"No approved decisions are saved yet for **{project.name}**. Answer any pending clarification above to lock one into memory.")
        else:
            # Grounded, transparent localized memory response
            if msg_lang == "ta":
                lines = [f"**{project.name}** (`{project.id}`) நினைவகத்தில் சேமிக்கப்பட்டது."]
                if context["retrieved_items"]:
                    lines.append(f"தொடர்புடைய முந்தைய தகவல்: _{context['retrieved_items'][0]['text'][:180]}_")
                if side_effects:
                    lines.append("\n**செய்யப்பட்ட மாற்றங்கள்:**\n" + "\n".join(f"- {s}" for s in side_effects))
                else:
                    lines.append(f"\nதற்போது **{len(pending_qs)}** தெளிவுபடுத்தல் கேள்விகள் நிலுவையில் உள்ளன. புதிய அம்சம் சேர்க்கவோ அல்லது கேள்விகளுக்குப் பதிலளிக்கவோ தொடர்ந்து கேட்கலாம்.")
                assistant_text = "\n".join(lines)
            elif msg_lang == "tanglish":
                lines = [f"**{project.name}** (`{project.id}`) memory-la save panniyachu."]
                if context["retrieved_items"]:
                    lines.append(f"Match aana pazhaya context: _{context['retrieved_items'][0]['text'][:180]}_")
                if side_effects:
                    lines.append("\n**Updates apply panniyachu:**\n" + "\n".join(f"- {s}" for s in side_effects))
                else:
                    lines.append(f"\nInnum **{len(pending_qs)}** clarification questions pending-la irukku. Pudhu feature add pannalam illa follow-up kekkalaam.")
                assistant_text = "\n".join(lines)
            else:
                lines = [f"Saved inside **{project.name}** (`{project.id}`)."]
                if context["retrieved_items"]:
                    top_mem = context["retrieved_items"][0]["text"]
                    lines.append(f"Retrieved context: _{top_mem[:180]}_")
                if decisions_summary:
                    lines.append(f"Remembering {len(context['active_decisions'])} approved decision(s).")
                if side_effects:
                    lines.append("\n**Updates applied:**\n" + "\n".join(f"- {s}" for s in side_effects))
                else:
                    lines.append(
                        f"\nThere are **{len(pending_qs)}** pending clarification(s) in this project. "
                        "Ask to **add a feature**, view **pending questions**, or **summarize decisions** anytime."
                    )
                assistant_text = "\n".join(lines)

    assistant_msg = ChatMessage(
        project_id=project.id,
        thread_id=payload.thread_id,
        role="assistant",
        content=assistant_text,
        language=msg_lang,
        retrieved_context_ids=context["retrieved_ids"],
        meta={"retrieved_items": context["retrieved_items"], "side_effects": side_effects},
    )
    db.add(assistant_msg)
    project.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(assistant_msg)

    return {
        "user_message": ChatMessageOut.model_validate(user_msg).model_dump(),
        "assistant_message": ChatMessageOut.model_validate(assistant_msg).model_dump(),
        "retrieved_context": context["retrieved_items"],
        "side_effects": side_effects,
    }


@app.get("/api/projects/{project_id}/memory")
def get_project_memory(project_id: str, q: Optional[str] = None, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    memories = (
        db.query(MemoryItem)
        .filter(MemoryItem.project_id == project.id)
        .order_by(MemoryItem.importance.desc(), MemoryItem.created_at.desc())
        .all()
    )
    decisions = (
        db.query(Decision)
        .filter(Decision.project_id == project.id)
        .order_by(Decision.created_at.desc())
        .all()
    )
    search_hits = retrieve_relevant_context(db, project.id, q, top_k=8)["retrieved_items"] if q else []
    return {
        "project_id": project.id,
        "project_name": project.name,
        "isolation_note": "All memory items, decisions, and retrieval queries are strictly filtered by project_id.",
        "memory_items": [MemoryItemOut.model_validate(m).model_dump() for m in memories],
        "decisions": [DecisionOut.model_validate(d).model_dump() for d in decisions],
        "search_hits": search_hits,
    }


@app.delete("/api/projects/{project_id}/memory")
def clear_project_chat_and_memory(project_id: str, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    db.query(ChatMessage).filter(ChatMessage.project_id == project.id).delete()
    db.query(MemoryItem).filter(MemoryItem.project_id == project.id, MemoryItem.memory_type != "summary").delete()
    project.updated_at = datetime.now(timezone.utc)
    db.commit()
    return {"cleared": True, "project_id": project.id}


# ---------------------------------------------------------------------------
# Project Guide & Exports
# ---------------------------------------------------------------------------

@app.post("/api/projects/{project_id}/guide")
def create_guide(project_id: str, payload: GuideGenerateRequest, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    reqs = db.query(Requirement).filter(Requirement.project_id == project.id).all()
    qs = db.query(ClarificationQuestion).filter(ClarificationQuestion.project_id == project.id).all()
    decs = db.query(Decision).filter(Decision.project_id == project.id).all()
    conflicts = db.query(ConflictItem).filter(ConflictItem.project_id == project.id).all()
    readiness = calculate_readiness(reqs, qs, conflicts)

    if not readiness["is_ready"] and not payload.proceed_with_unresolved:
        raise HTTPException(
            status_code=409,
            detail="Project still has unresolved critical decisions or conflicts. Confirm proceed_with_unresolved=true to generate a guide with unresolved items clearly labelled.",
        )

    latest = db.query(ProjectGuide).filter(ProjectGuide.project_id == project.id).order_by(ProjectGuide.version.desc()).first()
    next_ver = (latest.version + 1) if latest else 1
    guide_lang = payload.language or project.preferred_language or "en"
    generated = generate_project_guide(project, reqs, qs, decs, conflicts, readiness, language=guide_lang)
    diagrams_with_labels = dict(generated["diagrams"])
    diagrams_with_labels["section_labels"] = generated.get("section_labels", {})

    guide = ProjectGuide(
        project_id=project.id,
        version=next_ver,
        generation_mode=generated["generation_mode"],
        readiness_at_generation=readiness,
        has_unresolved_items=generated["has_unresolved_items"],
        sections=generated["sections"],
        diagrams=diagrams_with_labels,
    )
    db.add(guide)
    project.guide_outdated = False
    project.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(guide)
    return GuideOut.model_validate(guide).model_dump()


@app.get("/api/projects/{project_id}/guides")
def list_guides(project_id: str, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    guides = db.query(ProjectGuide).filter(ProjectGuide.project_id == project.id).order_by(ProjectGuide.version.desc()).all()
    return [GuideOut.model_validate(g).model_dump() for g in guides]


@app.get("/api/projects/{project_id}/threads")
def list_threads(project_id: str, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    rows = db.query(ChatMessage.thread_id).filter(ChatMessage.project_id == project.id).distinct().all()
    return {"project_id": project.id, "threads": [r[0] for r in rows] or ["default"]}


@app.patch("/api/projects/{project_id}/guide/{guide_id}")
def update_guide(project_id: str, guide_id: str, payload: GuideUpdateRequest, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    guide = db.query(ProjectGuide).filter(ProjectGuide.id == guide_id, ProjectGuide.project_id == project.id).first()
    if not guide:
        raise HTTPException(status_code=404, detail="Guide not found in this project.")
    guide.sections = payload.sections
    guide.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(guide)
    return GuideOut.model_validate(guide).model_dump()


@app.get("/api/projects/{project_id}/export/pdf")
def export_pdf(project_id: str, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    reqs = db.query(Requirement).filter(Requirement.project_id == project.id).all()
    qs = db.query(ClarificationQuestion).filter(ClarificationQuestion.project_id == project.id).all()
    decs = db.query(Decision).filter(Decision.project_id == project.id).all()
    conflicts = db.query(ConflictItem).filter(ConflictItem.project_id == project.id).all()
    readiness = calculate_readiness(reqs, qs, conflicts)
    guide = db.query(ProjectGuide).filter(ProjectGuide.project_id == project.id).order_by(ProjectGuide.version.desc()).first()

    pdf_bytes = build_project_pdf(project, reqs, qs, decs, readiness, guide.sections if guide else None)
    safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in project.name)[:50] or "briefready_project"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_spec.pdf"'},
    )


# ---------------------------------------------------------------------------
# Live Research & Official Dataset Portals
# ---------------------------------------------------------------------------

@app.post("/api/research/search")
async def research_search(payload: ResearchSearchRequest):
    return await search_research(payload.query, max_results=payload.max_results, source=payload.source)


@app.get("/api/projects/{project_id}/datasets")
def project_datasets(project_id: str, db: Session = Depends(get_db)):
    project = _get_project_or_404(db, project_id)
    return get_dataset_portal_directory(project.needs_ml, project.domain, project.name, project.objective or "")
