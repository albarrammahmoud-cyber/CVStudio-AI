# -*- coding: utf-8 -*-
"""
LLM Orchestration Agent
Connects to Google Gemini or OpenAI to transform raw candidate text into validated CVData objects.
Includes intelligent fallback chain and auto-retry to withstand 503 high-demand spikes.
"""

import os
import json
import re
import time
from typing import Optional, List
from dotenv import load_dotenv

load_dotenv()

from cv_agent.models import CVData
from cv_agent.prompt_templates import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE

class CareerIntelligenceAgent:
    # Stable production fallback models in order of resilience
    GEMINI_FALLBACK_CHAIN: List[str] = [
        "gemini-3.5-flash",
        "gemini-3.5-flash-lite",
        "gemini-3.8-flash"
    ]

    def __init__(self, provider: str = "auto", api_key: Optional[str] = None, model: Optional[str] = None):
        """
        Initialize the Career Intelligence Agent.
        Supported providers: 'gemini', 'openai', 'auto'
        """
        clean_api_key = (api_key or "").strip()
        if not clean_api_key or clean_api_key.lower() in ["null", "undefined"]:
            clean_api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or os.environ.get("OPENAI_API_KEY")

        self.api_key = clean_api_key
        
        # Auto-detect provider
        if provider == "auto":
            if os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"):
                self.provider = "gemini"
            elif os.environ.get("OPENAI_API_KEY"):
                self.provider = "openai"
            else:
                self.provider = "gemini" # default
        else:
            self.provider = provider.lower()

        self.model = model or ("gemini-3.5-flash" if self.provider == "gemini" else "gpt-4o")

    def analyze_and_structure(self, raw_text: str, language: str = "English") -> CVData:
        """
        Analyze raw document text and return a validated CVData object.
        """
        lang_code = "en" if "en" in language.lower() else "ar"
        lang_display = "English" if lang_code == "en" else "Arabic (العربية)"

        user_prompt = USER_PROMPT_TEMPLATE.format(
            language=lang_display,
            lang_code=lang_code,
            raw_text=raw_text
        )

        raw_response_text = ""
        try:
            if self.provider == "gemini":
                raw_response_text = self._call_gemini(user_prompt)
            elif self.provider == "openai":
                raw_response_text = self._call_openai(user_prompt)
            else:
                raise ValueError(f"Unsupported provider: {self.provider}")
        except Exception as api_err:
            print(f"[CareerIntelligenceAgent] AI API temporarily unavailable ({api_err}). Engaging resilient heuristic parser fallback.")
            from cv_agent.heuristic_parser import HeuristicDocumentParser
            return HeuristicDocumentParser.parse_document(raw_text, language=language)

        # Clean JSON text
        clean_json = self._clean_json_string(raw_response_text)
        
        # Validate against Pydantic schema
        try:
            cv_data = CVData.model_validate_json(clean_json)
            return cv_data
        except Exception as e:
            # Try parsing dict and fixing minor discrepancies
            try:
                data_dict = json.loads(clean_json)
                return CVData.model_validate(data_dict)
            except Exception as e2:
                raise ValueError(f"Failed to parse and validate CVData JSON: {e}\nRaw output preview:\n{clean_json[:500]}")

    def _call_gemini(self, prompt: str) -> str:
        """
        Call Google Gemini API with automatic model fallback and retries on 503/429 spikes.
        """
        from google import genai
        from google.genai import types

        api_key = self.api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY or GOOGLE_API_KEY environment variable is required.")

        client = genai.Client(api_key=api_key)

        # Build fallback model list: preferred model first, then remaining fallbacks
        preferred = self.model or "gemini-3.5-flash"
        models_to_try = [preferred] + [m for m in self.GEMINI_FALLBACK_CHAIN if m != preferred]

        last_error = None
        for model_name in models_to_try:
            # Retry each model up to 2 times for transient network/spikes
            for attempt in range(2):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            system_instruction=SYSTEM_PROMPT,
                            response_mime_type="application/json",
                            response_schema=CVData,
                            temperature=0.2,
                        )
                    )
                    # Success!
                    self.model = model_name
                    return response.text
                except Exception as err:
                    last_error = err
                    err_str = str(err)
                    print(f"[CareerIntelligenceAgent] Model '{model_name}' attempt {attempt+1} failed: {err_str[:120]}")
                    # If 503 (high demand) or 429 (rate limit), sleep briefly and try next
                    if "503" in err_str or "429" in err_str or "UNAVAILABLE" in err_str:
                        time.sleep(1.2)
                        continue
                    else:
                        # 404 or other non-retryable error on this model name, break to next model
                        break

        # If all models in the fallback chain were exhausted
        raise RuntimeError(f"All Gemini models temporarily unavailable. Last error: {last_error}")

    def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API using requests / standard HTTP"""
        import requests

        api_key = self.api_key or os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required.")

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2
        }

        resp = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    @staticmethod
    def _clean_json_string(text: str) -> str:
        """Strip markdown fences and leading/trailing whitespace"""
        text = text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        return text.strip()
