"""Live Research & Context-Aware Dataset Discovery.

STRICT ANTI-FABRICATION & RELEVANCE RULES:
1. Zero hardcoded or invented papers, authors, DOIs, dataset sizes, row counts, or URLs.
2. Research papers fetched from arXiv & Semantic Scholar are scored against the actual
   project domain and specific keywords — ignoring generic words like 'software', 'modern',
   'website', 'application', 'system', 'project', 'ai'.
3. Irrelevant papers are filtered OUT. If nothing meets the relevance bar, return an honest
   empty state: "No highly relevant research papers found."
4. Ordinary websites / CRUD apps explicitly state:
   "No ML dataset required for this project's current scope."
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Set

import httpx

GENERIC_STOPWORDS: Set[str] = {
    "the", "and", "for", "with", "that", "this", "from", "have", "will", "should", "need",
    "want", "build", "create", "make", "about", "using", "based", "modern", "quickly",
    "immediately", "fast", "simple", "easy", "good", "best", "new", "platform", "system",
    "project", "application", "app", "website", "web", "portal", "software", "tool", "online",
    "general", "users", "user", "data", "ai", "ml", "api", "service", "services", "solution",
    "management", "digital", "smart", "develop", "development", "design", "include", "also",
    "page", "pages", "feature", "features", "functionality", "credentials", "requirements",
}


def _domain_terms(text: str) -> List[str]:
    tokens = re.findall(r"[a-zA-Z]{3,}", (text or "").lower())
    seen: List[str] = []
    for t in tokens:
        if t in GENERIC_STOPWORDS:
            continue
        if t not in seen:
            seen.append(t)
    return seen


def _score_paper_relevance(paper: Dict[str, Any], query_terms: List[str]) -> Dict[str, Any]:
    """Compare paper title + abstract directly against meaningful project terms."""
    if not query_terms:
        return {"score": 0.0, "matched": [], "why": "Query contains only generic terms."}
    title_low = (paper.get("title") or "").lower()
    abs_low = (paper.get("abstract") or "").lower()

    matched_title = []
    matched_abs = []
    for term in query_terms:
        pat = rf"\b{re.escape(term)}\w*"
        if re.search(pat, title_low):
            matched_title.append(term)
        elif re.search(pat, abs_low):
            matched_abs.append(term)

    all_matched = list(dict.fromkeys(matched_title + matched_abs))
    # Require stronger overlap in title/abstract; weight title hits higher
    raw = (len(matched_title) * 0.45 + len(matched_abs) * 0.20) / max(1, min(len(query_terms), 4))
    score = round(min(1.0, raw), 2)

    if matched_title:
        why = f"Title directly addresses {', '.join(matched_title[:4])}" + (f" (abstract also covers {', '.join(matched_abs[:3])})." if matched_abs else ".")
    elif matched_abs:
        why = f"Abstract discusses {', '.join(matched_abs[:4])}, relevant to the project domain."
    else:
        why = "Low direct overlap with core project topic."

    return {"score": score, "matched": all_matched, "why": why}


def build_project_research_query(project_name: str, domain: str, requirements_titles: List[str]) -> str:
    """Build a meaningful domain-specific query instead of sending generic noise words."""
    domain_queries = {
        "agritech_ml": "crop recommendation machine learning agriculture",
        "agritech": "agricultural e-commerce supply chain digital marketplace",
        "ecommerce": "e-commerce web architecture payment security checkout",
        "healthcare": "electronic health appointment scheduling privacy security",
        "edtech": "student learning management web application accessibility",
        "fintech": "digital expense tracking personal finance security",
        "ai_ml": "machine learning recommendation classification evaluation",
        "portfolio": "web accessibility performance responsive design",
        "business_web": "web usability conversion responsive interface",
    }
    if domain in domain_queries:
        return domain_queries[domain]
    terms = _domain_terms(f"{project_name} {' '.join(requirements_titles[:6])}")
    return " ".join(terms[:5]) if terms else ""


async def search_arxiv(query: str, max_results: int = 8) -> Dict[str, Any]:
    url = "https://export.arxiv.org/api/query"
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
    }
    try:
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            resp = await client.get(url, params=params)
            if resp.status_code >= 400:
                return {"source": "arXiv", "ok": False, "papers": [], "error": f"arXiv returned HTTP {resp.status_code}"}
            root = ET.fromstring(resp.text)
            ns = {"atom": "http://www.w3.org/2005/Atom"}
            papers: List[Dict[str, Any]] = []
            for entry in root.findall("atom:entry", ns):
                title = (entry.findtext("atom:title", "", ns) or "").strip().replace("\n", " ")
                summary = (entry.findtext("atom:summary", "", ns) or "").strip().replace("\n", " ")
                published = (entry.findtext("atom:published", "", ns) or "")[:4]
                link = entry.findtext("atom:id", "", ns) or ""
                authors = [
                    (a.findtext("atom:name", "", ns) or "").strip()
                    for a in entry.findall("atom:author", ns)
                ]
                if title and link:
                    papers.append({
                        "title": title,
                        "authors": authors[:6],
                        "year": published or "N/A",
                        "abstract": summary[:360] + ("..." if len(summary) > 360 else ""),
                        "url": link,
                        "doi": "",
                        "source": "arXiv",
                        "verified": True,
                    })
            return {"source": "arXiv", "ok": True, "papers": papers, "error": ""}
    except Exception as exc:
        return {"source": "arXiv", "ok": False, "papers": [], "error": f"Could not reach arXiv API: {str(exc)[:180]}"}


async def search_semantic_scholar(query: str, max_results: int = 8) -> Dict[str, Any]:
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {
        "query": query,
        "limit": max_results,
        "fields": "title,authors,year,abstract,url,externalIds",
    }
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(url, params=params)
            if resp.status_code == 429:
                return {"source": "Semantic Scholar", "ok": False, "papers": [], "error": "Semantic Scholar rate-limited this request. Try again shortly or search arXiv only."}
            if resp.status_code >= 400:
                return {"source": "Semantic Scholar", "ok": False, "papers": [], "error": f"Semantic Scholar returned HTTP {resp.status_code}"}
            data = resp.json()
            papers: List[Dict[str, Any]] = []
            for item in data.get("data") or []:
                ext_ids = item.get("externalIds") or {}
                doi = ext_ids.get("DOI") or ""
                authors = [a.get("name", "") for a in (item.get("authors") or []) if a.get("name")]
                abstract = (item.get("abstract") or "").strip()
                papers.append({
                    "title": item.get("title") or "Untitled",
                    "authors": authors[:6],
                    "year": str(item.get("year") or "N/A"),
                    "abstract": abstract[:360] + ("..." if len(abstract) > 360 else ""),
                    "url": item.get("url") or (f"https://doi.org/{doi}" if doi else ""),
                    "doi": doi,
                    "source": "Semantic Scholar",
                    "verified": True,
                })
            return {"source": "Semantic Scholar", "ok": True, "papers": papers, "error": ""}
    except Exception as exc:
        return {"source": "Semantic Scholar", "ok": False, "papers": [], "error": f"Could not reach Semantic Scholar API: {str(exc)[:180]}"}


async def search_research(
    query: str,
    max_results: int = 6,
    source: str = "all",
    min_relevance: float = 0.20,
) -> Dict[str, Any]:
    terms = _domain_terms(query)
    if not terms:
        return {
            "query": query,
            "count": 0,
            "papers": [],
            "errors": [],
            "message": "No highly relevant research papers found.",
            "note": "Query only contained generic words (e.g., 'website', 'modern', 'software'). Add specific domain keywords (e.g., 'crop recommendation', 'OAuth authentication', 'fraud detection').",
        }

    results: List[Dict[str, Any]] = []
    errors: List[str] = []

    fetch_count = max(max_results * 2, 8)
    if source in ("all", "arxiv"):
        ar = await search_arxiv(query, max_results=fetch_count)
        results.extend(ar["papers"])
        if not ar["ok"] and ar["error"]:
            errors.append(ar["error"])

    if source in ("all", "semantic_scholar"):
        ss = await search_semantic_scholar(query, max_results=fetch_count)
        results.extend(ss["papers"])
        if not ss["ok"] and ss["error"]:
            errors.append(ss["error"])

    # Deduplicate + score strict topic relevance
    seen = set()
    scored_papers = []
    for p in results:
        key = p["title"].lower().strip()
        if key in seen:
            continue
        seen.add(key)
        rel = _score_paper_relevance(p, terms)
        if rel["score"] >= min_relevance and len(rel["matched"]) >= 1:
            scored_papers.append({
                **p,
                "relevance_score": rel["score"],
                "matched_terms": rel["matched"],
                "why_useful": rel["why"],
            })

    scored_papers.sort(key=lambda x: -x["relevance_score"])
    top = scored_papers[:max_results]

    return {
        "query": query,
        "count": len(top),
        "papers": top,
        "errors": errors,
        "filtered_out": max(0, len(seen) - len(scored_papers)),
        "message": "" if top else "No highly relevant research papers found.",
        "note": "Papers are fetched live from arXiv / Semantic Scholar and filtered by direct title/abstract relevance to your domain keywords. No papers, authors, DOIs, or links are fabricated.",
    }


def get_dataset_portal_directory(needs_ml: bool, domain: str, project_name: str = "", objective: str = "") -> Dict[str, Any]:
    """Context-aware dataset guidance.

    Ordinary websites, e-commerce, portfolios, CRUD, and standard management apps explicitly return
    'No ML dataset required for this project's current scope.' without pushing unrelated portals.
    """
    if not needs_ml:
        return {
            "needs_ml": False,
            "domain": domain,
            "status": "No ML dataset required for this project's current scope.",
            "reason": f"'{project_name or 'This project'}' is a standard software / web / CRUD application. Adding ML datasets is unnecessary unless you explicitly add prediction, recommendation, classification, or NLP features.",
            "task_profile": None,
            "portals": [],
            "note": "Use your own operational test records (e.g., sample user accounts or catalog items) for development and QA.",
        }

    # Build task-specific guidance strictly WITHOUT inventing dataset names, sizes, row counts, or fake direct URLs
    low = f"{domain} {project_name} {objective}".lower()
    if "agri" in low or "crop" in low or "soil" in low:
        task_profile = {
            "domain": "Agriculture / Crop Intelligence",
            "prediction_task": "Crop recommendation or yield/disease prediction",
            "expected_input_features": ["Soil parameters (N, P, K, pH)", "Temperature & humidity", "Rainfall / seasonal weather", "Region / soil type"],
            "target_variable": "Recommended crop class OR expected yield / disease label",
            "recommended_format": "CSV / Parquet tabular dataset (or labelled leaf images for disease detection)",
            "limitations": "Regional soil and climate distributions vary sharply; verify geographic coverage and data freshness before production.",
        }
    else:
        task_profile = {
            "domain": domain.replace("_", " ").title(),
            "prediction_task": "Define exact classification, regression, recommendation, or NLP task before selecting data",
            "expected_input_features": ["Confirm feature columns from approved functional requirements"],
            "target_variable": "Target label / ranking metric (to be confirmed with stakeholders)",
            "recommended_format": "Structured CSV / JSON / Parquet matching model pipeline",
            "limitations": "Verify data provenance, privacy/consent rules, class balance, and commercial licence terms directly on the host repository.",
        }

    portals = [
        {"name": "Open Government Data (data.gov.in)", "url": "https://data.gov.in/", "licence_note": "Verify individual dataset licence on the record page (relevant for Indian agriculture/weather/public data)."},
        {"name": "UCI Machine Learning Repository", "url": "https://archive.ics.uci.edu/", "licence_note": "Check dataset-specific licence metadata (often CC BY 4.0)."},
        {"name": "Hugging Face Datasets", "url": "https://huggingface.co/datasets", "licence_note": "Inspect each dataset card's explicit licence and provenance tag."},
        {"name": "Kaggle Datasets", "url": "https://www.kaggle.com/datasets", "licence_note": "Review licence & attribution terms prior to commercial or redistribution use."},
    ]

    return {
        "needs_ml": True,
        "domain": domain,
        "status": "ML/prediction scope detected — verify a real dataset matching the task profile below.",
        "reason": "BriefReady does not invent dataset names, row counts, download URLs, or licences. Use the verified official repository portals below to locate and confirm licence metadata.",
        "task_profile": task_profile,
        "portals": portals,
        "note": "Always document the exact dataset version, licence, and source URL once verified.",
    }
