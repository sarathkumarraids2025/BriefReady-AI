"""Intelligent Requirement Analyzer with Assumption Firewall & source-sentence grounding.

Strict accuracy rules enforced here (for BOTH LLM API mode and deterministic NLP mode):
1. Every CLEARED / UNCLEAR requirement MUST quote a verbatim source sentence from the input.
2. Never invent payment gateways, exact deadlines, budgets, or tech stacks not stated by the user.
3. Explicitly requested capabilities (e.g., 'online payment') are marked CLEARED, while
   unspecified sub-decisions (e.g., 'payment gateway') are marked MISSING.
4. Vague qualifiers ('modern', 'quickly', 'simple', 'nalla', 'seekiram') are marked UNCLEAR.
5. Tamil, English, and Tanglish produce semantically consistent requirements.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from app.services.language import (
    detect_language,
    detect_uncertain_translation_note,
    localize_options,
    localize_question,
    normalize_for_analysis,
)
from app.services.llm_client import call_llm_json


# ---------------------------------------------------------------------------
# Helper utilities
# ---------------------------------------------------------------------------

def split_sentences(text: str) -> List[str]:
    """Split brief into clean sentences while preserving Tamil/English punctuation."""
    raw = re.split(r"(?<=[.!?।])\s+|\n+", text.strip())
    sentences = [s.strip() for s in raw if s and len(s.strip()) >= 3]
    return sentences if sentences else ([text.strip()] if text.strip() else [])


def find_source_sentence(sentences: List[str], patterns: List[str], full_text: str) -> str:
    """Find the verbatim sentence from the user's original brief matching any concept."""
    for sent in sentences:
        norm = normalize_for_analysis(sent)
        for pat in patterns:
            if re.search(pat, norm, re.IGNORECASE):
                return sent
    return sentences[0] if sentences else full_text.strip()[:240]


def verify_quote_in_text(quote: str, original_text: str) -> bool:
    """Assumption Firewall check: verify an LLM-returned quote actually appears in user text."""
    if not quote or not original_text:
        return False
    norm_q = re.sub(r"\s+", " ", quote.strip().lower()).strip("\"'.,;")
    norm_t = re.sub(r"\s+", " ", original_text.strip().lower())
    return len(norm_q) >= 4 and norm_q in norm_t


def _detect_domain(norm: str) -> Tuple[str, bool, str]:
    """Detect domain and whether ML/AI is genuinely relevant (never force ML unnecessarily)."""
    if re.search(r"\b(crop recommendation|disease detection|predict|prediction|forecast|recommend|recommendation|sentiment|chatbot|nlp|computer vision|object detection|fraud detection|machine learning|deep learning|ai model|llm|rag)\b", norm):
        if re.search(r"\b(agriculture|farmer|farmers|crop|crops|soil)\b", norm):
            return "agritech_ml", True, "ML is genuinely relevant because the brief asks for crop/agricultural prediction or recommendation."
        return "ai_ml", True, "ML/AI is genuinely relevant because intelligent prediction, recommendation, classification, or NLP was explicitly requested."
    if re.search(r"\b(agriculture|farmer|farmers|crop|retailers|mandi|farm)\b", norm):
        return "agritech", False, "Core marketplace needs standard web/backend CRUD & search first. ML is NOT required unless forecasting or crop recommendation is later requested."
    if re.search(r"\b(e-?commerce|shop|store|marketplace|products|cart|checkout|online payment|retailers)\b", norm):
        return "ecommerce", False, "Standard e-commerce workflows rely on deterministic transactional software. ML is optional (e.g., future recommendations) and NOT required for MVP."
    if re.search(r"\b(hospital|patient|doctor|clinic|appointment|health|medical|diagnostics)\b", norm):
        return "healthcare", False, "Appointment & patient management works best with reliable CRUD/scheduling. Do not add ML unless diagnostic assistance is explicitly scoped and validated."
    if re.search(r"\b(student|students|college|school|lms|course|quiz|attendance|teacher|exam|hostel|outpass)\b", norm):
        return "edtech", False, "Administrative and learning workflows are well-served by standard web/API engineering; ML is not mandatory unless adaptive grading/recommendations are requested."
    if re.search(r"\b(expense|finance|budget|invoice|accounting|bank|wallet|upi)\b", norm):
        return "fintech", False, "Financial tracking and invoicing require deterministic accounting rules; ML is optional only if forecasting or anomaly detection is requested."
    return "general_software", False, "No explicit AI/ML requirement was stated; standard software architecture is recommended."


def _infer_project_name(brief: str, domain: str, norm: str) -> str:
    """Create a concise, grounded project title from the actual brief."""
    if re.search(r"\bagriculture\b.*\bmarketplace\b|\bfarmers?\b.*\bmarketplace\b", norm):
        return "Agriculture Marketplace Platform"
    if re.search(r"\be-?commerce\b", norm):
        return "E-Commerce Web Platform"
    if re.search(r"\bhostel\b.*\boutpass\b", norm):
        return "Hostel Outpass Management System"
    if re.search(r"\bhospital\b|\bclinic\b|\bappointment\b", norm):
        return "Healthcare Appointment Platform"
    if re.search(r"\bexpense\b|\bbudget\b", norm):
        return "Expense & Budget Tracker"
    if re.search(r"\bstudent\b|\blms\b|\bcourse\b", norm):
        return "Student Learning Platform"
    words = [w for w in re.findall(r"[A-Za-z0-9]+", brief) if len(w) > 2]
    skip = {"build", "create", "make", "need", "want", "please", "the", "and", "for", "with", "that", "this", "from", "oru", "panna", "pannanum"}
    meaningful = [w.capitalize() for w in words if w.lower() not in skip][:4]
    if meaningful:
        return " ".join(meaningful)
    return domain.replace("_", " ").title() + " Project"


