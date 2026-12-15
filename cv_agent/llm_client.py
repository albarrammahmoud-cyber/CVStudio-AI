# -*- coding: utf-8 -*-
"""Shared Gemini JSON generation helper with model fallback and fence stripping."""

import os
import re
import json
from typing import Optional, Dict, Any

FALLBACK_MODELS = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"]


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
    """Call Gemini with model fallback and parse a structured JSON object."""
    resolved_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not resolved_key:
        raise RuntimeError("يرجى إدخال مفتاح Gemini API في إعدادات الذكاء الاصطناعي أو متغيرات البيئة.")

    preferred = model or "gemini-3.5-flash"
    models_to_try = [preferred] + [m for m in FALLBACK_MODELS if m != preferred]
    last_error = None
    raw_text = ""

    for model_name in models_to_try:
        try:
            raw_text = _generate_with_model(resolved_key, model_name, prompt, timeout=timeout)
            if raw_text:
                break
        except Exception as e:
            err_str = str(e)
            if any(code in err_str for code in ("503", "UNAVAILABLE", "404", "NOT_FOUND", "429")):
                last_error = e
                continue
            raise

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
