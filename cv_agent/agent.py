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
        "gemini-3.1-flash-lite",
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash",
        "gemini-3.7-flash",
        "gemini-3.8-flash",
        "gemini-2.5-pro",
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

        self.model = model or ("gemini-3.1-flash-lite" if self.provider == "gemini" else "gpt-4o")

    def analyze_and_structure(self, raw_text: str, language: str = "English") -> CVData:
        """
        Analyze raw document text and return a validated CVData object.
        """
        lang_code = "en" if "en" in language.lower() else "ar"
        lang_display = "English" if lang_code == "en" else "Arabic (العربية)"

        # Guard against oversized merged PDFs / binders truncating model output
        safe_raw_text = raw_text or ""
        if len(safe_raw_text) > 28000:
            print(f"[CareerIntelligenceAgent] Truncating oversized input ({len(safe_raw_text)} -> 28000 chars)")
            safe_raw_text = safe_raw_text[:28000]

        user_prompt = USER_PROMPT_TEMPLATE.format(
            language=lang_display,
            lang_code=lang_code,
            raw_text=safe_raw_text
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
            print(f"[CareerIntelligenceAgent] All AI models unavailable: {api_err}")
            raise RuntimeError("خوادم الذكاء الاصطناعي تشهد ضغطاً مؤقتاً حالياً، يرجى إعادة المحاولة بعد لحظات (لم يتم خصم أي رصيد).") from api_err

        # Clean JSON text
        clean_json = self._clean_json_string(raw_response_text)
        
        # Validate against Pydantic schema
        try:
            cv_data = CVData.model_validate_json(clean_json)
            return _enforce_language_purity(prioritize_cv_by_relevance(cv_data), lang_code)
        except Exception as e:
            # Try parsing dict and fixing minor discrepancies
            try:
                from cv_agent.llm_client import extract_json_from_text
                data_dict = extract_json_from_text(raw_response_text)
                return _enforce_language_purity(prioritize_cv_by_relevance(CVData.model_validate(data_dict)), lang_code)
            except Exception:
                raise ValueError(f"Failed to parse and validate CVData JSON: {e}\nRaw output preview:\n{clean_json[:500]}")

    def _call_gemini(self, prompt: str) -> str:
        """
        Call Google Gemini API with automatic multi-key + model fallback and retries on 503/429 spikes.
        """
        from google import genai
        from google.genai import types
        from cv_agent.llm_client import get_gemini_api_keys

        api_keys = get_gemini_api_keys(self.api_key)
        if not api_keys:
            raise ValueError("GEMINI_API_KEY or GOOGLE_API_KEY environment variable is required.")

        # Build fallback model list: preferred model first, then remaining fallbacks
        preferred = self.model or "gemini-3.5-flash"
        models_to_try = [preferred] + [m for m in self.GEMINI_FALLBACK_CHAIN if m != preferred]
        deadline = time.monotonic() + 120.0

        last_error = None
        for key_idx, active_key in enumerate(api_keys):
            if time.monotonic() >= deadline:
                break
            try:
                client = genai.Client(api_key=active_key, http_options=types.HttpOptions(timeout=28_000))
            except Exception:
                client = genai.Client(api_key=active_key)

            for model_name in models_to_try:
                if time.monotonic() >= deadline:
                    break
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
                    print(f"[CareerIntelligenceAgent] Key #{key_idx + 1} / '{model_name}' failed: {err_str[:120]}")
                    if any(c in err_str for c in ("503", "504", "429", "404", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "DEADLINE", "NOT_FOUND")):
                        time.sleep(0.4)
                        continue
                    # Move to next key on auth/permission issues
                    break

        # If all keys/models in the fallback chain were exhausted
        raise RuntimeError(f"All Gemini models temporarily unavailable. Last error: {last_error}")

    def _call_openai(self, prompt: str) -> str:
        """Call OpenAI API using httpx."""
        import httpx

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

        resp = httpx.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=60.0)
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