def _extract_exact_budget(text: str) -> str:
    match = re.search(r"(?:₹|Rs\.?|INR|USD|\$|EUR|€)\s?\d[\d,]*(?:\.\d+)?(?:\s?(?:k|K|lakh|lakhs|cr|crore|million|m))?", text, re.IGNORECASE)
    if match:
        return match.group(0).strip()
    match2 = re.search(r"\b\d[\d,]*\s?(?:rupees|inr|dollars|usd|k budget|lakhs?)\b", text, re.IGNORECASE)
    return match2.group(0).strip() if match2 else ""


def _extract_exact_deadline(text: str) -> str:
    # Only extract EXPLICIT numeric dates / durations — NEVER convert 'quickly' or 'soon' into a date!
    patterns = [
        r"\b(?:by|before|deadline[:\s]+)\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b",
        r"\b(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*(?:\s+\d{4})?)\b",
        r"\b(?:in|within)\s+(\d+\s+(?:day|days|week|weeks|month|months|hours))\b",
        r"\b(\d+\s+(?:day|days|week|weeks|month|months)\s+(?:deadline|timeline))\b",
    ]
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return ""


def _extract_payment_gateway(norm: str) -> str:
    gateways = ["razorpay", "stripe", "paypal", "payu", "cashfree", "phonepe", "paytm", "ccavenue", "braintree"]
    found = [g.title() for g in gateways if re.search(rf"\b{g}\b", norm)]
    return ", ".join(found)


def _extract_tech_constraints(text: str) -> List[str]:
    known = [
        ("React", r"\breact(?:\.js)?\b"),
        ("Next.js", r"\bnext(?:\.js)?\b"),
        ("Vue.js", r"\bvue(?:\.js)?\b"),
        ("Angular", r"\bangular\b"),
        ("Flutter", r"\bflutter\b"),
        ("React Native", r"\breact native\b"),
        ("FastAPI", r"\bfastapi\b"),
        ("Django", r"\bdjango\b"),
        ("Flask", r"\bflask\b"),
        ("Node.js", r"\bnode(?:\.js)?\b"),
        ("Express", r"\bexpress(?:\.js)?\b"),
        ("Spring Boot", r"\bspring boot\b"),
        ("PostgreSQL", r"\bpostgres(?:ql)?\b"),
        ("MongoDB", r"\bmongodb\b"),
        ("MySQL", r"\bmysql\b"),
        ("SQLite", r"\bsqlite\b"),
        ("Firebase", r"\bfirebase\b"),
        ("Supabase", r"\bsupabase\b"),
        ("Tailwind CSS", r"\btailwind\b"),
        ("Python", r"\bpython\b"),
        ("TypeScript", r"\btypescript\b"),
        ("AWS", r"\baws\b"),
        ("Vercel", r"\bvercel\b"),
        ("Render", r"\brender\b"),
        ("Docker", r"\bdocker\b"),
    ]
    found = []
    for label, pat in known:
        if re.search(pat, text, re.IGNORECASE):
            found.append(label)
    return found


def _extract_target_users(norm: str) -> List[str]:
    roles = [
        ("Farmers", r"\bfarmers?\b"),
        ("Retailers / Traders", r"\b(?:retailers?|traders?|wholesalers?|buyers?)\b"),
        ("Customers / Buyers", r"\b(?:customers?|shoppers?|users?)\b"),
        ("Sellers / Vendors", r"\b(?:sellers?|vendors?|merchants?)\b"),
        ("Administrators", r"\b(?:admins?|administrators?)\b"),
        ("Students", r"\bstudents?\b"),
        ("Teachers / Faculty", r"\b(?:teachers?|faculty|professors?|instructors?)\b"),
        ("Wardens / Staff", r"\b(?:wardens?|staff)\b"),
        ("Doctors", r"\bdoctors?\b"),
        ("Patients", r"\bpatients?\b"),
        ("Visitors / Guests", r"\b(?:visitors?|guests?)\b"),
        ("Freelancers", r"\bfreelancers?\b"),
        ("Developers", r"\bdevelopers?\b"),
    ]
    out = []
    for label, pat in roles:
        if re.search(pat, norm):
            # Avoid adding generic "Customers / Buyers" if specific "Farmers" & "Retailers" already matched without explicit customer word
            if label == "Customers / Buyers" and re.search(r"\bfarmers?\b|\bstudents?\b|\bpatients?\b", norm) and not re.search(r"\bcustomers?\b|\bshoppers?\b", norm):
                continue
            out.append(label)
    return list(dict.fromkeys(out))


# ---------------------------------------------------------------------------
# Deterministic Rule-Based NLP Analyzer (transparent, grounded, zero hallucinations)
# ---------------------------------------------------------------------------

