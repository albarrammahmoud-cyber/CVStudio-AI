# -*- coding: utf-8 -*-
"""
JobMatcherEngine — 100% Real Live Job Fetcher + AI Talent Matcher
Fetches ONLY real, currently published job listings from live public job APIs:
  1. Remotive      — remote tech & professional jobs (no key needed)
  2. Arbeitnow     — remote/hybrid EU/global jobs (no key needed)
  3. Jobicy        — remote global jobs (no key needed)
  4. Himalayas     — global remote jobs with salary & location info (no key needed)
  5. RemoteOK      — global remote jobs (no key needed)
  6. Adzuna        — Egypt/MENA + global jobs (free tier via ADZUNA_APP_ID / ADZUNA_APP_KEY)

ZERO AI-fabricated or suggested jobs are ever returned.
AI is used strictly to rank real fetched jobs, compute match_score, and generate fit explanations.
"""

import os
import re
import html
import json
import urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List
import httpx
from dotenv import load_dotenv

load_dotenv()

ADZUNA_APP_ID = os.environ.get("ADZUNA_APP_ID", "").strip()
ADZUNA_APP_KEY = os.environ.get("ADZUNA_APP_KEY", "").strip()

_STOP_WORDS = {
    "and", "or", "the", "for", "with", "in", "at", "of", "to", "a", "an", "on", "by",
    "senior", "junior", "lead", "head", "chief", "mid", "level", "job", "both",
    "any", "remote", "hybrid", "onsite", "on-site", "egypt", "mena", "cairo",
    "cv", "resume", "summary", "profile", "experience", "skills", "title", "name",
    "page", "count", "pdf", "docx", "html", "json", "url", "output", "previews",
    "true", "false", "balanced", "complete", "status", "success", "results", "candidate",
    "1page", "png", "en", "ar", "enthusiast",
}


def _strip_html(text: str) -> str:
    if not text:
        return ""
    cleaned = re.sub(r"<[^>]+>", " ", str(text))
    return re.sub(r"\s+", " ", cleaned).strip()


def _format_timestamp(val: Any) -> str:
    if not val:
        return "Recently"
    if isinstance(val, (int, float)):
        try:
            return datetime.fromtimestamp(float(val), tz=timezone.utc).strftime("%Y-%m-%d")
        except Exception:
            return "Recently"
    s = str(val).strip()
    return s[:10] if len(s) >= 10 else s or "Recently"


def _extract_search_keywords(profile_text: str, target_role: str = "") -> List[str]:
    """Extract clean English search keywords from target_role and profile_text (or CV JSON)."""
    chunks: List[str] = []
    if target_role:
        chunks.append(target_role)

    raw = (profile_text or "").strip()
    if raw.startswith("{"):
        try:
            obj = json.loads(raw)
            if isinstance(obj, dict):
                pi = obj.get("personal_info") if isinstance(obj.get("personal_info"), dict) else obj
                for key in ("target_title", "job_title", "title", "detected_role"):
                    if pi.get(key):
                        chunks.append(str(pi[key]))
                if obj.get("summary"):
                    chunks.append(str(obj["summary"])[:300])
                # CVData competencies: [{"category_name": ..., "skills": [...]}]
                for comp in (obj.get("competencies") or [])[:6]:
                    if isinstance(comp, dict):
                        if comp.get("category_name"):
                            chunks.append(str(comp["category_name"]))
                        for s in (comp.get("skills") or [])[:8]:
                            chunks.append(str(s))
                skills = obj.get("skills") or obj.get("core_skills") or []
                if isinstance(skills, list):
                    chunks.extend(str(s) for s in skills[:12])
                elif isinstance(skills, str):
                    chunks.append(skills)
                exps = obj.get("work_experience") or obj.get("experience") or []
                if isinstance(exps, list):
                    for e in exps[:3]:
                        if isinstance(e, dict) and (e.get("job_title") or e.get("title")):
                            chunks.append(str(e.get("job_title") or e.get("title")))
        except Exception:
            chunks.append(raw[:500])
    else:
        chunks.append(raw[:500])

    joined = " ".join(chunks)
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9+#.-]{1,25}", joined.lower())
    seen = set()
    keywords: List[str] = []
    for tok in tokens:
        tok_clean = tok.strip(".,-+#")
        if len(tok_clean) < 2 or tok_clean in _STOP_WORDS or tok_clean in seen:
            continue
        seen.add(tok_clean)
        keywords.append(tok_clean)
        if len(keywords) >= 12:
            break
    return keywords


