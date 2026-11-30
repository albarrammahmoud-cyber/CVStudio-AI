# -*- coding: utf-8 -*-
"""
JobMatcherEngine — Real-Job Multi-Source Fetcher + AI Talent Matcher
Fetches LIVE job listings from public APIs (Remotive, Arbeitnow, Jobicy, Adzuna),
then uses AI only to rank + match + explain relevance to the candidate's profile.

Sources:
  1. Remotive      — remote tech jobs (no key needed)
  2. Arbeitnow     — remote/hybrid EU/global (no key needed)
  3. Jobicy        — remote global (no key needed)
  4. Adzuna        — Egypt/MENA + global (free tier, APP_ID + APP_KEY from env)

Fallback: If <limit live jobs found, AI fills remaining slots with market-matched suggestions.
"""

import os
import re
import json
import urllib.parse
from typing import Optional, Dict, Any, List
import httpx
from dotenv import load_dotenv

load_dotenv()

# ── Adzuna free-tier credentials (optional — set in Railway env vars) ──────────
ADZUNA_APP_ID  = os.environ.get("ADZUNA_APP_ID", "")
ADZUNA_APP_KEY = os.environ.get("ADZUNA_APP_KEY", "")


# ─────────────────────────────────────────────────────────────────────────────
# URL BUILDER (fallback for jobs without a direct apply URL)
# ─────────────────────────────────────────────────────────────────────────────
def _build_platform_apply_url(platform: str, title: str, location: str, company: str = "") -> str:
    """Build a targeted search URL that includes both title + company."""
    combined = f"{title.strip()} {company.strip()}".strip() if company and company not in ("", "Leading Enterprise", "Top Company") else title.strip()
    q   = urllib.parse.quote_plus(combined)
    loc = urllib.parse.quote_plus((location or "Egypt").strip())
    p   = (platform or "").lower()
    if "wuzzuf"    in p: return f"https://wuzzuf.net/search/jobs/?q={q}&a=hpb"
    if "bayt"      in p: return f"https://www.bayt.com/en/egypt/jobs/?q={q}"
    if "indeed"    in p: return f"https://eg.indeed.com/jobs?q={q}&l={loc}"
    if "glassdoor" in p: return f"https://www.glassdoor.com/Job/jobs.htm?sc.keyword={q}"
    return f"https://www.linkedin.com/jobs/search/?keywords={q}&location={loc}"


# ─────────────────────────────────────────────────────────────────────────────
# LIVE JOB FETCHERS (real job listings with direct apply URLs)
# ─────────────────────────────────────────────────────────────────────────────

def _fetch_remotive(query: str, limit: int = 5) -> List[Dict[str, Any]]:
    """Remotive — free public API, remote tech & professional jobs."""
    if not query:
        return []
    try:
        url = f"https://remotive.com/api/remote-jobs?search={urllib.parse.quote_plus(query)}&limit={limit}"
        with httpx.Client(timeout=5.0) as client:
            res = client.get(url)
            if res.status_code != 200:
                return []
        data = res.json()
        jobs = []
        for j in (data.get("jobs") or [])[:limit]:
            jobs.append({
                "title":           j.get("title", ""),
                "company":         j.get("company_name", ""),
                "location":        j.get("candidate_required_location") or "Remote",
                "work_mode":       "Remote",
                "salary_range":    j.get("salary") or "Competitive",
                "apply_url":       j.get("url", ""),
                "source_platform": "Remotive",
                "posted_date":     (j.get("publication_date") or "")[:10],
                "description":     re.sub(r"<[^>]+>", " ", j.get("description", ""))[:400],
                "is_live":         True,
            })
        return jobs
    except Exception:
        return []


