"""Configurable multi-provider LLM client with strict JSON extraction and honest status.

Supported providers (configured via environment variables):
- gemini (Google Gemini REST API)
- openai (OpenAI Chat Completions API)
- groq (Groq OpenAI-compatible API)
- openrouter (OpenRouter OpenAI-compatible API)
- openai_compatible (Custom LLM_BASE_URL)
- none (uses deterministic rule-based NLP engine — clearly disclosed to users)

Zero secrets are ever exposed to the frontend.
"""

from __future__ import annotations

import json
import re
from typing import Any, Dict, Optional, Tuple

import httpx

from app.config import settings


def get_llm_status() -> Dict[str, Any]:
    return {
        "configured": settings.llm_configured,
        "provider": settings.LLM_PROVIDER or "none",
        "model": settings.effective_llm_model,
        "mode": "llm_api" if settings.llm_configured else "deterministic_nlp",
        "note": (
            f"Connected to {settings.LLM_PROVIDER} ({settings.effective_llm_model}). Outputs are validated against source text."
            if settings.llm_configured
            else "No LLM API key configured. Running transparent deterministic NLP engine (no fabricated predictions). Set LLM_PROVIDER and LLM_API_KEY in .env to enable live LLM generation."
        ),
    }


def _extract_json_block(text: str) -> Optional[Dict[str, Any]]:
    """Safely parse a JSON object from raw LLM output (handles ```json fences)."""
    if not text:
        return None
    cleaned = text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL | re.IGNORECASE)
    if fence:
        cleaned = fence.group(1)
    else:
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end != -1 and end > start:
            cleaned = cleaned[start : end + 1]
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


async def call_llm_text(system_prompt: str, user_prompt: str, temperature: float = 0.2) -> Tuple[Optional[str], Optional[str]]:
    """Call configured LLM provider. Returns (text, error_message)."""
    if not settings.llm_configured:
        return None, "LLM_API_KEY not configured."

    provider = settings.LLM_PROVIDER
    model = settings.effective_llm_model
    api_key = settings.LLM_API_KEY

    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            if provider == "gemini":
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
                payload = {
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    "generationConfig": {"temperature": temperature},
                }
                resp = await client.post(url, json=payload)
                if resp.status_code >= 400:
                    return None, f"Gemini API error ({resp.status_code}): {resp.text[:250]}"
                data = resp.json()
                candidates = data.get("candidates") or []
                if not candidates:
                    return None, "Gemini API returned no candidates."
                parts = candidates[0].get("content", {}).get("parts", [])
                return "".join(p.get("text", "") for p in parts), None

            # OpenAI-compatible providers
            base_urls = {
                "openai": "https://api.openai.com/v1",
                "groq": "https://api.groq.com/openai/v1",
                "openrouter": "https://openrouter.ai/api/v1",
            }
            base = (settings.LLM_BASE_URL or base_urls.get(provider, "https://api.openai.com/v1")).rstrip("/")
            url = f"{base}/chat/completions"
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            }
            payload = {
                "model": model,
                "temperature": temperature,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            }
            resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code >= 400:
                return None, f"{provider} API error ({resp.status_code}): {resp.text[:250]}"
            data = resp.json()
            choices = data.get("choices") or []
            if not choices:
                return None, f"{provider} API returned no choices."
            return choices[0].get("message", {}).get("content", ""), None
    except httpx.TimeoutException:
        return None, f"{provider} API request timed out."
    except Exception as exc:  # pragma: no cover - defensive runtime guard
        return None, f"LLM call failed: {str(exc)[:200]}"


async def call_llm_json(system_prompt: str, user_prompt: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Call LLM and validate JSON object output."""
    text, err = await call_llm_text(
        system_prompt + "\n\nRespond ONLY with a valid JSON object matching the requested schema.",
        user_prompt,
        temperature=0.1,
    )
    if err:
        return None, err
    parsed = _extract_json_block(text or "")
    if parsed is None:
        return None, "LLM output was not valid JSON; fell back to deterministic validation."
    return parsed, None