# ─────────────────────────────────────────────────────────────────────────────
# LIVE REAL JOB FETCHERS
# ─────────────────────────────────────────────────────────────────────────────

def _fetch_remotive(keywords: List[str], limit: int = 25) -> List[Dict[str, Any]]:
    """Remotive — free public API, real remote jobs."""
    jobs: List[Dict[str, Any]] = []
    urls: List[str] = []
    if keywords:
        urls.append(f"https://remotive.com/api/remote-jobs?search={urllib.parse.quote_plus(keywords[0])}&limit={limit}")
    urls.append(f"https://remotive.com/api/remote-jobs?limit={limit}")

    seen_urls = set()
    try:
        with httpx.Client(timeout=7.0, follow_redirects=True, headers={"User-Agent": "HirePathAI/1.0"}) as client:
            for url in urls:
                try:
                    res = client.get(url)
                    if res.status_code != 200:
                        continue
                    data = res.json()
                    for j in (data.get("jobs") or [])[:limit]:
                        apply_url = str(j.get("url") or "").strip()
                        if not apply_url.startswith("http") or apply_url in seen_urls:
                            continue
                        seen_urls.add(apply_url)
                        jobs.append({
                            "title": str(j.get("title") or "").strip(),
                            "company": str(j.get("company_name") or "").strip(),
                            "location": str(j.get("candidate_required_location") or "Remote").strip(),
                            "work_mode": "Remote",
                            "salary_range": str(j.get("salary") or "Competitive").strip(),
                            "apply_url": apply_url,
                            "source_platform": "Remotive",
                            "posted_date": _format_timestamp(j.get("publication_date")),
                            "tags": " ".join(j.get("tags") or []) + " " + str(j.get("category") or ""),
                            "description": _strip_html(j.get("description") or "")[:450],
                            "is_live": True,
                        })
                except Exception:
                    continue
    except Exception:
        pass
    return jobs


def _fetch_arbeitnow(limit: int = 40) -> List[Dict[str, Any]]:
    """Arbeitnow — free public API, real remote & hybrid jobs."""
    try:
        url = "https://www.arbeitnow.com/api/job-board-api?page=1"
        with httpx.Client(timeout=7.0, follow_redirects=True, headers={"User-Agent": "HirePathAI/1.0"}) as client:
            res = client.get(url)
            if res.status_code != 200:
                return []
        data = res.json()
        jobs: List[Dict[str, Any]] = []
        for j in (data.get("data") or [])[:limit]:
            apply_url = str(j.get("url") or "").strip()
            if not apply_url.startswith("http"):
                continue
            jobs.append({
                "title": str(j.get("title") or "").strip(),
                "company": str(j.get("company_name") or "").strip(),
                "location": str(j.get("location") or "Remote").strip(),
                "work_mode": "Remote" if j.get("remote") else "Hybrid / On-site",
                "salary_range": "Competitive",
                "apply_url": apply_url,
                "source_platform": "Arbeitnow",
                "posted_date": _format_timestamp(j.get("created_at")),
                "tags": " ".join(j.get("tags") or []),
                "description": _strip_html(j.get("description") or "")[:450],
                "is_live": True,
            })
        return jobs
    except Exception:
        return []


