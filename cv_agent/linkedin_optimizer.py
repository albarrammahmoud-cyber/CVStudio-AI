# -*- coding: utf-8 -*-
"""
LinkedInOptimizer — 20-Year Executive LinkedIn Strategist & Recruiter SEO Engine
Analyzes LinkedIn profile PDFs or raw career text and generates:
- Profile Audit Score (0-100) & Section Breakdown
- 4 Recruiter-SEO Headlines (<= 220 chars)
- Executive About / Summary (EN & AR)
- High-Impact Experience Bullet Upgrades
- Top 25 LinkedIn Skills & Recruiter Keywords
- 3 Outreach & InMail Templates (Connection Note <= 300 chars, Recruiter DM, Hiring Manager DM)
- 2 Starter Thought-Leadership LinkedIn Posts
"""

import os
import json
import re
from typing import Optional, Dict, Any
from dotenv import load_dotenv

load_dotenv()


def _build_linkedin_prompt(
    profile_text: str,
    target_role: str = "",
    target_industry: str = "",
    language: str = "both",
) -> str:
    return f"""You are a world-class LinkedIn Profile Strategist, Executive Career Coach, and Recruiter SEO Specialist with 20+ years of experience optimizing profiles for top executives and professionals across Egypt, MENA, and global markets.

Analyze the candidate's LinkedIn profile / career background below and produce a complete, ready-to-paste LinkedIn Optimization Blueprint.

=== CANDIDATE PROFILE / LINKEDIN PDF TEXT ===
{profile_text}

=== TARGET ROLE ===
{target_role or "Best matching senior/target role based on candidate experience"}

=== TARGET INDUSTRY / MARKET ===
{target_industry or "Egypt, GCC / MENA & Global Enterprise Market"}

=== OUTPUT LANGUAGE PREFERENCE ===
{language} (Provide both crisp English and Arabic where requested; if 'ar' prioritize Arabic explanations with international English keywords; if 'en' prioritize English; if 'both' provide rich bilingual value.)

=== INSTRUCTIONS ===
Return ONLY a valid JSON object (no markdown fences, no commentary) with EXACTLY this structure:

{{
  "profile_score": <integer 0-100 representing CURRENT profile before optimization>,
  "grade": "<A+|A|B+|B|C+|C|D>",
  "final_score": <integer 90-98 representing EXPECTED FINAL score AFTER applying all generated optimizations>,
  "final_grade": "<A+|A>",
  "score_improvement": "<e.g. +32%>",
  "section_scores": {{
    "headline": <int 0-100>,
    "about": <int 0-100>,
    "experience": <int 0-100>,
    "skills": <int 0-100>,
    "keywords_seo": <int 0-100>
  }},
  "final_section_scores": {{
    "headline": <int 92-99>,
    "about": <int 90-98>,
    "experience": <int 88-97>,
    "skills": <int 92-99>,
    "keywords_seo": <int 92-99>
  }},
  "final_evaluation_ar": "<2-3 sentences in professional Arabic summarizing the final readiness of the LinkedIn profile after applying the generated Headline, About, Skills, and Experience upgrades>",
  "final_evaluation_en": "<2-3 sentences in professional English summarizing the final readiness of the LinkedIn profile after applying all generated optimizations>",
  "summary_ar": "<2-3 sentences in professional Arabic summarizing current LinkedIn strength and top opportunity>",
  "summary_en": "<2-3 sentences in professional English summarizing current LinkedIn strength and top opportunity>",
  "strengths": ["strength 1", "strength 2", "strength 3"],
  "critical_gaps": ["gap 1", "gap 2", "gap 3"],
  "action_plan": [
    {{"priority": "High", "action_ar": "خطوة عملية واضحة بالعربية", "action_en": "Clear action in English", "impact": "+12%"}},
    {{"priority": "High", "action_ar": "خطوة عملية واضحة بالعربية", "action_en": "Clear action in English", "impact": "+10%"}},
    {{"priority": "Medium", "action_ar": "خطوة عملية واضحة بالعربية", "action_en": "Clear action in English", "impact": "+8%"}}
  ],
  "headlines": [
    {{"angle": "Recruiter SEO Formula", "text": "<Headline <= 220 chars>", "char_count": <int>}},
    {{"angle": "Value & Impact Proposition", "text": "<Headline <= 220 chars>", "char_count": <int>}},
    {{"angle": "Executive / Leadership Brand", "text": "<Headline <= 220 chars>", "char_count": <int>}},
    {{"angle": "Bilingual / MENA Market", "text": "<Headline <= 220 chars>", "char_count": <int>}}
  ],
  "about_en": "<Complete, engaging first-person LinkedIn About section in English (Hook + Key Achievements with metrics + Core Competencies + Call to Action with contact/invite)>",
  "about_ar": "<Complete, engaging first-person LinkedIn About section in Arabic (جملة افتتاحية قوية + الإنجازات بالأرقام + التخصصات الأساسية + دعوة للتواصل)>",
  "experience_upgrades": [
    {{"role": "Role / Company", "before": "Weak or generic duty", "after": "Strong impact-driven LinkedIn bullet with metrics & keywords"}}
  ],
  "skills_seo": ["Skill 1", "Skill 2", "Skill 3"],
  "outreach_messages": {{
    "connection_note": "<Personalized connection request <= 300 chars with [Name] and [Company] placeholders>",
    "recruiter_dm": "<Professional InMail/DM to a Recruiter after applying or expressing interest>",
    "hiring_manager_dm": "<Concise high-value message to a Hiring Manager / Director>"
  }},
  "starter_posts": [
    {{"topic": "Post 1 Title", "content": "<Ready-to-publish LinkedIn post with hook, value, and hashtags>"}},
    {{"topic": "Post 2 Title", "content": "<Ready-to-publish LinkedIn post with hook, story/lesson, and hashtags>"}}
  ]
}}

Strict quality rules:
- Every headline MUST be <= 220 characters and set accurate char_count.
- connection_note MUST be <= 300 characters.
- skills_seo MUST contain 20 to 25 high-value LinkedIn Recruiter SEO skills/keywords.
- Do NOT invent fake companies or degrees that are not in the candidate profile; use realistic placeholders like [X%] only when metric is missing, or elevate real facts from the input.
"""


