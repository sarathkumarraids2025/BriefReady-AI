"""Persistent, strictly project-isolated memory engine with TF-IDF + cosine retrieval.

Every query MUST filter by `project_id` first — zero possibility of cross-project memory leakage.
Uses scikit-learn TF-IDF vectorization when available (falls back to keyword Jaccard overlap),
so semantic retrieval works locally on SQLite AND on PostgreSQL without external embedding fees.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

from sqlalchemy.orm import Session

from app.models import ChatMessage, Decision, MemoryItem
from app.services.language import normalize_for_analysis

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "have", "will", "should", "need",
    "want", "build", "create", "make", "about", "what", "when", "where", "which", "your",
    "our", "are", "was", "were", "can", "could", "into", "also", "then", "them", "they",
    "oru", "panna", "pannanum", "venum", "irukku", "enna", "eppadi", "athu", "ithu",
}


def extract_keywords(text: str, max_kw: int = 12) -> List[str]:
    norm = normalize_for_analysis(text)
    tokens = re.findall(r"[a-zA-Z0-9\u0B80-\u0BFF]{3,}", norm)
    freq: Dict[str, int] = {}
    for t in tokens:
        tl = t.lower()
        if tl in STOPWORDS:
            continue
        freq[tl] = freq.get(tl, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [k for k, _ in ranked[:max_kw]]


def add_memory(
    db: Session,
    project_id: str,
    content: str,
    memory_type: str = "fact",
    title: str = "",
    source_ref: str = "",
    approval_state: str = "user_fact",
    importance: float = 0.7,
) -> MemoryItem:
    item = MemoryItem(
        project_id=project_id,
        memory_type=memory_type,
        title=title[:200],
        content=content.strip(),
        source_ref=source_ref,
        approval_state=approval_state,
        keywords=extract_keywords(f"{title} {content}"),
        importance=importance,
    )
    db.add(item)
    db.flush()
    return item


def retrieve_relevant_context(
    db: Session,
    project_id: str,
    query: str,
    top_k: int = 6,
) -> Dict[str, Any]:
    """Retrieve ONLY this project's relevant memory items, decisions, and prior chat messages.

    Never sends full chat history blindly — ranks items using TF-IDF cosine similarity + importance.
    """
    memories = (
        db.query(MemoryItem)
        .filter(MemoryItem.project_id == project_id)
        .order_by(MemoryItem.created_at.desc())
        .all()
    )
    decisions = (
        db.query(Decision)
        .filter(Decision.project_id == project_id, Decision.superseded_by.is_(None))
        .order_by(Decision.created_at.desc())
        .all()
    )
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.project_id == project_id)
        .order_by(ChatMessage.created_at.desc())
        .limit(60)
        .all()
    )

    query_norm = normalize_for_analysis(query)

    # Combine searchable documents strictly scoped to this project_id
    candidates: List[Tuple[str, str, str, float]] = []  # (id, kind, text, boost)
    for m in memories:
        candidates.append((m.id, f"memory:{m.memory_type}", f"{m.title}: {m.content}", float(m.importance or 0.7)))
    for d in decisions:
        candidates.append((d.id, "decision:approved", f"{d.topic}: {d.decision_value}", 1.0))
    for msg in messages:
        if msg.role == "user":
            candidates.append((msg.id, "chat:user", msg.content, 0.65))

    scored: List[Tuple[float, str, str, str]] = []
    if candidates:
        docs = [normalize_for_analysis(c[2]) for c in candidates]
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.metrics.pairwise import cosine_similarity

            vec = TfidfVectorizer(ngram_range=(1, 2), max_features=1200)
            matrix = vec.fit_transform(docs + [query_norm])
            sims = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
            for (cid, kind, text, boost), sim in zip(candidates, sims):
                score = float(sim) * 0.8 + (0.2 * boost if sim > 0.01 else 0.05 * boost)
                scored.append((score, cid, kind, text))
        except Exception:
            # Pure Python Jaccard fallback if sklearn unavailable
            qset = set(extract_keywords(query_norm, 20))
            for cid, kind, text, boost in candidates:
                dset = set(extract_keywords(text, 20))
                overlap = len(qset & dset) / max(1, len(qset | dset))
                score = overlap * 0.8 + 0.1 * boost
                scored.append((score, cid, kind, text))

    scored.sort(key=lambda x: -x[0])
    selected = scored[:top_k]

    # Always include at least the project summary memory so core domain is remembered
    summary_mem = next((m for m in memories if m.memory_type == "summary"), None)
    selected_ids = {s[1] for s in selected}
    if summary_mem and summary_mem.id not in selected_ids:
        selected.insert(0, (1.0, summary_mem.id, "memory:summary", f"{summary_mem.title}: {summary_mem.content}"))
        selected = selected[: top_k + 1]

    return {
        "retrieved_items": [
            {"id": cid, "kind": kind, "text": txt[:400], "score": round(score, 3)}
            for score, cid, kind, txt in selected
        ],
        "retrieved_ids": [cid for _, cid, _, _ in selected],
        "active_decisions": [
            {"id": d.id, "topic": d.topic, "value": d.decision_value} for d in decisions[:10]
        ],
        "summary_text": summary_mem.content if summary_mem else "",
    }