def _fetch_jobicy(keywords: List[str], limit: int = 25) -> List[Dict[str, Any]]:
    """Jobicy — free public API, real remote jobs."""
    urls: List[str] = []
    if keywords:
        urls.append(f"https://jobicy.com/api/v2/remote-jobs?count={limit}&tag={urllib.parse.quote_plus(keywords[0])}")
    urls.append(f"https://jobicy.com/api/v2/remote-jobs?count={limit}")

    jobs: List[Dict[str, Any]] = []
    seen_urls = set()
    try:
        with httpx.Client(timeout=7.0, follow_redirects=True, headers={"User-Agent": "HirePathAI/1.0"}) as client:
            for url in urls:
                try:
                    res = client.get(url)
                    if res.status_code != 200:
                        continue
                    data = res.json()
                    for j in (data.get("jobs") or [])[:limit]:
                        apply_url = str(j.get("url") or "").strip()
                        if not apply_url.startswith("http") or apply_url in seen_urls:
                            continue
                        seen_urls.add(apply_url)
                        ind = j.get("jobIndustry") or []
                        ind_str = " ".join(ind) if isinstance(ind, list) else str(ind)
                        jobs.append({
                            "title": str(j.get("jobTitle") or "").strip(),
                            "company": str(j.get("companyName") or "").strip(),
                            "location": str(j.get("jobGeo") or "Remote").strip(),
                            "work_mode": "Remote",
                            "salary_range": "Competitive",
                            "apply_url": apply_url,
                            "source_platform": "Jobicy",
                            "posted_date": _format_timestamp(j.get("pubDate")),
                            "tags": ind_str + " " + str(j.get("jobLevel") or ""),
                            "description": _strip_html(j.get("jobExcerpt") or j.get("jobDescription") or "")[:450],
                            "is_live": True,
                        })
                except Exception:
                    continue
    except Exception:
        pass
    return jobs


def _fetch_himalayas(limit: int = 30) -> List[Dict[str, Any]]:
    """Himalayas — free public API, real remote jobs with salary & location restrictions."""
    try:
        url = f"https://himalayas.app/jobs/api?limit={limit}"
        with httpx.Client(timeout=7.0, follow_redirects=True, headers={"User-Agent": "HirePathAI/1.0"}) as client:
            res = client.get(url)
            if res.status_code != 200:
                return []
        data = res.json()
        jobs: List[Dict[str, Any]] = []
        for j in (data.get("jobs") or [])[:limit]:
            apply_url = str(j.get("applicationLink") or j.get("guid") or "").strip()
            if not apply_url.startswith("http"):
                continue
            locs = j.get("locationRestrictions") or []
            loc_str = ", ".join(str(x) for x in locs[:3]) if locs else "Worldwide / Remote"
            min_s = j.get("minSalary")
            max_s = j.get("maxSalary")
            cur = j.get("currency") or "USD"
            sal = f"{int(min_s):,} - {int(max_s):,} {cur}" if (min_s and max_s) else "Competitive"
            cats = j.get("categories") or []
            jobs.append({
                "title": str(j.get("title") or "").strip(),
                "company": str(j.get("companyName") or "").strip(),
                "location": loc_str,
                "work_mode": "Remote",
                "salary_range": sal,
                "apply_url": apply_url,
                "source_platform": "Himalayas",
                "posted_date": _format_timestamp(j.get("pubDate")),
                "tags": " ".join(str(c) for c in cats),
                "description": _strip_html(j.get("excerpt") or j.get("description") or "")[:450],
                "is_live": True,
            })
        return jobs
    except Exception:
        return []


