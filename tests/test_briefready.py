"""Automated test suite for BriefReady AI backend covering all 14 required scenarios."""

from __future__ import annotations

import io
import os
import sys
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Ensure backend package is importable
ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

# Use an isolated temporary SQLite database for automated tests
_tmp_db = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp_db.close()
os.environ["DATABASE_URL"] = f"sqlite:///{Path(_tmp_db.name).as_posix()}"
os.environ["LLM_PROVIDER"] = "none"
os.environ["LLM_API_KEY"] = ""

from app.database import init_db  # noqa: E402
from app.main import app  # noqa: E402

init_db()
client = TestClient(app)


def _create_project(brief: str, name: str | None = None, lang: str | None = None) -> dict:
    payload = {"brief": brief}
    if name:
        payload["name"] = name
    if lang:
        payload["preferred_language"] = lang
    resp = client.post("/api/projects", json=payload)
    assert resp.status_code == 200, resp.text
    return resp.json()


def test_1_2_3_clear_unclear_missing_and_assumption_firewall():
    brief = "Build a modern e-commerce website with login and online payment. Complete it quickly."
    prj = _create_project(brief)

    reqs = prj["requirements"]
    cleared = [r for r in reqs if r["status"] == "cleared"]
    unclear = [r for r in reqs if r["status"] == "unclear"]
    missing = [r for r in reqs if r["status"] == "missing"]

    cleared_titles = " | ".join(r["title"] for r in cleared).lower()
    unclear_titles = " | ".join(r["title"] for r in unclear).lower()
    missing_titles = " | ".join(r["title"] for r in missing).lower()

    # Cleared: e-commerce, login, online payment
    assert "e-commerce" in cleared_titles
    assert "login" in cleared_titles
    assert "online payment" in cleared_titles

    # Unclear: modern, quickly
    assert "modern" in unclear_titles
    assert "quickly" in unclear_titles

    # Missing: payment gateway (NOT online payment itself!), deadline, pages, acceptance criteria
    assert "payment gateway" in missing_titles
    assert "deadline" in missing_titles
    assert "pages" in missing_titles
    assert "acceptance" in missing_titles

    # Assumption Firewall: must NOT invent gateway or numeric deadline
    assert prj["timeline"] == "To be confirmed"
    assert prj["budget"] == "To be confirmed"
    for r in cleared:
        assert r["source_sentence"] in brief or len(r["source_sentence"]) >= 5


def test_4_tamil_and_mixed_input():
    ta_brief = "விவசாயிகள் மற்றும் வியாபாரிகளுக்கான ஒரு ஆன்லைன் சந்தையை உருவாக்க வேண்டும்."
    prj_ta = _create_project(ta_brief, lang="ta")
    assert prj_ta["detected_language"] in ("ta", "mixed")
    assert prj_ta["domain"] == "agritech"
    cleared_titles = " | ".join(r["title"] for r in prj_ta["requirements"] if r["status"] == "cleared").lower()
    assert "agriculture marketplace" in cleared_titles

    mixed_brief = "விவசாயிகள் use panna oru agriculture marketplace with login உருவாக்க வேண்டும்."
    prj_mix = _create_project(mixed_brief, lang="ta")
    assert prj_mix["detected_language"] == "mixed"
    assert any("login" in r["title"].lower() for r in prj_mix["requirements"] if r["status"] == "cleared")


def test_5_tanglish_input_semantic_consistency():
    tgl_brief = "Farmers and retailers use panna oru agriculture marketplace create pannanum."
    prj = _create_project(tgl_brief, lang="tanglish")
    assert prj["detected_language"] == "tanglish"
    assert prj["domain"] == "agritech"
    titles = " | ".join(r["title"] for r in prj["requirements"] if r["status"] == "cleared").lower()
    assert "agriculture marketplace" in titles
    assert "farmers" in titles