def _fetch_arbeitnow(query: str, limit: int = 6) -> List[Dict[str, Any]]:
    """Arbeitnow — free, no key, remote & EU/global jobs with real apply URLs."""
    if not query:
        return []
    try:
        url = "https://arbeitnow.com/api/job-board-api?page=1"
        with httpx.Client(timeout=5.0) as client:
            res = client.get(url)
            if res.status_code != 200:
                return []
        data  = res.json()
        q_low = query.lower()
        jobs  = []
        for j in (data.get("data") or []):
            text = (j.get("title", "") + " " + j.get("description", "")).lower()
            if not any(kw in text for kw in q_low.split()):
                continue
            jobs.append({
                "title":           j.get("title", ""),
                "company":         j.get("company_name", ""),
                "location":        j.get("location") or "Remote",
                "work_mode":       "Remote" if j.get("remote") else "Hybrid",
                "salary_range":    "",
                "apply_url":       j.get("url", ""),
                "source_platform": "Arbeitnow / LinkedIn",
                "posted_date":     str(j.get("created_at", ""))[:10],
                "description":     (j.get("description", ""))[:400],
                "is_live":         True,
            })
            if len(jobs) >= limit:
                break
        return jobs
    except Exception:
        return []


def _fetch_jobicy(query: str, limit: int = 5) -> List[Dict[str, Any]]:
    """Jobicy — free public API, remote global jobs."""
    if not query:
        return []
    try:
        tag = urllib.parse.quote_plus(query.split()[0] if query else "")
        url = f"https://jobicy.com/api/v2/remote-jobs?count={limit}&tag={tag}"
        with httpx.Client(timeout=5.0) as client:
            res = client.get(url)
            if res.status_code != 200:
                return []
        data = res.json()
        jobs = []
        for j in (data.get("jobs") or [])[:limit]:
            jobs.append({
                "title":           j.get("jobTitle", ""),
                "company":         j.get("companyName", ""),
                "location":        j.get("jobGeo") or "Remote",
                "work_mode":       "Remote",
                "salary_range":    j.get("annualSalaryMin") and f"{j['annualSalaryMin']:,}–{j.get('annualSalaryMax',''):,} {j.get('salaryCurrency','USD')}/yr" or "",
                "apply_url":       j.get("url", ""),
                "source_platform": "Jobicy",
                "posted_date":     (j.get("pubDate") or "")[:10],
                "description":     (j.get("jobExcerpt") or "")[:400],
                "is_live":         True,
            })
        return jobs
    except Exception:
        return []


def _fetch_adzuna(query: str, location: str = "egypt", limit: int = 6) -> List[Dict[str, Any]]:
    """Adzuna — free tier (250 req/day), Egypt + MENA + global jobs.
    Requires ADZUNA_APP_ID + ADZUNA_APP_KEY in Railway env vars.
    """
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        return []
    try:
        country = "eg"  # Egypt
        q   = urllib.parse.quote_plus(query)
        url = (
            f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
            f"?app_id={ADZUNA_APP_ID}&app_key={ADZUNA_APP_KEY}"
            f"&results_per_page={limit}&what={q}&content-type=application/json"
        )
        with httpx.Client(timeout=6.0) as client:
            res = client.get(url)
            if res.status_code != 200:
                return []
        data = res.json()
        jobs = []
        for j in (data.get("results") or [])[:limit]:
            sal_min = j.get("salary_min")
            sal_max = j.get("salary_max")
            sal = f"{int(sal_min):,}–{int(sal_max):,} EGP/yr" if sal_min and sal_max else ""
            jobs.append({
                "title":           j.get("title", ""),
                "company":         (j.get("company") or {}).get("display_name", ""),
                "location":        (j.get("location") or {}).get("display_name", "Egypt"),
                "work_mode":       "On-site",
                "salary_range":    sal,
                "apply_url":       j.get("redirect_url", ""),
                "source_platform": "Adzuna / Indeed",
                "posted_date":     (j.get("created") or "")[:10],
                "description":     (j.get("description") or "")[:400],
                "is_live":         True,
            })
        return jobs
    except Exception:
        return []


def _fetch_all_real_jobs(query: str, location: str, work_mode: str, limit: int) -> List[Dict[str, Any]]:
    """Fan-out to all available job APIs, deduplicate, return up to limit results."""
    all_jobs: List[Dict[str, Any]] = []

    # 1. Adzuna — best for Egypt/MENA if keys available
    all_jobs.extend(_fetch_adzuna(query, location, limit=limit))

    # 2. Remotive — remote roles
    if work_mode in ("any", "remote") or len(all_jobs) < limit:
        all_jobs.extend(_fetch_remotive(query, limit=min(5, limit)))

    # 3. Arbeitnow — hybrid/remote global
    if len(all_jobs) < limit:
        all_jobs.extend(_fetch_arbeitnow(query, limit=min(6, limit)))

    # 4. Jobicy — remote global
    if len(all_jobs) < limit:
        all_jobs.extend(_fetch_jobicy(query, limit=min(5, limit)))

    # Deduplicate by apply_url
    seen: set = set()
    unique: List[Dict[str, Any]] = []
    for j in all_jobs:
        key = (j.get("apply_url") or "").strip()
        if key and key not in seen:
            seen.add(key)
            unique.append(j)
        elif not key:
            unique.append(j)  # keep jobs without URL (AI will handle)

    return unique[:limit * 3]  # return extra for AI to rank