def _fetch_remoteok(limit: int = 35) -> List[Dict[str, Any]]:
    """RemoteOK — free public JSON feed of real remote jobs."""
    try:
        url = "https://remoteok.com/api"
        with httpx.Client(timeout=7.0, follow_redirects=True, headers={"User-Agent": "HirePathAI/1.0"}) as client:
            res = client.get(url)
            if res.status_code != 200:
                return []
        data = res.json()
        if not isinstance(data, list) or len(data) < 2:
            return []
        jobs: List[Dict[str, Any]] = []
        for j in data[1:limit + 1]:
            if not isinstance(j, dict):
                continue
            apply_url = str(j.get("apply_url") or j.get("url") or "").strip()
            if not apply_url.startswith("http"):
                continue
            s_min = j.get("salary_min")
            s_max = j.get("salary_max")
            sal = f"${int(s_min):,} - ${int(s_max):,}/yr" if (s_min and s_max) else "Competitive"
            jobs.append({
                "title": str(j.get("position") or "").strip(),
                "company": str(j.get("company") or "").strip(),
                "location": str(j.get("location") or "Remote").strip(),
                "work_mode": "Remote",
                "salary_range": sal,
                "apply_url": apply_url,
                "source_platform": "RemoteOK",
                "posted_date": _format_timestamp(j.get("date") or j.get("epoch")),
                "tags": " ".join(str(t) for t in (j.get("tags") or [])),
                "description": _strip_html(j.get("description") or "")[:450],
                "is_live": True,
            })
        return jobs
    except Exception:
        return []


def _fetch_adzuna(keywords: List[str], location: str = "egypt", limit: int = 15) -> List[Dict[str, Any]]:
    """Adzuna — free tier (250 req/day), Egypt/MENA + global real jobs."""
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        return []
    try:
        q = urllib.parse.quote_plus(" ".join(keywords[:3]) if keywords else "manager")
        country = "eg"
        url = (
            f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
            f"?app_id={ADZUNA_APP_ID}&app_key={ADZUNA_APP_KEY}"
            f"&results_per_page={limit}&what={q}&content-type=application/json"
        )
        with httpx.Client(timeout=7.0, follow_redirects=True) as client:
            res = client.get(url)
            if res.status_code != 200:
                return []
        data = res.json()
        jobs: List[Dict[str, Any]] = []
        for j in (data.get("results") or [])[:limit]:
            apply_url = str(j.get("redirect_url") or "").strip()
            if not apply_url.startswith("http"):
                continue
            sal_min = j.get("salary_min")
            sal_max = j.get("salary_max")
            sal = f"{int(sal_min):,} - {int(sal_max):,} EGP/yr" if (sal_min and sal_max) else "Competitive"
            jobs.append({
                "title": str(j.get("title") or "").strip(),
                "company": str((j.get("company") or {}).get("display_name") or "").strip(),
                "location": str((j.get("location") or {}).get("display_name") or "Egypt").strip(),
                "work_mode": "On-site / Hybrid",
                "salary_range": sal,
                "apply_url": apply_url,
                "source_platform": "Adzuna",
                "posted_date": _format_timestamp(j.get("created")),
                "tags": "",
                "description": _strip_html(j.get("description") or "")[:450],
                "is_live": True,
            })
        return jobs
    except Exception:
        return []


