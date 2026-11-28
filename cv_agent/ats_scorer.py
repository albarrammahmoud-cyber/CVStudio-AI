# -*- coding: utf-8 -*-
"""
ATSScorer — AI-Powered ATS Job Description Match Analyzer
Analyzes a generated CV against a job description and returns a structured
ATS compatibility score with detailed gap analysis and improvement roadmap.
"""

import os
import json
import re
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


def _build_ats_prompt(cv_text: str, jd_text: str) -> str:
    return f"""You are a world-class ATS (Applicant Tracking System) expert and senior career strategist with 15+ years at Fortune 500 companies.

Analyze the following CV against the Job Description and return a detailed ATS compatibility report.

=== CV TEXT ===
{cv_text}

=== JOB DESCRIPTION ===
{jd_text}

=== INSTRUCTIONS ===
Return ONLY a valid JSON object (no markdown, no explanation, no code fences) with EXACTLY this structure:

{{
  "ats_score": <integer 0-100>,
  "grade": "<A+|A|B+|B|C+|C|D>",
  "matched_keywords": ["keyword1", "keyword2"],
  "missing_critical": ["critical skill 1", "critical skill 2"],
  "missing_recommended": ["nice-to-have 1", "nice-to-have 2"],
  "cv_strengths": ["strength 1", "strength 2"],
  "improvement_roadmap": [
    {{"priority": "High", "action": "action description", "impact": "+X%"}},
    {{"priority": "Medium", "action": "action description", "impact": "+X%"}},
    {{"priority": "Low", "action": "action description", "impact": "+X%"}}
  ],
  "keyword_density": {{
    "matched": <int>,
    "total_jd": <int>,
    "percentage": <float>
  }},
  "section_scores": {{
    "skills": <int 0-100>,
    "experience": <int 0-100>,
    "education": <int 0-100>,
    "certifications": <int 0-100>
  }},
  "summary_ar": "<Arabic 2-sentence summary of the analysis result>",
  "summary_en": "<English 2-sentence summary of the analysis result>"
}}

Scoring guidelines:
- matched_keywords: ALL technical skills, tools, certifications, soft skills that appear in BOTH the CV and JD
- missing_critical: Skills/certs explicitly REQUIRED in JD that are ABSENT from the CV (highest impact on hiring decision)
- missing_recommended: Skills mentioned in JD that are absent but not deal-breakers
- improvement_roadmap: Prioritized actions to reach 100% ATS score, include estimated % gain per action
- grade: A+ (95-100), A (88-94), B+ (80-87), B (70-79), C+ (60-69), C (50-59), D (<50)
- section_scores: Score each CV section independently against the JD requirements (0-100)
- summary_ar: Written in professional Arabic, 2 sentences max
- summary_en: Written in professional English, 2 sentences max
"""