_REL_STOP_WORDS = {
    "and", "or", "the", "for", "with", "in", "at", "of", "to", "a", "an", "on", "by", "as",
    "senior", "junior", "lead", "head", "chief", "mid", "level", "manager", "specialist",
    "و", "في", "من", "على", "إلى", "عن", "مع", "أو", "ال", "خبرة", "مجال", "إدارة",
}

_SECONDARY_ROLE_HINTS = (
    "volunteer", "volunteering", "intern", "internship", "trainee", "charity", "club",
    "student", "freelance", "part-time", "unpaid", "community",
    "تطوع", "تطوعي", "متطوع", "متدرب", "تدريب صيفي", "خيري", "مبادرة", "طالب", "نشاط طلابي",
)


def _tokenize_domain(text: str) -> set:
    if not text:
        return set()
    tokens = re.findall(r"[A-Za-z0-9+#.-]{2,}|[\u0600-\u06FF]{2,}", text.lower())
    return {t.strip(".,-+#") for t in tokens if len(t.strip(".,-+#")) >= 2 and t not in _REL_STOP_WORDS}


def _extract_year_num(date_str: str) -> int:
    if not date_str:
        return 0
    low = date_str.lower()
    if any(k in low for k in ("present", "current", "now", "حتى الآن", "الآن", "مستمر")):
        return 9999
    years = re.findall(r"(19\d{2}|20\d{2})", date_str)
    return max((int(y) for y in years), default=0)


def prioritize_cv_by_relevance(cv_data: CVData) -> CVData:
    """
    Re-order every CV section (work_experience, projects, education, certifications, competencies)
    by relevance to the candidate's primary specialty & target_title FIRST, using recency only as tie-breaker.
    Volunteer/internship/unrelated items are placed after core domain items even if more recent.
    """
    target_title = cv_data.personal_info.target_title or ""
    target_tokens = _tokenize_domain(target_title)
    summary_tokens = _tokenize_domain(cv_data.summary or "")
    comp_tokens = set()
    for c in (cv_data.competencies or []):
        comp_tokens |= _tokenize_domain(c.category_name)
        for s in (c.skills or [])[:8]:
            comp_tokens |= _tokenize_domain(s)

    target_is_volunteer = any(h in target_title.lower() for h in _SECONDARY_ROLE_HINTS)

    def _rel_score(text_primary: str, text_secondary: str = "") -> float:
        p_toks = _tokenize_domain(text_primary)
        s_toks = _tokenize_domain(text_secondary)
        score = 0.0
        score += len(p_toks & target_tokens) * 6.0
        score += len(s_toks & target_tokens) * 2.5
        score += len(p_toks & comp_tokens) * 2.0
        score += len(p_toks & summary_tokens) * 1.5
        score += len(s_toks & comp_tokens) * 0.5
        return score

    # 1. Work Experience: relevance to specialty FIRST, penalty for volunteer/intern, recency as tie-breaker
    if cv_data.work_experience and len(cv_data.work_experience) > 1:
        def _exp_key(item):
            head_txt = f"{item.job_title} {item.company_name}"
            body_txt = f"{item.tools_used or ''} {' '.join(item.achievements or [])}"
            rel = _rel_score(head_txt, body_txt)
            low_head = f"{item.job_title} {item.company_name}".lower()
            is_secondary = (not target_is_volunteer) and any(h in low_head for h in _SECONDARY_ROLE_HINTS)
            if is_secondary:
                rel -= 25.0
            end_yr = 9999 if item.is_current else _extract_year_num(item.end_date or item.start_date)
            # Primary sort: relevance tier (rounded so minor differences don't override strong match), then recency
            return (round(rel, 1), end_yr)

        cv_data.work_experience = sorted(cv_data.work_experience, key=_exp_key, reverse=True)

    # 2. Projects: relevance to specialty FIRST
    if cv_data.projects and len(cv_data.projects) > 1:
        cv_data.projects = sorted(
            cv_data.projects,
            key=lambda p: _rel_score(f"{p.project_name} {p.role}", f"{p.context} {' '.join(p.bullets or [])}"),
            reverse=True,
        )

    # 3. Education: relevance to specialty + degree level FIRST, then graduation year
    if cv_data.education and len(cv_data.education) > 1:
        def _edu_key(ed):
            head = f"{ed.degree} {ed.field_of_study}"
            rel = _rel_score(head, ed.institution or "")
            deg_low = (ed.degree or "").lower()
            tier = 0
            if any(k in deg_low for k in ("phd", "dba", "doctor", "دكتورا")):
                tier = 4
            elif any(k in deg_low for k in ("mba", "msc", "master", "ماجستير")):
                tier = 3
            elif any(k in deg_low for k in ("bachelor", "bsc", "b.sc", "b.eng", "بكالوريوس", "ليسانس")):
                tier = 2
            elif any(k in deg_low for k in ("diploma", "دبلوم")):
                tier = 1
            yr = _extract_year_num(ed.graduation_date or "")
            return (round(rel + tier * 2.0, 1), yr)

        cv_data.education = sorted(cv_data.education, key=_edu_key, reverse=True)

    # 4. Certifications: relevance to specialty FIRST, then year
    if cv_data.certifications and len(cv_data.certifications) > 1:
        cv_data.certifications = sorted(
            cv_data.certifications,
            key=lambda c: (round(_rel_score(c.name, c.issuing_organization or ""), 1), _extract_year_num(c.year or "")),
            reverse=True,
        )

    # 5. Competency Categories: most aligned with target_title FIRST
    if cv_data.competencies and len(cv_data.competencies) > 1 and target_tokens:
        cv_data.competencies = sorted(
            cv_data.competencies,
            key=lambda comp: _rel_score(comp.category_name, " ".join(comp.skills or [])),
            reverse=True,
        )

    return cv_data