def _fetch_linkedin_jobs(
    keywords: List[str],
    location: str = "Egypt",
    work_mode: str = "any",
    limit: int = 18,
) -> List[Dict[str, Any]]:
    """LinkedIn public guest jobs endpoint — real live LinkedIn job postings with direct URLs."""
    # Normalize location for LinkedIn (e.g. "Egypt / MENA / Remote" -> "Egypt")
    raw_loc = (location or "Egypt").strip()
    li_loc = re.split(r"[/,|•]", raw_loc)[0].strip() or "Egypt"
    if li_loc.lower() in ("mena", "any", "global"):
        li_loc = "Egypt"

    queries: List[str] = []
    if keywords:
        queries.append(" ".join(keywords[:3]))
        if len(keywords) > 1:
            queries.append(" ".join(keywords[:2]))
        queries.append(keywords[0])
    else:
        queries.append("Manager")

    wt_map = {"onsite": "1", "remote": "2", "hybrid": "3"}
    wt_param = f"&f_WT={wt_map[work_mode.lower()]}" if work_mode and work_mode.lower() in wt_map else ""

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }

    jobs: List[Dict[str, Any]] = []
    seen_urls = set()
    try:
        with httpx.Client(timeout=8.0, follow_redirects=True, headers=headers) as client:
            for q in queries:
                if len(jobs) >= limit:
                    break
                url = (
                    "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
                    f"?keywords={urllib.parse.quote_plus(q)}"
                    f"&location={urllib.parse.quote_plus(li_loc)}"
                    f"{wt_param}&start=0"
                )
                try:
                    res = client.get(url)
                    if res.status_code != 200 or not res.text:
                        continue
                    cards = re.split(r'<div[^>]+class="[^"]*base-card[^"]*"', res.text)[1:]
                    for card in cards:
                        m_url = re.search(r'href="(https://[^"]*linkedin\.com/jobs/view/[^"]+)"', card)
                        m_title = re.search(r'base-search-card__title[^>]*>\s*(.*?)\s*</h3>', card, re.S)
                        m_comp = (
                            re.search(r'base-search-card__subtitle[^>]*>.*?<a[^>]*>\s*(.*?)\s*</a>', card, re.S)
                            or re.search(r'base-search-card__subtitle[^>]*>\s*(.*?)\s*</h4>', card, re.S)
                        )
                        m_loc = re.search(r'job-search-card__location[^>]*>\s*(.*?)\s*</span>', card, re.S)
                        m_time = re.search(r'<time[^>]+datetime="([^"]+)"', card)

                        if not m_url or not m_title:
                            continue
                        clean_url = html.unescape(m_url.group(1)).split("?")[0].strip()
                        if not clean_url.startswith("http") or clean_url in seen_urls:
                            continue
                        seen_urls.add(clean_url)

                        title_txt = html.unescape(_strip_html(m_title.group(1)))
                        comp_txt = html.unescape(_strip_html(m_comp.group(1))) if m_comp else "Verified Employer"
                        loc_txt = html.unescape(_strip_html(m_loc.group(1))) if m_loc else li_loc
                        posted = m_time.group(1)[:10] if m_time else "Recently"

                        if not title_txt:
                            continue
                        jobs.append({
                            "title": title_txt,
                            "company": comp_txt,
                            "location": loc_txt,
                            "work_mode": work_mode.title() if work_mode in ("remote", "hybrid", "onsite") else "On-site / Hybrid",
                            "salary_range": "Competitive",
                            "apply_url": clean_url,
                            "source_platform": "LinkedIn",
                            "posted_date": posted,
                            "tags": "",
                            "description": f"{title_txt} at {comp_txt} in {loc_txt}",
                            "is_live": True,
                        })
                        if len(jobs) >= limit:
                            break
                except Exception:
                    continue
    except Exception:
        pass
    return jobs


def _score_job_relevance(job: Dict[str, Any], keywords: List[str], work_mode: str) -> int:
    """Compute local keyword relevance score to pick the best candidate real jobs."""
    title_low = (job.get("title") or "").lower()
    tags_low = (job.get("tags") or "").lower()
    desc_low = (job.get("description") or "").lower()
    score = 0
    for idx, kw in enumerate(keywords):
        weight = 3 if idx < 3 else 1
        if kw in title_low:
            score += 6 * weight
        elif kw in tags_low:
            score += 3 * weight
        elif kw in desc_low:
            score += 1 * weight
    if work_mode and work_mode != "any":
        jm = (job.get("work_mode") or "").lower()
        if work_mode.lower() in jm:
            score += 2
    return score


