"""Context-aware Clarification Engine.

Enforces:
- Duplicate question prevention (via normalized question_key)
- Mapping answers back to requirements (e.g. 'Razorpay' -> Payment Gateway CLEARED)
- Saving approved decisions to Project Memory
- Detecting when an answer contradicts an earlier approved decision (prompts confirmation)
- Supporting 'mark unknown' without fabricating answers
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.models import ClarificationQuestion, Decision, Project, Requirement
from app.services.conflicts import detect_conflicts
from app.services.memory import add_memory


def check_decision_conflict(db: Session, project_id: str, question: ClarificationQuestion, answer_text: str) -> Optional[Dict[str, Any]]:
    """Check if the new answer contradicts an active approved decision on the same topic."""
    topic_key = question.question_key.lower()
    existing = (
        db.query(Decision)
        .filter(Decision.project_id == project_id, Decision.superseded_by.is_(None))
        .all()
    )
    for dec in existing:
        if dec.topic.lower() == topic_key or question.impact_area.lower() in dec.topic.lower():
            if dec.decision_value.strip().lower() != answer_text.strip().lower():
                return {
                    "existing_decision_id": dec.id,
                    "topic": dec.topic,
                    "previous_value": dec.decision_value,
                    "new_value": answer_text,
                    "message": f"This conflicts with your earlier approved decision for '{dec.topic}': \"{dec.decision_value}\". Confirm to supersede it.",
                }
    return None


def apply_question_answer(
    db: Session,
    project: Project,
    question: ClarificationQuestion,
    answer: str,
    mark_unknown: bool = False,
    skip: bool = False,
    confirm_override: bool = False,
    is_edit: bool = False,
) -> Dict[str, Any]:
    """Process a user's answer (or edit) to a clarification question and update linked requirements + memory."""
    now = datetime.now(timezone.utc)

    if skip:
        question.status = "skipped"
        question.answered_at = now
        question.updated_at = now
        db.flush()
        return {"status": "skipped", "question_id": question.id, "updated_requirement": None, "conflict": None}

    if mark_unknown:
        question.status = "unknown"
        question.answer_text = "Marked as unknown by user — to be confirmed later."
        question.answered_at = now
        question.updated_at = now
        if question.requirement_id:
            req = db.query(Requirement).filter(Requirement.id == question.requirement_id, Requirement.project_id == project.id).first()
            if req:
                req.approval_state = "unresolved_assumption"
                req.clarification_needed = "User marked this as unknown (To be confirmed)."
        add_memory(
            db,
            project.id,
            content=f"Open question marked UNKNOWN by user: {question.question_text}",
            memory_type="pending_question",
            title=f"Unknown: {question.question_key}",
            source_ref=question.id,
            approval_state="unresolved_assumption",
            importance=0.6,
        )
        db.flush()
        return {"status": "unknown", "question_id": question.id, "updated_requirement": None, "conflict": None}

    cleaned = answer.strip()
    if not cleaned:
        raise ValueError("Answer text cannot be empty unless marking as unknown or skipping.")

    # When editing the same already-answered question directly, treat it as an intentional user edit
    conflict = check_decision_conflict(db, project.id, question, cleaned)
    if conflict and not confirm_override and not is_edit:
        return {
            "status": "needs_confirmation",
            "question_id": question.id,
            "conflict": conflict,
            "updated_requirement": None,
        }

    # If user confirmed override OR explicitly edited their previous answer, supersede old decision
    if conflict and (confirm_override or is_edit):
        old_dec = db.query(Decision).filter(Decision.id == conflict["existing_decision_id"]).first()
        new_dec = Decision(
            project_id=project.id,
            topic=question.question_key,
            decision_value=cleaned,
            rationale=f"Edited answer to clarification: {question.question_text}" if is_edit else f"Updated answer to clarification: {question.question_text}",
            source=f"question:{question.id}",
            approved_by_user=True,
        )
        db.add(new_dec)
        db.flush()
        if old_dec:
            old_dec.superseded_by = new_dec.id
    elif not conflict:
        db.add(
            Decision(
                project_id=project.id,
                topic=question.question_key,
                decision_value=cleaned,
                rationale=f"User answered clarification: {question.question_text}",
                source=f"question:{question.id}",
                approved_by_user=True,
            )
        )

    question.answer_text = cleaned
    question.status = "answered"
    question.answered_at = now
    question.updated_at = now

    # Update project structured fields where applicable
    low = cleaned.lower()
    if question.question_key == "exact_deadline":
        project.timeline = cleaned
    elif question.question_key == "budget":
        project.budget = cleaned
    elif question.question_key == "website_purpose":
        project.objective = f"{cleaned} — {project.original_brief}"
        if "e-commerce" in low or "ecommerce" in low or "shop" in low:
            project.domain = "ecommerce"
        elif "education" in low or "lms" in low or "learning" in low:
            project.domain = "edtech"
        elif "portfolio" in low:
            project.domain = "portfolio"
        elif "business" in low:
            project.domain = "business_web"
    elif question.question_key == "user_roles":
        roles = [p.strip() for p in cleaned.replace("+", ",").replace(" and ", ",").split(",") if p.strip()]
        if roles:
            project.target_users = roles
    elif question.question_key == "payment_gateway":
        deps = list(project.dependencies or [])
        deps = [d for d in deps if "payment gateway provider (to be confirmed" not in d.lower()]
        deps.append(f"Payment Gateway API ({cleaned} — user approved)")
        project.dependencies = deps
    elif question.question_key == "acceptance_criteria":
        ac = list(project.acceptance_criteria or [])
        if cleaned not in ac:
            ac.append(cleaned)
        project.acceptance_criteria = ac
    elif question.question_key == "tech_stack":
        tc = list(project.tech_constraints or [])
        if cleaned not in tc:
            tc.append(cleaned)
        project.tech_constraints = tc

    # Mark existing Project Guide as outdated so user knows scope changed
    project.guide_outdated = True

    # Update linked requirement -> CLEARED + user_approved!
    updated_req_title: Optional[str] = None
    if question.requirement_id:
        req = (
            db.query(Requirement)
            .filter(Requirement.id == question.requirement_id, Requirement.project_id == project.id)
            .first()
        )
        if req:
            # Keep original quote if present, append confirmed clarification verbatim
            prev_src = (req.source_sentence or "").strip()
            addition = f'[Clarified] "{cleaned}"'
            req.source_sentence = f"{prev_src} | {addition}" if prev_src else addition
            req.status = "cleared"
            req.approval_state = "user_approved"
            req.evidence_quality = "high"
            req.classification_reason = f"Confirmed by user in response to clarification question ({question.question_key})."
            req.clarification_needed = ""
            req.description = (
                f"{req.description}\nConfirmed decision: {cleaned}".strip()
                if "Confirmed decision:" not in (req.description or "")
                else f"{req.description.split('Confirmed decision:')[0].strip()}\nConfirmed decision: {cleaned}"
            )
            updated_req_title = req.title

    # Save approved decision to persistent project memory
    add_memory(
        db,
        project.id,
        content=f"Q: {question.question_text} → Approved Answer: {cleaned}",
        memory_type="decision",
        title=f"Decision: {question.question_key}",
        source_ref=question.id,
        approval_state="user_approved",
        importance=0.95,
    )

    # Also detect any newly introduced requirement contradictions
    all_texts = [project.original_brief, cleaned] + [
        r.description for r in db.query(Requirement).filter(Requirement.project_id == project.id).all()
    ]
    new_conflicts = detect_conflicts(all_texts)

    project.updated_at = now
    db.flush()

    return {
        "status": "answered",
        "question_id": question.id,
        "updated_requirement": updated_req_title,
        "conflict": None,
        "detected_requirement_conflicts": new_conflicts,
    }
