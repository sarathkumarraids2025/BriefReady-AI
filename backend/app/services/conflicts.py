"""Conflict Detection & Scope Change Diffing across Project Versions."""

from __future__ import annotations

import re
from typing import Any, Dict, List

from app.services.language import normalize_for_analysis


CONFLICT_RULES = [
    {
        "title": "Authentication vs. Guest Browsing Conflict",
        "pattern_a": r"\b(only registered users|login required|must log ?in|authenticated users only|no guest access|only logged[- ]?in)\b",
        "pattern_b": r"\b(without log(?:ging)? ?in|guest browse|browse .* without login|visitors? .* browse|no login required|public browsing)\b",
        "description": "One requirement restricts platform access strictly to registered/logged-in users, while another lets visitors browse without logging in.",
        "severity": "high",
    },
    {
        "title": "Payment Model Contradiction (Free vs. Paid)",
        "pattern_a": r"\b(completely free|100% free|no payment|free for all|free platform)\b",
        "pattern_b": r"\b(online payment|subscription|paid plan|checkout|razorpay|stripe|charge users)\b",
        "description": "One requirement states the platform should be free with no payments, while another requires online payment or paid subscriptions.",
        "severity": "high",
    },
    {
        "title": "Offline vs. Real-Time Online-Only Dependency",
        "pattern_a": r"\b(offline[- ]?first|works offline|without internet|no internet needed)\b",
        "pattern_b": r"\b(real[- ]?time live|online[- ]?only|live streaming|instant server sync)\b",
        "description": "Offline-first operation may conflict with strict real-time online-only workflows unless a clear sync/conflict policy is defined.",
        "severity": "medium",
    },
    {
        "title": "Web-Only vs. Native Mobile Requirement",
        "pattern_a": r"\b(web[- ]?only|no mobile app|browser only)\b",
        "pattern_b": r"\b(native android|native ios|flutter app|play store|app store)\b",
        "description": "The brief mixes a web-only constraint with native mobile store delivery.",
        "severity": "medium",
    },
]


def _find_matching_sentence(sentences: List[str], pattern: str) -> str:
    for s in sentences:
        if re.search(pattern, normalize_for_analysis(s), re.IGNORECASE):
            return s.strip()
    return ""


def detect_conflicts(texts: List[str]) -> List[Dict[str, Any]]:
    """Detect semantic contradictions across project statements, requirements, and chat updates."""
    sentences: List[str] = []
    for t in texts:
        if not t:
            continue
        parts = re.split(r"(?<=[.!?।])\s+|\n+", t.strip())
        sentences.extend([p.strip() for p in parts if len(p.strip()) >= 4])

    combined_norm = normalize_for_analysis(" ".join(sentences))
    found: List[Dict[str, Any]] = []

    for rule in CONFLICT_RULES:
        if re.search(rule["pattern_a"], combined_norm, re.IGNORECASE) and re.search(
            rule["pattern_b"], combined_norm, re.IGNORECASE
        ):
            sa = _find_matching_sentence(sentences, rule["pattern_a"])
            sb = _find_matching_sentence(sentences, rule["pattern_b"])
            found.append({
                "title": rule["title"],
                "description": rule["description"],
                "statement_a": sa or "Earlier requirement restricting access/mode",
                "statement_b": sb or "Conflicting statement allowing alternate access/mode",
                "severity": rule["severity"],
            })

    return found


def compute_scope_diff(
    old_reqs: List[Dict[str, Any]],
    new_reqs: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """Compare two requirement snapshots and explain timeline/architecture impact."""
    old_map = {r["title"].strip().lower(): r for r in old_reqs}
    new_map = {r["title"].strip().lower(): r for r in new_reqs}

    added = [
        {"title": r["title"], "status": r["status"], "category": r.get("category", "functional")}
        for k, r in new_map.items()
        if k not in old_map
    ]
    removed = [
        {"title": r["title"], "status": r["status"], "category": r.get("category", "functional")}
        for k, r in old_map.items()
        if k not in new_map
    ]
    modified = []
    for k, nr in new_map.items():
        if k in old_map:
            old_r = old_map[k]
            if old_r.get("status") != nr.get("status") or old_r.get("description") != nr.get("description"):
                modified.append({
                    "title": nr["title"],
                    "old_status": old_r.get("status"),
                    "new_status": nr.get("status"),
                    "note": f"Status changed {old_r.get('status')} → {nr.get('status')}" if old_r.get("status") != nr.get("status") else "Description refined",
                })

    impacts: List[str] = []
    if added:
        impacts.append(f"{len(added)} new requirement(s) added — may expand development effort, APIs, and database tables.")
    if any("payment" in a["title"].lower() for a in added):
        impacts.append("Adding payments introduces gateway integration, webhook security, and transaction logging.")
    if any(w in a["title"].lower() for a in added for w in ("recommend", "ml", "ai", "predict")):
        impacts.append("Adding AI/ML introduces dataset sourcing, model evaluation, and inference pipeline work.")
    if removed:
        impacts.append(f"{len(removed)} requirement(s) removed — confirm stakeholders approve removing them before coding.")
    if modified:
        impacts.append(f"{len(modified)} requirement(s) updated.")
    if not impacts:
        impacts.append("No structural scope delta detected relative to the previous snapshot.")

    summary = f"+{len(added)} added, ~{len(modified)} modified, -{len(removed)} removed."
    return {
        "added_items": added,
        "modified_items": modified,
        "removed_items": removed,
        "change_summary": summary,
        "impact_analysis": " ".join(impacts),
    }