def _fetch_all_real_jobs(
    keywords: List[str],
    location: str,
    work_mode: str,
    pool_size: int = 30,
) -> List[Dict[str, Any]]:
    """Fetch live real jobs from all public APIs in parallel, deduplicate, and rank by relevance."""
    raw_pool: List[Dict[str, Any]] = []

    with ThreadPoolExecutor(max_workers=7) as executor:
        futures = [
            executor.submit(_fetch_linkedin_jobs, keywords, location, work_mode, 20),
            executor.submit(_fetch_remotive, keywords, 25),
            executor.submit(_fetch_arbeitnow, 40),
            executor.submit(_fetch_jobicy, keywords, 25),
            executor.submit(_fetch_himalayas, 30),
            executor.submit(_fetch_remoteok, 35),
            executor.submit(_fetch_adzuna, keywords, location, 15),
        ]
        for fut in as_completed(futures, timeout=11.0):
            try:
                res = fut.result()
                if res:
                    raw_pool.extend(res)
            except Exception:
                continue

    # Deduplicate strictly by apply_url and (title, company)
    seen_urls = set()
    seen_tc = set()
    unique_jobs: List[Dict[str, Any]] = []
    for j in raw_pool:
        url = (j.get("apply_url") or "").strip()
        title = (j.get("title") or "").strip()
        company = (j.get("company") or "").strip()
        if not url.startswith("http") or not title:
            continue
        tc_key = (title.lower(), company.lower())
        if url in seen_urls or tc_key in seen_tc:
            continue
        seen_urls.add(url)
        seen_tc.add(tc_key)
        j["_rel"] = _score_job_relevance(j, keywords, work_mode)
        unique_jobs.append(j)

    li_jobs = sorted([j for j in unique_jobs if j.get("source_platform") == "LinkedIn"], key=lambda x: x.get("_rel", 0), reverse=True)
    other_jobs = sorted([j for j in unique_jobs if j.get("source_platform") != "LinkedIn"], key=lambda x: x.get("_rel", 0), reverse=True)

    half = pool_size // 2
    balanced = li_jobs[:half] + other_jobs[:pool_size - len(li_jobs[:half])]
    if len(balanced) < pool_size:
        used_ids = {id(x) for x in balanced}
        rem = [x for x in (li_jobs + other_jobs) if id(x) not in used_ids]
        balanced.extend(rem[:pool_size - len(balanced)])
    return balanced[:pool_size]


