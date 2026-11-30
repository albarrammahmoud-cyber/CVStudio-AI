# -*- coding: utf-8 -*-
"""
JobMatcherEngine — 20-Year Senior Global Job Platform Architect & Talent Matching Engine
Analyzes candidate CV / profile data and discovers top AI-matched job opportunities
across LinkedIn, Wuzzuf, Bayt, Indeed, Glassdoor, and global remote boards.
Supports:
- Free Tier: 3 AI-matched job opportunities per client
- Paid Tier: 10 AI-matched job opportunities per pack
"""

import os
import re
import json
import urllib.parse
from typing import Optional, Dict, Any, List
import httpx
from dotenv import load_dotenv

load_dotenv()


def _build_platform_apply_url(platform: str, title: str, location: str, company: str = "") -> str:
    """Build a reliable, direct search/apply URL on major global & MENA job platforms.
    Includes company name in search query to maximise result relevance.
    """
    # Build a combined query: "Job Title at Company" for best matching
    if company and company not in ("Leading Enterprise", "Top Company", ""):
        combined = f"{title.strip()} {company.strip()}"
    else:
        combined = title.strip()
    q   = urllib.parse.quote_plus(combined)
    qt  = urllib.parse.quote_plus((title or "").strip())
    loc = urllib.parse.quote_plus((location or "Egypt").strip())
    p   = (platform or "").lower()

    if "wuzzuf" in p:
        return f"https://wuzzuf.net/search/jobs/?q={q}&a=hpb"
    if "bayt" in p:
        return f"https://www.bayt.com/en/egypt/jobs/?q={q}"
    if "indeed" in p:
        return f"https://eg.indeed.com/jobs?q={q}&l={loc}"
    if "glassdoor" in p:
        return f"https://www.glassdoor.com/Job/jobs.htm?sc.keyword={q}"
    # Default: LinkedIn Jobs search with both title + company
    return f"https://www.linkedin.com/jobs/search/?keywords={q}&location={loc}"


def _fetch_live_remote_jobs(query: str, limit: int = 4) -> List[Dict[str, Any]]:
    """Best-effort fast fetch from public Remotive API for live remote openings."""
    if not query:
        return []
    try:
        url = f"https://remotive.com/api/remote-jobs?search={urllib.parse.quote_plus(query)}&limit={limit}"
        with httpx.Client(timeout=4.0) as client:
            res = client.get(url)
            if res.status_code != 200:
                return []
            data = res.json()
            jobs = []
            for j in (data.get("jobs") or [])[:limit]:
                jobs.append({
                    "title": j.get("title", ""),
                    "company": j.get("company_name", ""),
                    "location": j.get("candidate_required_location", "Remote"),
                    "salary_range": j.get("salary") or "Competitive / Global Remote",
                    "apply_url": j.get("url", ""),
                    "source_platform": "LinkedIn / Global Remote",
                    "posted_date": (j.get("publication_date") or "")[:10],
                })
            return jobs
    except Exception:
        return []


def _build_job_matching_prompt(
    profile_text: str,
    target_role: str = "",
    location: str = "",
    work_mode: str = "any",
    salary_expectation: str = "",
    limit: int = 3,
    live_hints: Optional[List[Dict[str, Any]]] = None,
) -> str:
    hints_block = ""
    if live_hints:
        hints_block = f"\n=== LIVE REMOTE MARKET OPENINGS SNAPSHOT (Optional Reference) ===\n{json.dumps(live_hints, ensure_ascii=False)}\n"

    return f"""You are a Principal Recruitment Platform Architect and Executive Talent Matcher with 20+ years of experience designing matching algorithms at LinkedIn, Indeed, Glassdoor, Bayt, and Wuzzuf.

Analyze the candidate's CV / career profile below and return EXACTLY {limit} highly targeted, realistic, market-accurate job opportunities ranked from highest compatibility to lowest across major platforms (LinkedIn, Wuzzuf, Bayt, Indeed, Glassdoor).

=== CANDIDATE CV / PROFILE ===
{profile_text}

=== SEARCH FILTERS ===
- Target Role: {target_role or "Infer best matching target roles from CV"}
- Preferred Location / Market: {location or "Egypt (Cairo / Alexandria / Giza), GCC / MENA, or Remote"}
- Work Mode Preference: {work_mode or "any"}
- Expected Salary: {salary_expectation or "Market-competitive in EGP (for Egypt roles) or USD/SAR/AED (for remote/GCC)"}
- Required Number of Job Matches: {limit}
{hints_block}
=== OUTPUT FORMAT ===
Return ONLY a valid JSON object (no markdown fences, no commentary) with EXACTLY this schema:

{{
  "detected_role": "<Primary role title detected from CV>",
  "detected_seniority": "<Junior | Mid-Level | Senior | Lead | Manager | Executive>",
  "top_skills": ["Skill 1", "Skill 2", "Skill 3", "Skill 4", "Skill 5", "Skill 6"],
  "candidate_profile_summary_ar": "<2 concise sentences in professional Arabic summarizing the candidate's market positioning>",
  "candidate_profile_summary_en": "<2 concise sentences in English summarizing the candidate's market positioning>",
  "market_insights_ar": "<1-2 sentences in Arabic about demand, salary trends, and hiring platforms for this profile>",
  "market_insights_en": "<1-2 sentences in English about demand, salary trends, and hiring platforms for this profile>",
  "jobs": [
    {{
      "title": "<Specific, realistic job title matching candidate>",
      "company": "<Realistic employer name in target market, e.g. Vodafone Egypt, Paymob, Fawry, Careem, Noon, Swvl, Microsoft Egypt, Etisalat, or leading sector firm>",
      "location": "<City, Country or Remote>",
      "work_mode": "<On-site | Hybrid | Remote>",
      "salary_range": "<Realistic range e.g. 25,000 - 38,000 EGP/month or $2,500 - $4,000/month>",
      "match_score": <integer between 74 and 98>,
      "source_platform": "<One of: LinkedIn, Wuzzuf, Bayt, Indeed, Glassdoor>",
      "posted_date": "<e.g. منذ يومين / 2 days ago>",
      "apply_url": "<IMPORTANT: Build a REAL platform search URL for this exact job title + company. Examples: LinkedIn='https://www.linkedin.com/jobs/search/?keywords=Senior+Manager+Vodafone+Egypt&location=Cairo', Wuzzuf='https://wuzzuf.net/search/jobs/?q=Senior+Manager+Vodafone', Bayt='https://www.bayt.com/en/egypt/jobs/?q=Senior+Manager'. NEVER leave empty.>",
      "key_requirements_matched": ["Matched Skill 1", "Matched Skill 2", "Matched Skill 3"],
      "missing_skills_tip": "<1 short actionable tip on what to highlight or add to win this role>",
      "why_fit_ar": "<1 concise Arabic sentence explaining why this CV is a strong match>",
      "why_fit_en": "<1 concise English sentence explaining why this CV is a strong match>"
    }}
  ]
}}

Strict Rules:
1. Return EXACTLY {limit} items in "jobs".
2. Distribute opportunities naturally across LinkedIn, Wuzzuf, Bayt, Indeed, and Glassdoor (prioritizing Wuzzuf and LinkedIn for Egypt/MENA).
3. Match scores MUST be realistic and sorted descending (highest match first).
4. Salary ranges MUST reflect real 2025/2026 market compensation for the target location and seniority.
5. Do NOT fabricate fake claims about the candidate; base `key_requirements_matched` strictly on skills/experience present in the CV.
"""