# ─────────────────────────────────────────────────────────────────────────────
# AI MATCHING PROMPT  (ranks REAL jobs + fills gaps with market suggestions)
# ─────────────────────────────────────────────────────────────────────────────
def _build_matching_prompt(
    profile_text: str,
    real_jobs: List[Dict[str, Any]],
    target_role: str,
    location: str,
    work_mode: str,
    salary_expectation: str,
    limit: int,
) -> str:
    real_block = ""
    if real_jobs:
        real_block = f"""
=== REAL LIVE JOB LISTINGS (from public job APIs — use these as priority) ===
{json.dumps(real_jobs, ensure_ascii=False, indent=2)}

INSTRUCTIONS FOR REAL JOBS:
- Rank the above real jobs by match quality to the candidate profile.
- Keep the EXACT title, company, location, apply_url, source_platform, and posted_date from each real listing.
- Add match_score (integer 50–99), why_fit_ar, why_fit_en, key_requirements_matched, missing_skills_tip based on the candidate's CV.
- If fewer than {limit} real jobs are relevant, supplement with AI-suggested market opportunities for the remaining slots (mark source_platform as the most relevant platform, build apply_url as a targeted search URL).
"""
    else:
        real_block = f"""
No live job listings available right now. Generate {limit} highly realistic, market-accurate job opportunities for this profile.
Build apply_url as a targeted platform search URL combining job title + company name.
"""

    return f"""You are a Principal Talent Matching Engine with 20+ years experience at LinkedIn, Wuzzuf, Bayt, Indeed, and Glassdoor.

=== CANDIDATE PROFILE ===
{profile_text[:14000]}

=== SEARCH FILTERS ===
- Target Role   : {target_role or "Infer from CV"}
- Location      : {location or "Egypt, MENA, or Remote"}
- Work Mode     : {work_mode or "any"}
- Salary        : {salary_expectation or "Market rate"}
- Need exactly  : {limit} jobs
{real_block}
=== OUTPUT FORMAT ===
Return ONLY a valid JSON object with EXACTLY this structure (no markdown, no commentary):

{{
  "detected_role": "<Primary role title from CV>",
  "detected_seniority": "<Junior|Mid-Level|Senior|Lead|Manager|Executive>",
  "top_skills": ["Skill1", "Skill2", "Skill3", "Skill4", "Skill5"],
  "candidate_profile_summary_ar": "<2 sentences Arabic>",
  "candidate_profile_summary_en": "<2 sentences English>",
  "market_insights_ar": "<1-2 sentences Arabic about demand/salary trends>",
  "market_insights_en": "<1-2 sentences English about demand/salary trends>",
  "jobs": [
    {{
      "title": "<Exact title from real listing OR realistic suggested title>",
      "company": "<Exact company from real listing OR realistic employer name>",
      "location": "<From real listing or City, Country>",
      "work_mode": "<On-site|Hybrid|Remote>",
      "salary_range": "<From listing or realistic EGP/USD range>",
      "match_score": <integer 50-99, highest match first>,
      "source_platform": "<Exact platform from listing or LinkedIn|Wuzzuf|Bayt|Indeed|Glassdoor>",
      "posted_date": "<From listing or 'Recently'>",
      "apply_url": "<EXACT URL from real listing — do NOT change. If no URL, build: https://www.linkedin.com/jobs/search/?keywords=TITLE+COMPANY&location=LOCATION>",
      "is_live": <true if from real listing, false if AI-suggested>,
      "key_requirements_matched": ["Skill from CV matching this job"],
      "missing_skills_tip": "<1 short tip>",
      "why_fit_ar": "<1 Arabic sentence>",
      "why_fit_en": "<1 English sentence>"
    }}
  ]
}}

Strict Rules:
1. Return EXACTLY {limit} items in "jobs", sorted by match_score descending.
2. NEVER alter apply_url of real listings — keep them exactly as provided.
3. salary_range must reflect real 2025/2026 market rates.
4. key_requirements_matched must only include skills actually in the candidate's CV.
"""