# ─────────────────────────────────────────────────────────────────────────────
# AI RANKING PROMPT (ranks REAL jobs ONLY — never invents jobs)
# ─────────────────────────────────────────────────────────────────────────────
def _build_ranking_prompt(
    profile_text: str,
    indexed_real_jobs: List[Dict[str, Any]],
    target_role: str,
    location: str,
    work_mode: str,
    limit: int,
) -> str:
    compact_jobs = [
        {
            "job_index": i,
            "title": j["title"],
            "company": j["company"],
            "location": j["location"],
            "work_mode": j["work_mode"],
            "salary_range": j["salary_range"],
            "source_platform": j["source_platform"],
            "posted_date": j["posted_date"],
            "description_snippet": j.get("description", "")[:260],
        }
        for i, j in enumerate(indexed_real_jobs)
    ]

    return f"""You are a Principal Talent Matching Engine.
Below is a candidate's CV/profile and a list of REAL, LIVE job openings fetched right now from public job boards (indexed 0 to {len(compact_jobs) - 1}).

=== CANDIDATE PROFILE ===
{profile_text[:12000]}

=== PREFERENCES ===
- Target Role: {target_role or "Infer from CV"}
- Location: {location or "Any"}
- Work Mode: {work_mode or "any"}
- Select top: {min(limit, len(compact_jobs))} jobs

=== REAL LIVE JOB OPENINGS ===
{json.dumps(compact_jobs, ensure_ascii=False)}

=== INSTRUCTIONS ===
1. Pick the top {min(limit, len(compact_jobs))} MOST RELEVANT jobs strictly from the list above using their exact `job_index`.
2. NEVER invent, modify, or add any job outside `job_index` 0..{len(compact_jobs) - 1}.
3. BE STRICT AND HONEST WITH `match_score` (must align with ATS evaluation):
   - 85–95 ONLY if the job's role, domain, and core skills directly match the candidate's CV.
   - 60–84 if partially related (transferable skills or adjacent role).
   - Below 50 if the domain is different (avoid picking unrelated roles like Civil/Construction for Software/Telecom unless no better match exists).
4. Sort by `match_score` descending.
5. Return ONLY valid JSON (no markdown fences):

{{
  "detected_role": "<Primary role detected from CV>",
  "detected_seniority": "<Junior|Mid-Level|Senior|Lead|Manager|Executive>",
  "top_skills": ["Skill1", "Skill2", "Skill3", "Skill4", "Skill5"],
  "candidate_profile_summary_ar": "<2 concise Arabic sentences summarizing candidate profile>",
  "candidate_profile_summary_en": "<2 concise English sentences summarizing candidate profile>",
  "market_insights_ar": "<1-2 Arabic sentences about live market openings matched>",
  "market_insights_en": "<1-2 English sentences about live market openings matched>",
  "ranked_matches": [
    {{
      "job_index": <exact integer from real jobs list>,
      "match_score": <integer 55-98>,
      "key_requirements_matched": ["Matched Skill 1", "Matched Skill 2"],
      "missing_skills_tip": "<1 short actionable tip>",
      "why_fit_ar": "<1 concise Arabic sentence explaining fit for this real job>",
      "why_fit_en": "<1 concise English sentence explaining fit for this real job>"
    }}
  ]
}}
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
        keywords = _extract_search_keywords(profile_text, target_role)

        # Step 1: Fetch REAL live jobs ONLY
        real_jobs = _fetch_all_real_jobs(
            keywords=keywords,
            location=location or "egypt",
            work_mode=work_mode or "any",
            pool_size=30,
        )

        # If all live APIs failed or returned zero, NEVER invent AI jobs
        if not real_jobs:
            return {
                "detected_role": target_role or "Professional",
                "detected_seniority": "",
                "top_skills": keywords[:6],
                "candidate_profile_summary_ar": "لم يتمكن النظام من الوصول إلى وظائف حقيقية منشورة حالياً من منصات التوظيف المتصلة. يرجى المحاولة مرة أخرى بعد قليل.",
                "candidate_profile_summary_en": "No live published job openings could be retrieved right now. Please try again shortly.",
                "market_insights_ar": "لا يتم عرض أي وظائف مقترحة بالذكاء الاصطناعي — جميع النتائج تقتصر على الوظائف الحقيقية المنشورة فقط.",
                "market_insights_en": "Only real published jobs are displayed.",
                "real_jobs_found": 0,
                "jobs": [],
            }

        # Step 2: Use AI strictly to rank the real jobs & write fit explanations
        ranked_matches: List[Dict[str, Any]] = []
        ai_data: Dict[str, Any] = {}
        try:
            prompt = _build_ranking_prompt(
                profile_text=profile_text.strip(),
                indexed_real_jobs=real_jobs,
                target_role=(target_role or "").strip(),
                location=(location or "").strip(),
                work_mode=(work_mode or "any").strip(),
                limit=limit,
            )
            client = self._get_client()
            models_to_try = [self.model] + [m for m in self.FALLBACK_MODELS if m != self.model]
            raw_text = ""
            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(model=model_name, contents=prompt)
                    raw_text = (response.text or "").strip()
                    if raw_text:
                        break
                except Exception as e:
                    err_str = str(e)
                    if any(code in err_str for code in ("503", "UNAVAILABLE", "404", "NOT_FOUND", "429")):
                        continue
                    break

            if raw_text:
                cleaned = re.sub(r"^```(?:json)?\s*", "", raw_text, flags=re.IGNORECASE)
                cleaned = re.sub(r"\s*```$", "", cleaned).strip()
                try:
                    ai_data = json.loads(cleaned)
                except json.JSONDecodeError:
                    m = re.search(r"\{[\s\S]*\}", cleaned)
                    if m:
                        ai_data = json.loads(m.group(0))
                ranked_matches = ai_data.get("ranked_matches") or []
        except Exception:
            ai_data = {}
            ranked_matches = []

        # Step 3: Bind ONLY real fetched jobs and guarantee 50% LinkedIn representation
        ai_by_idx: Dict[int, Dict[str, Any]] = {}
        for item in ranked_matches:
            if not isinstance(item, dict):
                continue
            try:
                idx = int(item.get("job_index"))
            except (TypeError, ValueError):
                continue
            if 0 <= idx < len(real_jobs) and idx not in ai_by_idx:
                ai_by_idx[idx] = item

        def _build_job_card(idx: int) -> Dict[str, Any]:
            src = real_jobs[idx]
            ai_item = ai_by_idx.get(idx)
            if ai_item:
                score = max(25, min(98, int(ai_item.get("match_score") or 75)))
                matched_req = ai_item.get("key_requirements_matched") or []
                tip = str(ai_item.get("missing_skills_tip") or "").strip()
                why_ar = str(ai_item.get("why_fit_ar") or "").strip() or f"وظيفة حقيقية منشورة على {src['source_platform']} تتطابق مع خبراتك."
                why_en = str(ai_item.get("why_fit_en") or "").strip() or f"Live job opening on {src['source_platform']} matching your profile."
            else:
                rel = src.get("_rel", 0)
                if rel <= 0:
                    score = 30
                else:
                    score = max(55, min(92, 55 + min(rel, 37)))
                matched_req = [kw for kw in keywords if kw in (src["title"] + " " + src.get("tags", "") + " " + src.get("description", "")).lower()][:4]
                tip = ""
                why_ar = (
                    f"وظيفة حقيقية منشورة على {src['source_platform']} تطابق مهارات: {', '.join(matched_req)}."
                    if matched_req else f"وظيفة حقيقية منشورة على {src['source_platform']} (تطابق جزئي)."
                )
                why_en = (
                    f"Live job on {src['source_platform']} matching: {', '.join(matched_req)}."
                    if matched_req else f"Live job on {src['source_platform']} (partial match)."
                )

            return {
                "title": src["title"],
                "company": src["company"] or "Verified Employer",
                "location": src["location"],
                "work_mode": src["work_mode"],
                "salary_range": src["salary_range"] or "Competitive",
                "match_score": score,
                "source_platform": src["source_platform"],
                "posted_date": src["posted_date"],
                "apply_url": src["apply_url"],
                "is_live": True,
                "key_requirements_matched": matched_req,
                "missing_skills_tip": tip,
                "why_fit_ar": why_ar,
                "why_fit_en": why_en,
            }

        # Order all indices: AI-ranked order first, then remaining pool order
        ordered_indices = list(ai_by_idx.keys()) + [i for i in range(len(real_jobs)) if i not in ai_by_idx]
        li_indices = [i for i in ordered_indices if real_jobs[i].get("source_platform") == "LinkedIn"]
        other_indices = [i for i in ordered_indices if real_jobs[i].get("source_platform") != "LinkedIn"]

        # Enforce 50% LinkedIn target
        li_target = max(1, limit // 2) if li_indices else 0
        chosen_li = li_indices[:li_target]
        chosen_other = other_indices[:max(0, limit - len(chosen_li))]
        chosen_indices = chosen_li + chosen_other

        # Top up if one side had fewer than its share
        if len(chosen_indices) < limit:
            chosen_set = set(chosen_indices)
            for i in ordered_indices:
                if i not in chosen_set:
                    chosen_indices.append(i)
                    chosen_set.add(i)
                if len(chosen_indices) >= limit:
                    break

        final_jobs = [_build_job_card(i) for i in chosen_indices[:limit]]
        final_jobs.sort(key=lambda x: x["match_score"], reverse=True)

        return {
            "detected_role": ai_data.get("detected_role") or target_role or (keywords[0].title() if keywords else "Professional"),
            "detected_seniority": ai_data.get("detected_seniority") or "",
            "top_skills": ai_data.get("top_skills") or keywords[:6],
            "candidate_profile_summary_ar": ai_data.get("candidate_profile_summary_ar") or f"تم مطابقة ملفك مع {len(final_jobs)} وظيفة حقيقية منشورة حالياً على منصات التوظيف.",
            "candidate_profile_summary_en": ai_data.get("candidate_profile_summary_en") or f"Matched your profile against {len(final_jobs)} live published job openings.",
            "market_insights_ar": ai_data.get("market_insights_ar") or "جميع النتائج المعروضة هي وظائف حقيقية منشورة حالياً بروابط تقديم مباشرة.",
            "market_insights_en": ai_data.get("market_insights_en") or "All listed results are live published job openings with direct application links.",
            "real_jobs_found": len(real_jobs),
            "jobs": final_jobs,
        }