def deterministic_analyze(brief: str, preferred_language: Optional[str] = None) -> Dict[str, Any]:
    detected_lang = detect_language(brief)
    ui_lang = preferred_language or ("en" if detected_lang == "en" else ("ta" if detected_lang == "ta" else "tanglish"))
    sentences = split_sentences(brief)
    norm = normalize_for_analysis(brief)

    domain, needs_ml, ml_justification = _detect_domain(norm)
    project_name = _infer_project_name(brief, domain, norm)
    target_users = _extract_target_users(norm)
    tech_constraints = _extract_tech_constraints(brief)
    explicit_budget = _extract_exact_budget(brief)
    explicit_deadline = _extract_exact_deadline(brief)
    explicit_gateway = _extract_payment_gateway(norm)

    requirements: List[Dict[str, Any]] = []
    deliverables: List[Dict[str, Any]] = []
    dependencies: List[str] = []
    questions: List[Dict[str, Any]] = []
    seen_q_keys: set[str] = set()

    def add_req(
        title: str,
        description: str,
        category: str,
        status: str,
        source_sentence: str,
        reason: str,
        evidence_quality: str,
        clarification_needed: str = "",
        approval_state: str = "user_fact",
        is_critical: bool = False,
        priority: Optional[str] = None,
    ):
        # Avoid exact duplicates
        if any(r["title"].lower() == title.lower() for r in requirements):
            return
        computed_priority = priority or ("high" if is_critical else ("medium" if status in ("unclear", "missing") else "medium"))
        requirements.append({
            "title": title,
            "description": description,
            "category": category,
            "status": status,
            "source_sentence": source_sentence,
            "classification_reason": reason,
            "evidence_quality": evidence_quality,
            "clarification_needed": clarification_needed,
            "approval_state": approval_state,
            "priority": computed_priority,
            "is_critical": is_critical,
        })

    def add_q(
        key: str,
        en_text: str,
        priority: str,
        priority_reason: str,
        impact_area: str,
        suggested_options: List[str],
        req_title: Optional[str] = None,
        input_type: str = "choice",
    ):
        if key in seen_q_keys:
            return
        seen_q_keys.add(key)
        questions.append({
            "question_key": key,
            "question_text": localize_question(key, en_text, ui_lang),
            "language": ui_lang,
            "priority": priority,
            "priority_reason": priority_reason,
            "impact_area": impact_area,
            "suggested_options": localize_options(key, suggested_options, ui_lang),
            "input_type": input_type,
            "requirement_title": req_title,
        })

    # 1. Core Platform / Product Type (CLEARED)
    core_checks = [
        (r"\bagriculture\b.*\bmarketplace\b|\bfarmers?\b.*\bmarketplace\b|\bfarm\b.*\bmarketplace\b", "Agriculture Marketplace Platform", "Build an online marketplace connecting agricultural producers with buyers/retailers.", "functional"),
        (r"\be-?commerce\b", "E-Commerce Website / Store", "Build an e-commerce platform enabling online product browsing and purchasing.", "functional"),
        (r"\bmarketplace\b", "Online Marketplace", "Build a two-sided marketplace platform connecting suppliers and buyers.", "functional"),
        (r"\bhostel\b.*\boutpass\b", "Hostel Outpass Management", "Digital outpass request, approval, and tracking workflow for hostel students.", "functional"),
        (r"\bhospital\b|\bclinic\b", "Healthcare Management Platform", "Web/mobile system for healthcare services and patient workflows.", "functional"),
        (r"\bexpense\b|\binvoice\b|\baccounting\b", "Finance / Expense Management", "System for recording, categorizing, and tracking expenses or invoices.", "functional"),
        (r"\bwebsite\b", "Web Application / Website", "Public or authenticated web application accessible through browsers.", "functional"),
        (r"\bmobile\s+app\b|\bandroid\b|\bios\b|\bflutter\b", "Mobile Application", "Mobile-friendly or native/cross-platform mobile app experience.", "functional"),
        (r"\bdashboard\b", "Analytics / Management Dashboard", "Centralized dashboard view for monitoring key project metrics and actions.", "feature"),
        (r"\bchatbot\b", "Conversational Chatbot", "Interactive chat interface answering user queries.", "feature"),
    ]
    matched_core = False
    for pat, title, desc, cat in core_checks:
        if re.search(pat, norm):
            # Only add generic "Website" if no more specific website type matched
            if title == "Web Application / Website" and matched_core:
                continue
            if title == "Online Marketplace" and any(r["title"] == "Agriculture Marketplace Platform" for r in requirements):
                continue
            src = find_source_sentence(sentences, [pat], brief)
            add_req(
                title=title,
                description=desc,
                category=cat,
                status="cleared",
                source_sentence=src,
                reason="Explicitly requested in the original project brief.",
                evidence_quality="high",
                approval_state="user_fact",
                is_critical=True,
            )
            deliverables.append({"title": title, "status": "planned", "note": "Derived directly from brief"})
            matched_core = True

    if not matched_core:
        first_sent = sentences[0] if sentences else brief
        add_req(
            title="Core Project Application",
            description=f"Build the primary solution described in the brief: {first_sent[:160]}",
            category="objective",
            status="unclear",
            source_sentence=first_sent,
            reason="The brief describes an initial idea, but the exact product type and core workflow need sharper scoping.",
            evidence_quality="low",
            clarification_needed="What exact core workflow should users complete in Version 1?",
            approval_state="unresolved_assumption",
            is_critical=True,
        )

    # 2. Explicit Feature Extractions (CLEARED)
    feature_checks = [
        (r"\blogin\b|\bsign\s*in\b|\bauthentication\b|\bauth\b|\bregister\b|\baccount\b", "User Authentication / Login", "Support user login/authentication and account access control.", "functional", False, "auth_method"),
        (r"\bonline payment\b|\bpayments?\b|\bcheckout\b|\bpay online\b", "Online Payment Functionality", "Allow users to complete payments online during transactions.", "functional", True, "payment_gateway"),
        (r"\bcrop recommendation\b|\brecommendation\b", "Recommendation Feature", "Provide intelligent recommendations based on user or domain inputs.", "feature", True, "ml_scope"),
        (r"\bsearch\b|\bfilter\b", "Search and Filtering", "Allow users to search and filter listings/records efficiently.", "feature", False, None),
        (r"\bcart\b|\bshopping cart\b", "Shopping Cart", "Let users collect items before placing an order.", "feature", False, None),
        (r"\border\b|\border tracking\b", "Order Management & Tracking", "Track order placement, status changes, and history.", "feature", False, None),
        (r"\badmin\b|\badmin panel\b", "Admin Management Panel", "Administrative interface to manage users, content, or approvals.", "feature", False, None),
        (r"\bnotification\b|\balert\b|\bsms\b|\bemail\b|\bwhatsapp\b", "Notifications & Alerts", "Send timely updates/alerts to users on important events.", "feature", False, "notifications_channel"),
        (r"\bbooking\b|\bappointment\b", "Booking / Appointment Scheduling", "Enable scheduling, viewing, and managing appointments or bookings.", "feature", True, None),
        (r"\breport\b|\banalytics\b|\bexport\b|\bpdf\b", "Reporting & Export", "Generate structured reports or exportable summaries.", "feature", False, None),
        (r"\bupload\b|\bdocument\b|\bocr\b|\bpdf\b", "Document / File Upload", "Accept and process user-uploaded documents or media.", "feature", False, None),
        (r"\bchat\b|\bmessaging\b", "Real-Time or Persistent Chat", "Support messaging or conversation history between users or with an assistant.", "feature", False, None),
        (r"\binventory\b|\bstock\b", "Inventory Management", "Track available stock/quantities accurately.", "feature", False, None),
        (r"\bdelivery\b|\blogistics\b|\bshipping\b", "Delivery / Logistics Workflow", "Handle shipping, pickup, or delivery coordination.", "feature", False, "logistics_delivery"),
        (r"\breview\b|\brating\b", "Ratings & Reviews", "Allow users to rate and review products or services.", "feature", False, None),
        (r"\bmultilingual\b|\btamil\b|\btanglish\b|\blanguage\b", "Multilingual Support", "Support multiple user interface/input languages.", "non_functional", False, "language_support"),
        (r"\bdark mode\b|\btheme\b", "Theme Support (Light/Dark)", "Support configurable light and dark visual themes.", "non_functional", False, None),
        (r"\brole\b|\bpermissions?\b|\bonly registered\b", "Role-Based Access Control", "Restrict screens or actions based on user authentication status and role.", "functional", True, None),
    ]

    has_payment = False
    has_login = False
    has_delivery = False
    has_reco = False
    has_notif = False

    for pat, title, desc, cat, is_crit, follow_key in feature_checks:
        if re.search(pat, norm):
            src = find_source_sentence(sentences, [pat], brief)
            add_req(
                title=title,
                description=desc,
                category=cat,
                status="cleared",
                source_sentence=src,
                reason="Explicitly mentioned in the project brief.",
                evidence_quality="high",
                approval_state="user_fact",
                is_critical=is_crit,
            )
            deliverables.append({"title": title, "status": "planned", "note": "Requested in brief"})
            if follow_key == "payment_gateway":
                has_payment = True
            elif follow_key == "auth_method":
                has_login = True
            elif follow_key == "logistics_delivery":
                has_delivery = True
            elif follow_key == "ml_scope":
                has_reco = True
            elif follow_key == "notifications_channel":
                has_notif = True

    # Target users explicitly named => CLEARED
    if target_users:
        src = find_source_sentence(sentences, [r"\bfarmers?\b", r"\bretailers?\b", r"\bstudents?\b", r"\bdoctors?\b", r"\bpatients?\b", r"\bcustomers?\b", r"\badmins?\b", r"\bsellers?\b", r"\bvisitors?\b"], brief)
        add_req(
            title=f"Target User Groups ({', '.join(target_users[:3])})",
            description=f"Platform must serve: {', '.join(target_users)}.",
            category="user_role",
            status="cleared",
            source_sentence=src,
            reason="Target user roles were directly named in the brief.",
            evidence_quality="high",
            approval_state="user_fact",
            is_critical=False,
        )

    # Tech stack explicitly mentioned => CLEARED
    if tech_constraints:
        src = find_source_sentence(sentences, [re.escape(tech_constraints[0])], brief)
        add_req(
            title="Specified Technology Constraints",
            description=f"Requested technologies: {', '.join(tech_constraints)}.",
            category="constraint",
            status="cleared",
            source_sentence=src,
            reason="Explicit technology preferences found in the brief.",
            evidence_quality="high",
            approval_state="user_fact",
            is_critical=False,
        )

    # 3. Payment Gateway check (DO NOT mark 'online payment' missing if requested — only mark GATEWAY missing!)
    if has_payment:
        if explicit_gateway:
            add_req(
                title="Payment Gateway Provider",
                description=f"Integrate {explicit_gateway} as specified.",
                category="dependency",
                status="cleared",
                source_sentence=find_source_sentence(sentences, [explicit_gateway.split(",")[0].lower()], brief),
                reason="Payment gateway provider explicitly stated in the brief.",
                evidence_quality="high",
                approval_state="user_fact",
                is_critical=True,
            )
            dependencies.append(f"Payment Gateway API ({explicit_gateway})")
        else:
            dependencies.append("Payment Gateway Provider (To be confirmed — NOT assumed)")
            add_req(
                title="Payment Gateway Selection",
                description="Online payment is requested, but the specific payment gateway provider is NOT specified. Do not assume Razorpay or Stripe without confirmation.",
                category="dependency",
                status="missing",
                source_sentence="",
                reason="Online payment was requested, yet no gateway provider was named. Choosing one affects SDK, webhooks, fees, and compliance.",
                evidence_quality="none",
                clarification_needed="Which payment gateway should be integrated (e.g., Razorpay, Stripe, UPI, Cash on Delivery)?",
                approval_state="unresolved_assumption",
                is_critical=True,
            )
            add_q(
                "payment_gateway",
                "Which payment gateway should the application support?",
                priority="high",
                priority_reason="Blocks backend checkout API, webhook verification, merchant KYC, and security compliance.",
                impact_area="payments & integration",
                suggested_options=["Razorpay (India/UPI)", "Stripe (Global)", "PayU / Cashfree", "Cash on Delivery only (MVP)"],
                req_title="Payment Gateway Selection",
            )

    # 4. Vague / Ambiguous phrases => UNCLEAR (Assumption Firewall!)
    vague_rules = [
        (r"\bmodern\b|\bsleek\b|\battractive\b|\bbeautiful\b|\bgood design\b", "Visual Design Style ('modern' / 'attractive')", "The brief mentions a subjective visual quality without concrete references, typography, colour palette, or layout examples.", "design_style", "medium", "Shapes UI design direction and prevents rework during frontend review.", ["Minimal and modern", "Professional corporate", "Creative and colourful", "Custom preference"]),
        (r"\bquickly\b|\bimmediately\b|\bfast\b|\basap\b|\burgent\b|\bsoon\b|\bseekiram\b", "Timeline Qualifier ('quickly' / 'immediately' / 'ASAP')", "Urgency is stated without a specific calendar deadline or milestone date. BriefReady will NOT invent a deadline.", "exact_deadline", "high", "Determines MVP scope, feature prioritization, and resource allocation.", ["Within 1 week", "2–4 weeks", "1–2 months", "Flexible / No fixed date"]),
        (r"\bsimple\b|\beasy to use\b|\buser[- ]?friendly\b", "Usability Goal ('simple' / 'easy to use')", "Subjective usability target with no measurable UX goal (e.g., mobile-first, step count, accessibility target).", "acceptance_criteria", "medium", "Clarifies what usability verification should actually test.", ["Mobile-first responsive layout", "WCAG AA contrast & keyboard nav", "3-click core workflow"]),
        (r"\bscalable\b|\bhigh performance\b|\bsecure\b", "Non-Functional Target (Scale / Security)", "Quality attribute is requested without measurable thresholds (concurrent users, response time, compliance standard).", "scale_nfr", "medium", "Determines hosting tier, caching, and security controls.", ["< 100 pilot users", "100–5,000 active users", "Standard HTTPS + hashed password auth"]),
    ]
    for pat, title, desc, qkey, prio, preason, opts in vague_rules:
        if re.search(pat, norm):
            # If explicit deadline exists, don't flag 'quickly'/'immediately' as missing date
            if qkey == "exact_deadline" and explicit_deadline:
                continue
            src = find_source_sentence(sentences, [pat], brief)
            add_req(
                title=title,
                description=desc,
                category="non_functional" if "Design" in title or "Usability" in title or "Scale" in title else "timeline",
                status="unclear",
                source_sentence=src,
                reason="Phrase is present in the brief but lacks objective, testable detail.",
                evidence_quality="low",
                clarification_needed=f"Please specify concrete expectations for: {title}.",
                approval_state="unresolved_assumption",
                is_critical=(prio == "high"),
                priority=prio,
            )
            add_q(
                qkey,
                "What is your expected completion date?" if qkey == "exact_deadline" else ("What design style do you prefer?" if qkey == "design_style" else f"What specific target defines '{title}'?"),
                priority=prio,
                priority_reason=preason,
                impact_area="timeline" if qkey == "exact_deadline" else "quality & ux",
                suggested_options=opts,
                req_title=title,
                input_type="date" if qkey == "exact_deadline" else "choice",
            )

    # 4b. Website Purpose / Specific Functionality missing on generic briefs
    is_generic_site = domain == "general_software" and bool(re.search(r"\b(website|web app|app|platform|portal)\b", norm))
    if is_generic_site:
        add_req(
            title="Website Purpose / Business Goal",
            description="The request asks for a website/app without stating its main purpose (e.g., business, e-commerce, portfolio, education).",
            category="objective",
            status="missing",
            source_sentence="",
            reason="Every design, page, and backend decision depends on the core purpose of the website.",
            evidence_quality="none",
            clarification_needed="What is the main purpose of your website?",
            approval_state="unresolved_assumption",
            is_critical=True,
            priority="high",
        )
        add_q(
            "website_purpose",
            "What is the main purpose of your website?",
            priority="high",
            priority_reason="Determines pages, database entities, user journeys, and technical architecture.",
            impact_area="core purpose",
            suggested_options=["Business website", "E-commerce website", "Portfolio website", "Educational website", "Other"],
            req_title="Website Purpose / Business Goal",
            input_type="choice",
        )

    specific_feature_count = sum(1 for r in requirements if r["status"] == "cleared" and r["category"] in ("feature", "functional") and "login" not in r["title"].lower() and "web application" not in r["title"].lower())
    if is_generic_site and specific_feature_count == 0:
        add_req(
            title="Specific Functionality / Core Features",
            description="Beyond building the site and login, no specific user workflows or core features were described.",
            category="functional",
            status="missing",
            source_sentence="",
            reason="Cannot scope backend APIs, database tables, or implementation effort without knowing what logged-in users do.",
            evidence_quality="none",
            clarification_needed="What specific actions should users be able to perform after logging in?",
            approval_state="unresolved_assumption",
            is_critical=True,
            priority="high",
        )
        add_q(
            "specific_functionality",
            "What key actions or features should users be able to use after logging in?",
            priority="high",
            priority_reason="Defines backend routes, data schema, and primary frontend screens.",
            impact_area="core features",
            suggested_options=["View personal dashboard & profile", "Create, edit & manage records (CRUD)", "Browse & submit forms/requests", "Upload documents & download reports"],
            req_title="Specific Functionality / Core Features",
            input_type="choice",
        )

    # 4c. Target audience explicitly flagged as MISSING when absent
    if not target_users:
        add_req(
            title="Target Audience / User Roles",
            description="Target users were not identified in the request (e.g., customers, students, employees, admins).",
            category="user_role",
            status="missing",
            source_sentence="",
            reason="User roles directly determine permissions, dashboards, navigation, and onboarding.",
            evidence_quality="none",
            clarification_needed="Who are the primary users and roles for this application?",
            approval_state="unresolved_assumption",
            is_critical=True,
            priority="high",
        )

    # 5. Missing Critical Information (only if not explicitly provided!)
    if explicit_deadline:
        add_req(
            title="Project Deadline / Timeline",
            description=f"Specified target timeline: {explicit_deadline}.",
            category="timeline",
            status="cleared",
            source_sentence=find_source_sentence(sentences, [re.escape(explicit_deadline.split()[0])], brief),
            reason="Explicit deadline/duration extracted verbatim from the brief.",
            evidence_quality="high",
            approval_state="user_fact",
            is_critical=True,
            priority="high",
        )
    else:
        add_req(
            title="Exact Deadline / Target Date",
            description="Exact deadline: To be confirmed. No calendar date or duration was provided.",
            category="timeline",
            status="missing",
            source_sentence="",
            reason="Timeline is required to plan phases and distinguish MVP from post-launch features. Never invent a deadline.",
            evidence_quality="none",
            clarification_needed="What is the exact deadline or target delivery date?",
            approval_state="unresolved_assumption",
            is_critical=True,
            priority="high",
        )
        add_q(
            "exact_deadline",
            "What is your expected completion date?",
            priority="high",
            priority_reason="Directly controls MVP vs. future-phase scoping and milestone scheduling.",
            impact_area="schedule & scope",
            suggested_options=["Within 1 week", "2–4 weeks", "1–2 months", "No fixed deadline yet"],
            req_title="Exact Deadline / Target Date",
            input_type="date",
        )

    # Required pages / screens
    has_pages = bool(re.search(r"\b(home page|landing page|login page|dashboard page|checkout page|product page|profile page|screens?:|pages?:)\b", norm))
    if not has_pages:
        add_req(
            title="Required Pages / Screens",
            description="No complete list of required pages or app screens was provided.",
            category="deliverable",
            status="missing",
            source_sentence="",
            reason="Defines exact UI scope, navigation structure, and frontend effort.",
            evidence_quality="none",
            clarification_needed="Which exact pages or screens are mandatory for Version 1?",
            approval_state="unresolved_assumption",
            is_critical=False,
        )
        add_q(
            "required_pages",
            "Which specific pages or screens are required in Version 1?",
            priority="medium",
            priority_reason="Establishes exact frontend scope and prevents unrequested screen creep.",
            impact_area="ui & navigation",
            suggested_options=["Home, Listing, Detail, Checkout/Action, Admin", "Landing, Auth, Dashboard, Profile, Settings", "Single-page workspace"],
            req_title="Required Pages / Screens",
        )

    # Acceptance criteria
    has_accept = bool(re.search(r"\b(acceptance criteria|done when|must pass|success metric|kpi|verified by)\b", norm))
    if not has_accept:
        add_req(
            title="Acceptance Criteria",
            description="No measurable criteria define when the delivered project is complete and accepted.",
            category="acceptance",
            status="missing",
            source_sentence="",
            reason="Prevents ambiguity during QA testing and project handover.",
            evidence_quality="none",
            clarification_needed="How will you verify the project is complete and ready for handover?",
            approval_state="unresolved_assumption",
            is_critical=False,
            priority="medium",
        )
        add_q(
            "acceptance_criteria",
            "What acceptance criteria will confirm that Version 1 is complete?",
            priority="medium",
            priority_reason="Needed to write automated tests and prevent handover disputes.",
            impact_area="qa & testing",
            suggested_options=["End-to-end user flow works with persistence", "Deployed public URL + mobile responsive", "Automated test suite passes"],
            req_title="Acceptance Criteria",
        )

    # Budget
    if explicit_budget:
        add_req(
            title="Specified Budget",
            description=f"Explicit budget mentioned: {explicit_budget}.",
            category="budget",
            status="cleared",
            source_sentence=find_source_sentence(sentences, [r"\d"], brief),
            reason="Numeric budget constraint extracted directly from the brief.",
            evidence_quality="high",
            approval_state="user_fact",
            is_critical=False,
        )
    else:
        add_req(
            title="Budget / Hosting Cost Limit",
            description="Budget: To be confirmed. No financial constraint or free-tier preference was stated.",
            category="budget",
            status="missing",
            source_sentence="",
            reason="Helps avoid recommending paid cloud/AI APIs when a free-tier stack is needed.",
            evidence_quality="none",
            clarification_needed="Is there a budget or should only free-tier services be recommended?",
            approval_state="unresolved_assumption",
            is_critical=False,
        )
        add_q(
            "budget",
            "What is the budget or hosting cost constraint (e.g., free-tier only vs. paid APIs)?",
            priority="low",
            priority_reason="Guides infrastructure tier and paid vs. open-source API recommendations.",
            impact_area="budget & hosting",
            suggested_options=["₹0 / Free-tier only", "Small student/MVP budget", "Commercial cloud budget"],
            req_title="Budget / Hosting Cost Limit",
        )

    # Authentication method details (explicitly missing if login requested without method!)
    if has_login and not re.search(r"\b(otp|google sign|oauth|email/password|email and password|jwt|sso|magic link|2fa|biometric)\b", norm):
        add_req(
            title="Authentication Method Details",
            description="Login credentials are required, but the exact authentication flow (Email/Password, Mobile OTP, Google OAuth, 2FA, password reset) is not specified.",
            category="security",
            status="missing",
            source_sentence="",
            reason="Authentication mechanism determines security controls, email/SMS integrations, and database fields.",
            evidence_quality="none",
            clarification_needed="Which authentication method(s) and account recovery features are required?",
            approval_state="unresolved_assumption",
            is_critical=False,
            priority="medium",
        )
        add_q(
            "auth_method",
            "Which authentication method should be supported?",
            priority="medium",
            priority_reason="Determines auth backend setup, OTP/SMS vendor needs, and security flow.",
            impact_area="security & auth",
            suggested_options=["Email + Password", "Mobile OTP (SMS)", "Google Sign-In (OAuth)", "Email + Password with 2FA"],
            req_title="Authentication Method Details",
            input_type="choice",
        )

    # Domain-specific smart questions
    if domain in ("agritech", "agritech_ml"):
        if not has_delivery:
            add_q(
                "logistics_delivery",
                "How should product delivery, pickup, and price negotiation between farmers and retailers work?",
                priority="high",
                priority_reason="Core transaction workflow for an agriculture marketplace.",
                impact_area="core workflow",
                suggested_options=["Direct buyer pickup", "Platform-managed delivery", "Fixed price listing", "Bid/offer negotiation"],
            )
        if not re.search(r"\b(offline|rural|low bandwidth|2g|3g)\b", norm):
            add_q(
                "offline_low_bandwidth",
                "Should the platform support low-bandwidth or rural internet conditions?",
                priority="medium",
                priority_reason="Critical usability factor if farmers access the platform on mobile networks.",
                impact_area="accessibility & reliability",
                suggested_options=["Lightweight responsive web (PWA)", "Standard web app", "Offline-first sync"],
            )
        if not re.search(r"\b(tamil|english|hindi|regional|multilingual)\b", norm):
            add_q(
                "language_support",
                "Which user interface languages should farmers and retailers be able to use?",
                priority="medium",
                priority_reason="Improves adoption for regional agricultural users.",
                impact_area="localization",
                suggested_options=["English + Tamil", "English only", "English + Tamil + Hindi"],
            )

    if has_reco or needs_ml:
        if not re.search(r"\b(dataset|csv|kaggle|soil data|weather api)\b", norm):
            add_q(
                "ml_scope",
                "Do you already have a dataset or external data source for the recommendation/prediction feature?",
                priority="high",
                priority_reason="ML feature feasibility, model choice, and accuracy depend directly on real training data.",
                impact_area="data & ml",
                suggested_options=["No dataset yet — need open/public data", "Yes, CSV/tabular data available", "Start with rule-based logic"],
            )
        dependencies.append("Training dataset / feature inputs for AI/ML model (To be verified)")

    if not target_users:
        add_q(
            "user_roles",
            "Who are the primary user roles and what permissions does each role need?",
            priority="high",
            priority_reason="Role model drives database schema, navigation, and authorization rules.",
            impact_area="users & access",
            suggested_options=["Single user role", "Customer + Admin", "Buyer + Seller + Admin", "Student + Staff + Admin"],
            req_title="Target Audience / User Roles",
            input_type="choice",
        )

    if not tech_constraints:
        add_q(
            "tech_stack",
            "Are there any mandatory technology stack constraints?",
            priority="low",
            priority_reason="If unconstrained, BriefReady recommends a maintainable modern default stack.",
            impact_area="architecture",
            suggested_options=["No preference — recommend best fit", "React + FastAPI + PostgreSQL", "Next.js + Node + MongoDB", "Flutter + Firebase"],
        )

    if has_notif and not re.search(r"\b(sms|whatsapp|push|email)\b", norm):
        add_q(
            "notifications_channel",
            "Which notification channel(s) should be integrated?",
            priority="low",
            priority_reason="Determines whether third-party messaging providers (SMTP/SMS/WhatsApp) are needed.",
            impact_area="integrations",
            suggested_options=["In-app + Email", "SMS / WhatsApp", "Web/Mobile Push"],
        )

    # Sort questions High -> Medium -> Low
    prio_rank = {"high": 0, "medium": 1, "low": 2}
    questions.sort(key=lambda q: prio_rank.get(q["priority"], 3))

    # Build deliverables checklist
    if not any(d["title"] == "Requirement & Architecture Spec" for d in deliverables):
        deliverables.append({"title": "Requirement & Architecture Spec", "status": "in_progress", "note": "Generated by BriefReady"})
    deliverables.append({"title": "Database Schema & API Contract", "status": "planned", "note": "Recommended engineering deliverable"})
    deliverables.append({"title": "Automated Tests & Verification Report", "status": "planned", "note": "Required before declaring production-ready"})
    deliverables.append({"title": "Deployment Setup & README", "status": "planned", "note": "Hosting target to be confirmed"})

    # Objective & Problem Statement (grounded strictly in brief)
    objective = sentences[0] if sentences else brief.strip()
    problem_statement = (
        f"Users ({', '.join(target_users)}) need a reliable, structured solution to achieve: {objective}"
        if target_users
        else f"The project addresses the need stated in the brief: {objective}"
    )

    uncertain_note = detect_uncertain_translation_note(brief, detected_lang)
    analysis_notes = (
        "Analyzed using BriefReady's transparent deterministic NLP engine (verbatim source quotes verified; "
        "no deadlines, payment gateways, or budgets invented). Configure LLM_PROVIDER and LLM_API_KEY in .env "
        "for deeper free-form LLM synthesis."
    )
    if uncertain_note:
        analysis_notes = f"{uncertain_note} {analysis_notes}"

    return {
        "name": project_name,
        "detected_language": detected_lang,
        "preferred_language": ui_lang,
        "domain": domain,
        "summary": f"Brief analyzed in {detected_lang.upper()} mode. Found {sum(1 for r in requirements if r['status']=='cleared')} cleared, {sum(1 for r in requirements if r['status']=='unclear')} unclear, and {sum(1 for r in requirements if r['status']=='missing')} missing requirements.",
        "objective": objective,
        "problem_statement": problem_statement,
        "target_users": target_users,
        "deliverables": deliverables,
        "tech_constraints": tech_constraints,
        "budget": explicit_budget or "To be confirmed",
        "timeline": explicit_deadline or "To be confirmed",
        "responsibilities": [],
        "acceptance_criteria": [],
        "dependencies": list(dict.fromkeys(dependencies)),
        "needs_ml": needs_ml,
        "ml_justification": ml_justification,
        "requirements": requirements,
        "questions": questions,
        "analysis_mode": "deterministic_nlp",
        "analysis_notes": analysis_notes,
    }