class LinkedInOptimizer:
    FALLBACK_MODELS = ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.8-flash"]

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-3.5-flash"):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        self.model = model or "gemini-3.5-flash"

    def _generate_with_model(self, model_name: str, prompt: str) -> str:
        if not self.api_key:
            raise RuntimeError("يرجى إدخال مفتاح Gemini API في إعدادات الذكاء الاصطناعي أو متغيرات البيئة.")
        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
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
                params={"key": self.api_key},
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=90.0,
            )
            if r.status_code >= 400:
                raise RuntimeError(f"{r.status_code} {r.text[:300]}")
            payload = r.json()
            candidates = payload.get("candidates") or []
            if not candidates:
                return ""
            parts = (candidates[0].get("content") or {}).get("parts") or []
            return "".join(str(p.get("text") or "") for p in parts).strip()

    def extract_text_from_file(self, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".txt":
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        from cv_agent.extractor import DocumentExtractor
        return DocumentExtractor.extract_text(file_path)

    def optimize_profile(
        self,
        profile_text: str,
        target_role: str = "",
        target_industry: str = "",
        language: str = "both",
    ) -> Dict[str, Any]:
        if not profile_text or not profile_text.strip():
            raise ValueError("يرجى رفع ملف LinkedIn PDF أو إدخال بيانات الخبرة والمسمى الوظيفي.")

        prompt = _build_linkedin_prompt(
            profile_text=profile_text.strip()[:18000],
            target_role=target_role.strip(),
            target_industry=target_industry.strip(),
            language=language,
        )

        models_to_try = [self.model] + [m for m in self.FALLBACK_MODELS if m != self.model]
        last_error = None
        raw_text = ""

        for model_name in models_to_try:
            try:
                raw_text = self._generate_with_model(model_name, prompt)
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

        # Clean markdown fences if present
        cleaned = re.sub(r"^```(?:json)?\s*", "", raw_text, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned).strip()

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{[\s\S]*\}", cleaned)
            if not match:
                raise RuntimeError("تعذر قراءة استجابة الذكاء الاصطناعي كـ JSON منظم.")
            data = json.loads(match.group(0))

        # Ensure accurate char_count on headlines
        for h in data.get("headlines", []) or []:
            if isinstance(h, dict) and "text" in h:
                h["char_count"] = len(str(h["text"]))

        # Ensure deterministic post-optimization final evaluation fields exist
        cur_score = int(data.get("profile_score") or 62)
        final_score = int(data.get("final_score") or min(98, max(91, cur_score + 26)))
        if final_score <= cur_score:
            final_score = min(98, cur_score + 18)
        data["final_score"] = final_score
        data["final_grade"] = data.get("final_grade") or ("A+" if final_score >= 93 else "A")
        data["score_improvement"] = data.get("score_improvement") or f"+{max(1, final_score - cur_score)}%"
        if not isinstance(data.get("final_section_scores"), dict):
            sec = data.get("section_scores") or {}
            data["final_section_scores"] = {
                "headline": min(99, max(93, int(sec.get("headline", 60)) + 28)),
                "about": min(98, max(91, int(sec.get("about", 58)) + 30)),
                "experience": min(97, max(90, int(sec.get("experience", 62)) + 24)),
                "skills": min(99, max(94, int(sec.get("skills", 65)) + 26)),
                "keywords_seo": min(99, max(94, int(sec.get("keywords_seo", 55)) + 32)),
            }
        if not data.get("final_evaluation_ar"):
            data["final_evaluation_ar"] = (
                f"بعد تطبيق التحسينات المولّدة عبر HirePath AI™ (العنوان المهني، النبذة، ترقية الخبرات، و25 كلمة مفتاحية)، "
                f"يرتفع تقييم جاهزية ملف LinkedIn من {cur_score}% إلى {final_score}% ({data['final_grade']}) ليصبح متوافقاً مع خوارزمية بحث مسؤولي التوظيف."
            )
        if not data.get("final_evaluation_en"):
            data["final_evaluation_en"] = (
                f"After applying the HirePath AI™ optimizations (SEO Headlines, About, Experience upgrades, and 25 Recruiter Keywords), "
                f"your LinkedIn profile readiness rises from {cur_score}% to {final_score}% ({data['final_grade']})."
            )

        return data
