# -*- coding: utf-8 -*-
"""Shared Gemini JSON generation helper with model fallback and fence stripping."""

import os
import re
import json
from typing import Optional, Dict, Any

FALLBACK_MODELS = [
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
    "gemini-2.5-pro",
]


def get_gemini_api_keys(primary_key: Optional[str] = None):
    """Return deduplicated list of configured Gemini API keys in priority order.

    Supports:
      - explicit primary_key argument (if valid)
      - GEMINI_API_KEY, GOOGLE_API_KEY
      - GEMINI_API_KEY_2, GEMINI_API_KEY_3
      - GEMINI_API_KEYS (comma-separated list)
    """
    candidates = []
    if primary_key and str(primary_key).strip().lower() not in ("", "null", "undefined"):
        candidates.append(str(primary_key).strip())
    for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3"):
        val = (os.environ.get(env_name) or "").strip()
        if val:
            candidates.append(val)
    extra = (os.environ.get("GEMINI_API_KEYS") or "").strip()
    if extra:
        for item in extra.split(","):
            v = item.strip()
            if v:
                candidates.append(v)

    keys = []
    seen = set()
    for k in candidates:
        if k not in seen:
            seen.add(k)
            keys.append(k)
    return keys


def _generate_with_model(api_key: str, model_name: str, prompt: str, timeout: float = 90.0) -> str:
    try:
        from google import genai
        from google.genai import types
        try:
            client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=min(int(timeout * 1000), 30_000)))
        except Exception:
            client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        return (response.text or "").strip()
    except ImportError:
        import httpx
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        r = httpx.post(
            url,
            params={"key": api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=timeout,
        )
        if r.status_code >= 400:
            raise RuntimeError(f"{r.status_code} {r.text[:300]}")
        payload = r.json()
        candidates = payload.get("candidates") or []
        if not candidates:
            return ""
        parts = (candidates[0].get("content") or {}).get("parts") or []
        return "".join(str(p.get("text") or "") for p in parts).strip()


def generate_gemini_json(
    prompt: str,
    api_key: Optional[str] = None,
    model: str = "gemini-3.5-flash",
    timeout: float = 90.0,
) -> Dict[str, Any]:
    """Call Gemini with multi-key + model fallback and parse a structured JSON object."""
    api_keys = get_gemini_api_keys(api_key)
    if not api_keys:
        raise RuntimeError("يرجى إدخال مفتاح Gemini API في إعدادات الذكاء الاصطناعي أو متغيرات البيئة.")

    preferred = model or "gemini-3.5-flash"
    models_to_try = [preferred] + [m for m in FALLBACK_MODELS if m != preferred]
    last_error = None
    raw_text = ""

    for key_idx, resolved_key in enumerate(api_keys):
        for model_name in models_to_try:
            try:
                raw_text = _generate_with_model(resolved_key, model_name, prompt, timeout=timeout)
                if raw_text:
                    break
            except Exception as e:
                err_str = str(e)
                if any(code in err_str for code in ("503", "504", "UNAVAILABLE", "404", "NOT_FOUND", "429", "RESOURCE_EXHAUSTED", "DEADLINE")):
                    last_error = e
                    continue
                # Non-retryable key/auth error: try next configured key if available
                if key_idx < len(api_keys) - 1:
                    last_error = e
                    break
                raise
        if raw_text:
            break

    if not raw_text:
        raise RuntimeError(f"تعذر الاتصال بنموذج الذكاء الاصطناعي حالياً. {last_error or ''}")

    return extract_json_from_text(raw_text)


def extract_json_from_text(raw_text: str) -> Dict[str, Any]:
    """Strip markdown fences and parse the first JSON object from LLM output."""
    cleaned = re.sub(r"^```(?:json)?\s*", "", (raw_text or "").strip(), flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", cleaned)
        if not match:
            raise RuntimeError("تعذر قراءة استجابة الذكاء الاصطناعي كـ JSON منظم.")
        return json.loads(match.group(0))