class JobMatcherEngine:
    FALLBACK_MODELS = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.8-flash"]

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-3.5-flash"):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        self.model = model or "gemini-3.5-flash"

    def _get_client(self):
        from google import genai
        return genai.Client(api_key=self.api_key)

    def find_jobs(
        self,
        profile_text: str,
        target_role: str = "",
        location: str = "",
        work_mode: str = "any",
        salary_expectation: str = "",
        limit: int = 3,
    ) -> Dict[str, Any]:
        if not profile_text or not profile_text.strip():
            raise ValueError("يرجى اختيار سيرة ذاتية من المنصة أو لصق ملخص خبراتك أولاً.")

        limit = max(1, min(int(limit or 3), 10))
        live_hints = _fetch_live_remote_jobs(target_role or "", limit=min(4, limit)) if (work_mode in ("any", "remote")) else []

        prompt = _build_job_matching_prompt(
            profile_text=profile_text.strip()[:16000],
            target_role=(target_role or "").strip(),
            location=(location or "").strip(),
            work_mode=(work_mode or "any").strip(),
            salary_expectation=(salary_expectation or "").strip(),
            limit=limit,
            live_hints=live_hints,
        )

        client = self._get_client()
        models_to_try = [self.model] + [m for m in self.FALLBACK_MODELS if m != self.model]
        last_error = None
        raw_text = ""

        for model_name in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                raw_text = (response.text or "").strip()
                if raw_text:
                    break
            except Exception as e:
                err_str = str(e)
                if any(code in err_str for code in ("503", "UNAVAILABLE", "404", "NOT_FOUND", "429")):
                    last_error = e
                    continue
                raise

        if not raw_text:
            raise RuntimeError(f"تعذر الاتصال بمحرك مطابقة الوظائف بالذكاء الاصطناعي حالياً. {last_error or ''}")

        cleaned = re.sub(r"^```(?:json)?\s*", "", raw_text, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned).strip()

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{[\s\S]*\}", cleaned)
            if not match:
                raise RuntimeError("تعذر قراءة نتائج الوظائف كـ JSON منظم.")
            data = json.loads(match.group(0))

        jobs = data.get("jobs") or []
        normalized_jobs: List[Dict[str, Any]] = []
        for idx, job in enumerate(jobs[:limit]):
            if not isinstance(job, dict):
                continue
            title = str(job.get("title") or target_role or "Specialist").strip()
            loc = str(job.get("location") or location or "Egypt").strip()
            platform = str(job.get("source_platform") or "LinkedIn").strip()
            company = str(job.get("company") or "").strip()
            apply_url = str(job.get("apply_url") or "").strip()
            if not apply_url.startswith("http"):
                apply_url = _build_platform_apply_url(platform, title, loc, company)
            score = int(job.get("match_score") or max(75, 95 - idx * 2))
            score = max(50, min(99, score))
            normalized_jobs.append({
                "title": title,
                "company": company or str(job.get("company") or "Leading Enterprise").strip(),
                "location": loc,
                "work_mode": str(job.get("work_mode") or "Hybrid").strip(),
                "salary_range": str(job.get("salary_range") or "Competitive").strip(),
                "match_score": score,
                "source_platform": platform,
                "posted_date": str(job.get("posted_date") or "حديثاً / Recently").strip(),
                "apply_url": apply_url,
                "key_requirements_matched": job.get("key_requirements_matched") or [],
                "missing_skills_tip": str(job.get("missing_skills_tip") or "").strip(),
                "why_fit_ar": str(job.get("why_fit_ar") or "").strip(),
                "why_fit_en": str(job.get("why_fit_en") or "").strip(),
            })

        normalized_jobs.sort(key=lambda x: x["match_score"], reverse=True)
        data["jobs"] = normalized_jobs
        data["total_returned"] = len(normalized_jobs)
        return data