# ─────────────────────────────────────────────────────────────────────────────
# MAIN ENGINE
# ─────────────────────────────────────────────────────────────────────────────
class JobMatcherEngine:
    FALLBACK_MODELS = ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-2.0-flash-lite"]

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.0-flash"):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        self.model   = model or "gemini-2.0-flash"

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

        # ── Step 1: Fetch real live jobs ───────────────────────────────────
        search_query = (target_role or profile_text[:120]).strip()
        real_jobs = _fetch_all_real_jobs(
            query=search_query,
            location=location or "egypt",
            work_mode=work_mode or "any",
            limit=limit,
        )

        # ── Step 2: AI ranks real jobs + fills gaps ────────────────────────
        prompt = _build_matching_prompt(
            profile_text=profile_text.strip(),
            real_jobs=real_jobs,
            target_role=(target_role or "").strip(),
            location=(location or "").strip(),
            work_mode=(work_mode or "any").strip(),
            salary_expectation=(salary_expectation or "").strip(),
            limit=limit,
        )

        client = self._get_client()
        models_to_try = [self.model] + [m for m in self.FALLBACK_MODELS if m != self.model]
        last_error = None
        raw_text   = ""

        for model_name in models_to_try:
            try:
                response = client.models.generate_content(model=model_name, contents=prompt)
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
            raise RuntimeError(f"تعذر الاتصال بمحرك مطابقة الوظائف. {last_error or ''}")

        cleaned = re.sub(r"^```(?:json)?\s*", "", raw_text, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned).strip()

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            m = re.search(r"\{[\s\S]*\}", cleaned)
            if not m:
                raise RuntimeError("تعذر قراءة نتائج الوظائف كـ JSON.")
            data = json.loads(m.group(0))

        # ── Step 3: Normalize output ───────────────────────────────────────
        jobs = data.get("jobs") or []
        normalized: List[Dict[str, Any]] = []
        for idx, job in enumerate(jobs[:limit]):
            if not isinstance(job, dict):
                continue
            title    = str(job.get("title")   or target_role or "Specialist").strip()
            loc      = str(job.get("location") or location    or "Egypt").strip()
            platform = str(job.get("source_platform") or "LinkedIn").strip()
            company  = str(job.get("company")  or "").strip()
            apply_url = str(job.get("apply_url") or "").strip()
            # Only build fallback URL if truly missing
            if not apply_url.startswith("http"):
                apply_url = _build_platform_apply_url(platform, title, loc, company)
            score = int(job.get("match_score") or max(75, 95 - idx * 2))
            score = max(50, min(99, score))
            is_live = bool(job.get("is_live", False))
            normalized.append({
                "title":                   title,
                "company":                 company or "Leading Employer",
                "location":                loc,
                "work_mode":               str(job.get("work_mode") or "Hybrid").strip(),
                "salary_range":            str(job.get("salary_range") or "Competitive").strip(),
                "match_score":             score,
                "source_platform":         platform,
                "posted_date":             str(job.get("posted_date") or "Recently").strip(),
                "apply_url":               apply_url,
                "is_live":                 is_live,
                "key_requirements_matched": job.get("key_requirements_matched") or [],
                "missing_skills_tip":      str(job.get("missing_skills_tip") or "").strip(),
                "why_fit_ar":              str(job.get("why_fit_ar") or "").strip(),
                "why_fit_en":              str(job.get("why_fit_en") or "").strip(),
            })

        return {
            "detected_role":               data.get("detected_role", ""),
            "detected_seniority":          data.get("detected_seniority", ""),
            "top_skills":                  data.get("top_skills") or [],
            "candidate_profile_summary_ar": data.get("candidate_profile_summary_ar", ""),
            "candidate_profile_summary_en": data.get("candidate_profile_summary_en", ""),
            "market_insights_ar":          data.get("market_insights_ar", ""),
            "market_insights_en":          data.get("market_insights_en", ""),
            "real_jobs_found":             len(real_jobs),
            "jobs":                        normalized,
        }