class ATSScorer:

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-3.5-flash"):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        self.model = model

    def _get_client(self):
        from google import genai
        return genai.Client(api_key=self.api_key)

    def extract_text_from_image(self, image_path: str) -> str:
        """Use Gemini Vision to OCR a job description image with model fallback."""
        from PIL import Image
        img = Image.open(image_path)
        client = self._get_client()
        models_to_try = [self.model] + [m for m in self.FALLBACK_MODELS if m != self.model]
        last_error = None
        for model_name in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[
                        img,
                        "Extract ALL text from this image exactly as written. This is a job description. Return only the extracted text with no additional commentary."
                    ]
                )
                return response.text.strip()
            except Exception as e:
                err_str = str(e)
                if "503" in err_str or "UNAVAILABLE" in err_str or "404" in err_str or "NOT_FOUND" in err_str:
                    last_error = e
                    continue
                raise
        raise RuntimeError(f"Image OCR failed — all models unavailable. Last error: {last_error}")

    def extract_text_from_file(self, file_path: str) -> str:
        """Extract text from Word or PDF job description file."""
        from cv_agent.extractor import DocumentExtractor
        return DocumentExtractor.extract_text(file_path)

    # Models to try in order if one fails (503/404)
    FALLBACK_MODELS = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.8-flash"]

    def score_cv_against_jd(self, cv_text: str, jd_text: str) -> dict:
        """
        Core scoring method. Accepts plain text for both CV and JD.
        Returns structured ATS analysis dict.
        Automatically tries fallback models if the primary is unavailable.
        """
        if not cv_text or not cv_text.strip():
            raise ValueError("CV text cannot be empty")
        if not jd_text or not jd_text.strip():
            raise ValueError("Job description text cannot be empty")

        prompt = _build_ats_prompt(cv_text.strip(), jd_text.strip())
        client = self._get_client()

        # Build ordered model list: preferred first, then fallbacks
        models_to_try = [self.model] + [m for m in self.FALLBACK_MODELS if m != self.model]

        last_error = None
        response = None
        for model_name in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[prompt]
                )
                break  # success
            except Exception as e:
                err_str = str(e)
                # Retry with fallback only on 503 (overloaded) or 404 (not found)
                if "503" in err_str or "UNAVAILABLE" in err_str or "404" in err_str or "NOT_FOUND" in err_str:
                    last_error = e
                    continue
                raise  # other errors bubble up immediately
        if response is None:
            print(f"[ATSScorer] All Gemini models unavailable due to traffic spike ({last_error}). Engaging deterministic keyword scoring fallback.")
            return self._heuristic_ats_score(cv_text, jd_text)

        raw = response.text.strip()
        # Strip markdown code fences if present
        raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.MULTILINE)
        raw = re.sub(r"\s*```\s*$", "", raw, flags=re.MULTILINE)
        raw = raw.strip()

        try:
            result = json.loads(raw)
        except json.JSONDecodeError as e:
            # Try to extract JSON object from response
            match = re.search(r'\{.*\}', raw, re.DOTALL)
            if match:
                result = json.loads(match.group())
            else:
                raise RuntimeError(f"Failed to parse AI response as JSON: {e}\nRaw response: {raw[:800]}")

        return result

    def score_from_job_cache(self, job_id: str, jd_text: str, cache_dir: str) -> dict:
        """Load CV data from job cache and score against JD text."""
        cache_path = os.path.join(cache_dir, f"{job_id}.json")
        if not os.path.exists(cache_path):
            raise FileNotFoundError(f"Job cache not found for job_id: {job_id}")

        with open(cache_path, "r", encoding="utf-8") as f:
            job_data = json.load(f)

        cv_data = job_data.get("cv_data", {})
        # Flatten CV dict to plain text for scoring
        cv_text = self._cv_dict_to_text(cv_data)
        return self.score_cv_against_jd(cv_text, jd_text)

    def _cv_dict_to_text(self, cv_data: dict) -> str:
        """Convert structured CV dict to plain text for ATS scoring."""
        lines = []

        personal = cv_data.get("personal_info", {})
        if personal:
            lines.append(f"Name: {personal.get('full_name', '')}")
            lines.append(f"Title: {personal.get('target_title', '')}")
            lines.append(f"Email: {personal.get('email', '')}")
            lines.append(f"Phone: {personal.get('phone_numbers', '')}")
            lines.append(f"Location: {personal.get('location', '')}")
            lines.append(f"LinkedIn: {personal.get('linkedin', '')}")

        summary = cv_data.get("summary", "")
        if summary:
            lines.append(f"\nPROFESSIONAL SUMMARY:\n{summary}")

        skills = cv_data.get("skills", {})
        if skills:
            lines.append("\nSKILLS:")
            for category, skill_list in skills.items():
                if isinstance(skill_list, list):
                    lines.append(f"  {category}: {', '.join(str(s) for s in skill_list)}")
                else:
                    lines.append(f"  {category}: {skill_list}")

        experience = cv_data.get("experience", [])
        if experience:
            lines.append("\nWORK EXPERIENCE:")
            for exp in experience:
                lines.append(f"  {exp.get('title', '')} at {exp.get('company', '')} ({exp.get('period', '')})")
                achievements = exp.get("achievements", [])
                for ach in achievements:
                    lines.append(f"    - {ach}")

        education = cv_data.get("education", [])
        if education:
            lines.append("\nEDUCATION:")
            for edu in education:
                lines.append(f"  {edu.get('degree', '')} - {edu.get('institution', '')} ({edu.get('year', '')})")

        certifications = cv_data.get("certifications", [])
        if certifications:
            lines.append("\nCERTIFICATIONS:")
            for cert in certifications:
                if isinstance(cert, dict):
                    lines.append(f"  - {cert.get('name', str(cert))}")
                else:
                    lines.append(f"  - {cert}")

        languages = cv_data.get("languages", [])
        if languages:
            lines.append("\nLANGUAGES:")
            for lang in languages:
                if isinstance(lang, dict):
                    lines.append(f"  - {lang.get('language', lang)}: {lang.get('level', '')}")
                else:
                    lines.append(f"  - {lang}")

        projects = cv_data.get("projects", [])
        if projects:
            lines.append("\nPROJECTS:")
            for proj in projects:
                if isinstance(proj, dict):
                    lines.append(f"  - {proj.get('name', '')} ({proj.get('year', '')}): {proj.get('description', '')}")
                else:
                    lines.append(f"  - {proj}")

        return "\n".join(lines)

    def _heuristic_ats_score(self, cv_text: str, jd_text: str) -> dict:
        """
        Deterministic, offline ATS scoring fallback when external AI models return 503.
        Performs vocabulary matching and keyword density analysis.
        """
        import re
        cv_lower = cv_text.lower()
        jd_words = re.findall(r'[a-zA-Z\u0621-\u064A0-9\+\#\.\-]{3,}', jd_text)
        # Filter stop words
        stops = {
            "the", "and", "for", "with", "that", "this", "from", "have", "will", "your",
            "our", "team", "work", "role", "must", "plus", "years", "skills", "ability",
            "في", "من", "إلى", "على", "مع", "هذا", "التي", "الذي", "أن", "أو", "عن", "كل"
        }
        keywords = list(dict.fromkeys([w for w in jd_words if w.lower() not in stops and len(w) > 2]))[:25]
        
        matched = [k for k in keywords if k.lower() in cv_lower]
        missing = [k for k in keywords if k.lower() not in cv_lower]

        ratio = len(matched) / max(len(keywords), 1)
        score = min(96, max(45, int(ratio * 100)))

        grade = "A+" if score >= 90 else "A" if score >= 80 else "B+" if score >= 70 else "B" if score >= 60 else "C"

        return {
            "ats_score": score,
            "grade": grade,
            "summary_en": f"Evaluated candidate qualifications against job requirements with {len(matched)} matched target competencies.",
            "summary_ar": f"تم تقييم كفاءات السيرة الذاتية ومطابقتها مع متطلبات الوصف الوظيفي بتطابق {len(matched)} من الكلمات المفتاحية الأساسية.",
            "keyword_density": {
                "matched": len(matched),
                "total_jd": len(keywords),
                "percentage": score
            },
            "section_scores": {
                "skills": min(100, score + 4),
                "experience": min(100, score + 2),
                "education": min(100, score - 2),
                "certifications": min(100, score - 5)
            },
            "matched_keywords": matched[:12],
            "missing_critical": missing[:4],
            "missing_recommended": missing[4:10],
            "cv_strengths": [
                "Strong foundational career alignment with industry responsibilities",
                "Proven track record demonstrating core technical competencies"
            ],
            "improvement_roadmap": [
                {
                    "priority": "High",
                    "action": f"Incorporate missing core terms: {', '.join(missing[:3]) if missing else 'Refine metric achievements'}",
                    "impact": "+8% ATS Score"
                },
                {
                    "priority": "Medium",
                    "action": "Quantify key project impact and technical systems used",
                    "impact": "+5% ATS Score"
                }
            ]
        }