def test_6_follow_up_answer_updates_requirement_and_memory():
    prj = _create_project("Build an e-commerce website with login and online payment.")
    pg_q = next(q for q in prj["questions"] if q["question_key"] == "payment_gateway")

    resp = client.post(
        f"/api/projects/{prj['id']}/questions/{pg_q['id']}/answer",
        json={"answer": "Razorpay"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["outcome"]["status"] == "answered"

    updated_prj = data["project"]
    pg_req = next(r for r in updated_prj["requirements"] if "gateway" in r["title"].lower())
    assert pg_req["status"] == "cleared"
    assert pg_req["approval_state"] == "user_approved"
    assert "Razorpay" in pg_req["source_sentence"]

    # Approved decision persisted in decisions & memory
    assert any(d["decision_value"] == "Razorpay" for d in updated_prj["decisions"])


def test_7_8_project_memory_and_cross_project_isolation():
    agri = _create_project("My project is an agriculture marketplace for farmers.", name="AgriProj")
    hosp = _create_project("Build a hospital appointment booking portal for doctors and patients.", name="HospProj")

    # Day 2 follow-up in AgriProj
    chat_resp = client.post(
        f"/api/projects/{agri['id']}/chat",
        json={"message": "Add a crop recommendation feature"},
    )
    assert chat_resp.status_code == 200
    reply = chat_resp.json()["assistant_message"]["content"]
    assert "AgriProj" in reply
    assert chat_resp.json()["retrieved_context"]

    # Memory search inside HospProj MUST NOT contain agriculture / crop recommendation
    hosp_mem = client.get(f"/api/projects/{hosp['id']}/memory?q=crop+recommendation+farmer").json()
    combined_hosp = " ".join(m["content"].lower() for m in hosp_mem["memory_items"])
    assert "crop recommendation" not in combined_hosp
    assert "agriculture marketplace" not in combined_hosp

    # AgriProj MUST remember crop recommendation
    agri_detail = client.get(f"/api/projects/{agri['id']}").json()
    assert any("crop recommendation" in r["title"].lower() for r in agri_detail["requirements"])
    assert agri_detail["needs_ml"] is True


def test_9_duplicate_question_prevention_and_override_conflict():
    prj = _create_project("Build an e-commerce website with online payment.")
    qkeys = [q["question_key"] for q in prj["questions"]]
    assert len(qkeys) == len(set(qkeys)), "Duplicate clarification questions detected!"

    # Answer payment_gateway once, then re-answer with conflicting value -> prompts confirmation
    pg_q = next(q for q in prj["questions"] if q["question_key"] == "payment_gateway")
    r1 = client.post(f"/api/projects/{prj['id']}/questions/{pg_q['id']}/answer", json={"answer": "Razorpay"}).json()
    assert r1["outcome"]["status"] == "answered"

    r2 = client.post(f"/api/projects/{prj['id']}/questions/{pg_q['id']}/answer", json={"answer": "Stripe"}).json()
    assert r2["outcome"]["status"] == "needs_confirmation"

    r3 = client.post(
        f"/api/projects/{prj['id']}/questions/{pg_q['id']}/answer",
        json={"answer": "Stripe", "confirm_override": True},
    ).json()
    assert r3["outcome"]["status"] == "answered"

    # Re-analyze must NOT duplicate existing question keys
    re_prj = client.post(
        f"/api/projects/{prj['id']}/reanalyze",
        json={"brief": "Build an e-commerce website with online payment and order tracking.", "label": "Added orders"},
    ).json()
    re_keys = [q["question_key"] for q in re_prj["questions"]]
    assert len(re_keys) == len(set(re_keys))


def test_10_contradictory_requirements_conflict_detector():
    brief = "Only registered users can access the platform. Visitors should browse products without logging in."
    prj = _create_project(brief)
    assert len(prj["conflicts"]) >= 1
    assert any("authentication" in c["title"].lower() or "guest" in c["title"].lower() for c in prj["conflicts"])
    assert prj["readiness"]["is_ready"] is False

    cid = prj["conflicts"][0]["id"]
    resolved = client.patch(
        f"/api/projects/{prj['id']}/conflicts/{cid}",
        json={"status": "resolved", "resolution_note": "Allow public read-only catalog; require login for checkout."},
    ).json()
    assert any(c["id"] == cid and c["status"] == "resolved" for c in resolved["conflicts"])


def test_11_project_version_comparison():
    prj = _create_project("Build an agriculture marketplace for farmers.")
    assert prj["current_version"] == 1

    updated = client.post(
        f"/api/projects/{prj['id']}/reanalyze",
        json={"brief": "Build an agriculture marketplace for farmers with online payment and crop recommendation.", "label": "v2 expansion"},
    ).json()
    assert updated["current_version"] == 2
    assert len(updated["versions"]) == 2
    v2 = next(v for v in updated["versions"] if v["version_number"] == 2)
    assert len(v2["added_items"]) >= 1
    assert "added" in v2["change_summary"].lower()


def test_12_project_guide_generation_and_pdf_export():
    prj = _create_project("Build a hostel outpass management system for students and wardens.")
    assert prj["needs_ml"] is False, "Should NOT force ML on a simple CRUD hostel outpass app!"

    guide = client.post(f"/api/projects/{prj['id']}/guide", json={"proceed_with_unresolved": True}).json()
    assert len(guide["sections"]) == 25
    assert guide["sections"]["16_ai_ml_model_recommendations"]["applicable"] is False
    assert guide["sections"]["17_dataset_recommendations"]["applicable"] is False
    assert "architecture_mermaid" in guide["diagrams"]

    pdf_resp = client.get(f"/api/projects/{prj['id']}/export/pdf")
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")


def test_15_vague_website_login_example_and_inline_chat_questions():
    brief = "Build a modern website quickly and immediately using login credentials."
    prj = _create_project(brief)
    reqs = prj["requirements"]

    cleared = " | ".join(r["title"].lower() for r in reqs if r["status"] == "cleared")
    unclear = " | ".join(r["title"].lower() for r in reqs if r["status"] == "unclear")
    missing = " | ".join(r["title"].lower() for r in reqs if r["status"] == "missing")

    # Confirmed: Website + Login
    assert "web application" in cleared
    assert "login" in cleared
    # Unclear: modern, quickly/immediately
    assert "modern" in unclear
    assert "immediately" in unclear or "quickly" in unclear
    # Missing: purpose, target audience, required pages, specific functionality, deadline, auth method
    assert "purpose" in missing
    assert "target audience" in missing
    assert "pages" in missing
    assert "functionality" in missing
    assert "deadline" in missing
    assert "authentication method" in missing

    # Verify ACTUAL clarification questions are seeded inside Project Chat!
    msgs = client.get(f"/api/projects/{prj['id']}/chat").json()
    q_msgs = [m for m in msgs if (m.get("meta") or {}).get("event") == "clarification_question"]
    assert len(q_msgs) >= 4
    assert any("purpose" in m["content"].lower() for m in q_msgs)

    # Answer a question, then EDIT the answer cleanly without conflict error, and verify guide_outdated
    guide_v1 = client.post(f"/api/projects/{prj['id']}/guide", json={"proceed_with_unresolved": True}).json()
    assert guide_v1["version"] == 1

    purpose_q = next(q for q in prj["questions"] if q["question_key"] == "website_purpose")
    r_ans = client.post(
        f"/api/projects/{prj['id']}/questions/{purpose_q['id']}/answer",
        json={"answer": "Business website"},
    ).json()
    assert r_ans["outcome"]["status"] == "answered"
    assert r_ans["project"]["guide_outdated"] is True

    # Edit previously submitted answer
    r_edit = client.post(
        f"/api/projects/{prj['id']}/questions/{purpose_q['id']}/answer",
        json={"answer": "Portfolio website", "is_edit": True},
    ).json()
    assert r_edit["outcome"]["status"] == "answered"
    assert r_edit["project"]["domain"] == "portfolio"

    # Regenerate guide -> version 2 preserved alongside v1
    guide_v2 = client.post(
        f"/api/projects/{prj['id']}/guide",
        json={"proceed_with_unresolved": True, "language": "ta"},
    ).json()
    assert guide_v2["version"] == 2
    guides = client.get(f"/api/projects/{prj['id']}/guides").json()
    assert len(guides) == 2
    assert "திட்டக் கண்ணோட்டம்" in guide_v2["diagrams"]["section_labels"]["1_project_overview"]


def test_16_dataset_and_research_relevance_rules():
    web_prj = _create_project("Build a business portfolio website with contact page.")
    ds_web = client.get(f"/api/projects/{web_prj['id']}/datasets").json()
    assert ds_web["needs_ml"] is False
    assert ds_web["status"] == "No ML dataset required for this project's current scope."
    assert ds_web["portals"] == []

    ml_prj = _create_project("Build an agriculture crop recommendation ML app using soil data.")
    ds_ml = client.get(f"/api/projects/{ml_prj['id']}/datasets").json()
    assert ds_ml["needs_ml"] is True
    assert ds_ml["task_profile"] is not None
    assert len(ds_ml["portals"]) >= 1

    # Generic noise-only query must return honest empty relevance state
    res = client.post("/api/research/search", json={"query": "modern website software application"}).json()
    assert res["count"] == 0
    assert res["message"] == "No highly relevant research papers found."


def test_17_chat_intents_and_threads():
    prj = _create_project("Build a modern website with login credentials.")
    r1 = client.post(f"/api/projects/{prj['id']}/chat", json={"message": "Show pending questions", "thread_id": "t2"}).json()
    assert "pending" in r1["assistant_message"]["content"].lower()
    threads = client.get(f"/api/projects/{prj['id']}/threads").json()["threads"]
    assert "default" in threads and "t2" in threads


def test_13_invalid_file_upload():
    bad = io.BytesIO(b"binary executable content")
    resp = client.post("/api/uploads/extract", files={"file": ("virus.exe", bad, "application/octet-stream")})
    assert resp.status_code == 400
    assert "unsupported file type" in resp.json()["detail"].lower()

    good_txt = io.BytesIO(b"Build a clinic appointment portal for doctors and patients.")
    resp_ok = client.post("/api/uploads/extract", files={"file": ("brief.txt", good_txt, "text/plain")})
    assert resp_ok.status_code == 200
    assert "clinic appointment" in resp_ok.json()["extracted_text"].lower()


def test_14_api_error_handling():
    assert client.get("/api/projects/prj_does_not_exist").status_code == 404
    assert client.post("/api/projects", json={"brief": "hi"}).status_code == 422
    assert client.get("/api/health").status_code == 200