_EN_REPLACEMENTS = (
    ("حتى الآن", "Present"),
    ("الآن", "Present"),
    ("اللغة الأم", "Native"),
    ("ممتاز", "Excellent"),
    ("جيد جداً", "Very Good"),
    ("جيد جدا", "Very Good"),
    ("متقدم", "Advanced"),
    ("سارية", "Active"),
    ("معتمدة", "Certified"),
)

_AR_REPLACEMENTS = (
    (r"\bPresent\b", "حتى الآن"),
    (r"\bCurrent\b", "حتى الآن"),
    (r"\bActive\b", "سارية"),
    (r"\bValid\b", "سارية"),
    (r"\bCertified\b", "معتمدة"),
    (r"\bNative\b", "اللغة الأم"),
    (r"\bFluent\b", "طلاقة"),
    (r"\bCompleted\b", "مكتمل"),
)


def _clean_text_lang(val: Optional[str], lang_code: str) -> Optional[str]:
    if not val or not isinstance(val, str):
        return val
    txt = val
    if lang_code == "en":
        for ar_tok, en_tok in _EN_REPLACEMENTS:
            txt = txt.replace(ar_tok, en_tok)
        # Strip any remaining Arabic characters and empty brackets left behind
        txt = re.sub(r"[\u0600-\u06FF]+", "", txt)
        txt = re.sub(r"\(\s*\)", "", txt)
        txt = re.sub(r"\s{2,}", " ", txt).strip()
    else:
        for pat, ar_tok in _AR_REPLACEMENTS:
            txt = re.sub(pat, ar_tok, txt, flags=re.IGNORECASE)
    return txt


def _enforce_language_purity(cv_data: CVData, lang_code: str) -> CVData:
    """Ensure 100% monolingual consistency for EN (zero Arabic chars) and AR (normalized Arabic tokens)."""
    def _walk(obj):
        if isinstance(obj, str):
            return _clean_text_lang(obj, lang_code)
        if isinstance(obj, list):
            return [_walk(x) for x in obj]
        if isinstance(obj, dict):
            return {k: _walk(v) for k, v in obj.items()}
        return obj

    cleaned_dict = _walk(cv_data.model_dump())
    return CVData.model_validate(cleaned_dict)