# ---------------------------------------------------------------------------
# Public async entry point: tries configured LLM API, validates strictly, or uses deterministic NLP
# ---------------------------------------------------------------------------

async def analyze_brief(brief: str, preferred_language: Optional[str] = None) -> Dict[str, Any]:
    """Analyze a project brief with Assumption Firewall verification."""
    base = deterministic_analyze(brief, preferred_language=preferred_language)
    ui_lang = base["preferred_language"]

    system_prompt = (
        "You are BriefReady AI, an ultra-strict requirement analysis engine.\n"
        "RULES (NON-NEGOTIABLE):\n"
        "1. Classify requirements into EXACTLY three statuses: 'cleared', 'unclear', 'missing'.\n"
        "2. For 'cleared' and 'unclear', `source_sentence` MUST be a VERBATIM substring from the user brief.\n"
        "3. NEVER invent payment gateways, exact deadlines, budgets, or tech stacks.\n"
        "4. If user says 'online payment', mark Online Payment as 'cleared' and Payment Gateway Selection as 'missing'.\n"
        "5. If user says 'quickly' or 'modern', mark them as 'unclear'. Never convert 'quickly' into days.\n"
        "6. Keep technical terms accurate when responding in Tamil or Tanglish.\n"
        f"7. Write clarification questions in language code: {ui_lang} (en=English, ta=Tamil, tanglish=Tamil in Latin letters).\n"
        "Return JSON with keys: name, domain, objective, problem_statement, target_users (list), needs_ml (bool), ml_justification (str), "
        "requirements (list of {title, description, category, status, source_sentence, classification_reason, evidence_quality, clarification_needed, approval_state, is_critical}), "
        "questions (list of {question_key, question_text, priority, priority_reason, impact_area, suggested_options})."
    )

    llm_data, err = await call_llm_json(system_prompt, f"Project brief:\n\"\"\"{brief}\"\"\"")
    if not llm_data or err:
        if err and "not configured" not in err.lower():
            base["analysis_notes"] = f"LLM fallback note: {err}. {base['analysis_notes']}"
        return base

    # Post-LLM Assumption Firewall validation!
    validated_reqs: List[Dict[str, Any]] = []
    for r in llm_data.get("requirements", []):
        if not isinstance(r, dict) or not r.get("title"):
            continue
        status = str(r.get("status", "unclear")).lower()
        if status not in {"cleared", "unclear", "missing"}:
            status = "unclear"
        src = str(r.get("source_sentence", ""))
        approval = str(r.get("approval_state", "user_fact"))
        if status in {"cleared", "unclear"} and src and not verify_quote_in_text(src, brief):
            # Downgrade ungrounded claim so hallucinated quotes never pass silently!
            status = "unclear"
            approval = "ai_suggestion"
            src = ""
            r["classification_reason"] = (
                str(r.get("classification_reason", ""))
                + " [Assumption Firewall: original quote could not be verified verbatim in brief.]"
            ).strip()
        if status == "missing":
            approval = "unresolved_assumption"
            src = ""
        validated_reqs.append({
            "title": str(r["title"])[:250],
            "description": str(r.get("description", "")),
            "category": str(r.get("category", "functional")),
            "status": status,
            "source_sentence": src,
            "classification_reason": str(r.get("classification_reason", "")),
            "evidence_quality": str(r.get("evidence_quality", "medium" if status == "cleared" else "low")),
            "clarification_needed": str(r.get("clarification_needed", "")),
            "approval_state": approval if approval in {"user_fact", "user_approved", "ai_suggestion", "unresolved_assumption"} else "user_fact",
            "is_critical": bool(r.get("is_critical", False)),
        })

    if not validated_reqs:
        return base

    # Merge any validated LLM questions
    validated_qs: List[Dict[str, Any]] = []
    seen = set()
    for q in llm_data.get("questions", []):
        if not isinstance(q, dict) or not q.get("question_text"):
            continue
        key = re.sub(r"[^a-z0-9_]+", "_", str(q.get("question_key") or q["question_text"][:32]).lower()).strip("_")
        if key in seen:
            continue
        seen.add(key)
        prio = str(q.get("priority", "medium")).lower()
        if prio not in {"high", "medium", "low"}:
            prio = "medium"
        validated_qs.append({
            "question_key": key,
            "question_text": str(q["question_text"]),
            "language": ui_lang,
            "priority": prio,
            "priority_reason": str(q.get("priority_reason", "Clarifies an ambiguous or missing requirement.")),
            "impact_area": str(q.get("impact_area", "scope")),
            "suggested_options": [str(x) for x in (q.get("suggested_options") or [])][:5],
            "input_type": "date" if "deadline" in key or "date" in key else ("choice" if q.get("suggested_options") else "text"),
            "requirement_title": None,
        })

    prio_rank = {"high": 0, "medium": 1, "low": 2}
    validated_qs.sort(key=lambda x: prio_rank.get(x["priority"], 3))

    return {
        **base,
        "name": str(llm_data.get("name") or base["name"])[:200],
        "domain": str(llm_data.get("domain") or base["domain"]),
        "objective": str(llm_data.get("objective") or base["objective"]),
        "problem_statement": str(llm_data.get("problem_statement") or base["problem_statement"]),
        "target_users": list(llm_data.get("target_users") or base["target_users"]),
        "needs_ml": bool(llm_data.get("needs_ml", base["needs_ml"])),
        "ml_justification": str(llm_data.get("ml_justification") or base["ml_justification"]),
        "requirements": validated_reqs,
        "questions": validated_qs if validated_qs else base["questions"],
        "analysis_mode": "llm_api",
        "analysis_notes": "Generated by configured LLM API and validated through BriefReady's Assumption Firewall.",
    }
