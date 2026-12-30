"""Transparent Project Readiness Validation.

Never shows an unexplained or misleading percentage. Every score component and blocking
condition is explicitly disclosed alongside counts of cleared, unclear, missing, and
conflicting requirements.
"""

from __future__ import annotations

from typing import Any, Dict, List

from app.models import ClarificationQuestion, ConflictItem, Requirement


def calculate_readiness(
    requirements: List[Requirement],
    questions: List[ClarificationQuestion],
    conflicts: List[ConflictItem],
) -> Dict[str, Any]:
    total = len(requirements)
    cleared = sum(1 for r in requirements if r.status == "cleared")
    unclear = sum(1 for r in requirements if r.status == "unclear")
    missing = sum(1 for r in requirements if r.status == "missing")

    critical_pending = [
        r.title for r in requirements if r.is_critical and r.status != "cleared"
    ]
    open_conflicts = [c for c in conflicts if c.status == "open"]
    pending_questions = [q for q in questions if q.status == "pending"]
    high_prio_pending = [q for q in pending_questions if q.priority == "high"]

    # Disclosed formula:
    # - 60 pts: Cleared / Total requirements ratio
    # - 20 pts: Zero critical unresolved requirements (proportional deduction)
    # - 10 pts: Answered high-priority questions
    # - 10 pts: Zero open requirement conflicts
    req_ratio = (cleared / total) if total > 0 else 0.0
    req_score = round(req_ratio * 60)

    crit_total = sum(1 for r in requirements if r.is_critical) or 1
    crit_resolved = crit_total - len(critical_pending)
    crit_score = round(max(0.0, crit_resolved / crit_total) * 20)

    high_total = sum(1 for q in questions if q.priority == "high")
    high_score = 10 if high_total == 0 else round(((high_total - len(high_prio_pending)) / high_total) * 10)

    conflict_score = 10 if len(open_conflicts) == 0 else max(0, 10 - len(open_conflicts) * 5)

    score = min(100, req_score + crit_score + high_score + conflict_score)

    # Hard readiness gate: never declare ready while critical decisions or conflicts remain open!
    blockers: List[str] = []
    if critical_pending:
        blockers.append(f"{len(critical_pending)} critical requirement(s) still unclear/missing: {', '.join(critical_pending[:3])}")
    if open_conflicts:
        blockers.append(f"{len(open_conflicts)} open conflict(s) require resolution")
    if high_prio_pending:
        blockers.append(f"{len(high_prio_pending)} high-priority clarification question(s) unanswered")

    if not blockers and total > 0 and score >= 85:
        status = "ready"
        label = "Ready for Execution"
    elif score >= 55 and not open_conflicts:
        status = "partially_ready"
        label = "Partially Ready (Resolve pending items)"
    else:
        status = "needs_clarification"
        label = "Needs Clarification Before Build"

    return {
        "score": score,
        "status": status,
        "label": label,
        "is_ready": status == "ready",
        "counts": {
            "total_requirements": total,
            "cleared": cleared,
            "unclear": unclear,
            "missing": missing,
            "critical_pending": len(critical_pending),
            "pending_questions": len(pending_questions),
            "high_priority_pending": len(high_prio_pending),
            "open_conflicts": len(open_conflicts),
        },
        "critical_pending_titles": critical_pending,
        "blockers": blockers,
        "score_breakdown": [
            {"criterion": "Cleared requirements ratio", "earned": req_score, "max": 60, "detail": f"{cleared}/{total} cleared"},
            {"criterion": "Critical decisions resolved", "earned": crit_score, "max": 20, "detail": f"{len(critical_pending)} critical pending"},
            {"criterion": "High-priority questions answered", "earned": high_score, "max": 10, "detail": f"{len(high_prio_pending)} high-priority unanswered"},
            {"criterion": "No open conflicts", "earned": conflict_score, "max": 10, "detail": f"{len(open_conflicts)} open conflict(s)"},
        ],
        "disclaimer": "Transparent rule-based readiness index calculated from your current requirements, questions, and conflicts. You may still generate a Project Guide with unresolved items clearly labelled.",
    }
