# -*- coding: utf-8 -*-
"""
InterviewPrepEngine — 25-Year Global Talent Acquisition & Executive Interview Coach
Analyzes a candidate's CV against a specific target Job Description (JD) and builds:
- Interview Readiness Score (0-100) + 5-axis diagnostic
- Hiring Manager / Recruiter Mindset & Hidden Evaluation Criteria
- 30s & 90s Tailored Elevator Pitch
- Candidate-vs-JD Gap Defense ("Bridge & Pivot" scripts)
- 10 Tailored Interview Questions (Behavioral STAR, Technical/Role-Specific, Curveball)
- Smart Reverse-Interview Questions to Ask the Interviewer
- Salary Negotiation Playbook & 48h Thank-You Email
- Live Mock Answer Evaluator (scores & upgrades user's practice answers)
"""

import os
import json
import re
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv

load_dotenv()


STAGE_LABELS = {
    "hr_screening": "HR & Talent Acquisition Screening (First Round)",
    "technical_functional": "Technical & Functional Hiring Manager Interview",
    "executive_panel": "Executive / VP / Panel Interview",
    "case_behavioral": "Competency, Behavioral (STAR) & Case Assessment",
}


def _build_interview_prep_prompt(
    cv_text: str,
    jd_text: str,
    target_role: str = "",
    company_name: str = "",
    interview_stage: str = "technical_functional",
    language: str = "both",
) -> str:
    stage_desc = STAGE_LABELS.get(interview_stage, STAGE_LABELS["technical_functional"])
    lang_instruction = (
        "Respond in professional Arabic (with standard international English technical/HR terms where natural)."
        if language == "ar"
        else "Respond in crisp, executive English."
        if language == "en"
        else "Respond primarily in the language of the Job Description while providing both Arabic and English verdict summaries (`fit_verdict_ar` and `fit_verdict_en`). For questions, pitches, and scripts, write in the JD's primary language (or bilingual Arabic/English where helpful)."
    )

    return f"""You are a world-class VP of Talent Acquisition, Executive Recruiter, and Interview Coach with 25+ years of experience hiring for Fortune 500 enterprises, Big 4 consultancies, and top global tech/engineering organizations.

Your mission: Prepare this exact candidate to win the specific job below. Ground EVERY answer, STAR story, and gap defense in the candidate's REAL facts from their CV — never invent fake employers, degrees, or metrics (if a metric is missing, use a realistic bracketed placeholder like [X%] or [X projects]).

=== CANDIDATE CV / PROFILE ===
{cv_text[:16000]}

=== TARGET JOB DESCRIPTION (JD) ===
{jd_text[:12000]}

=== TARGET ROLE & COMPANY ===
Target Role: {target_role or "Infer from Job Description"}
Target Company: {company_name or "Target Organization (infer if mentioned in JD)"}
Interview Stage: {stage_desc}

=== LANGUAGE INSTRUCTION ===
{lang_instruction}

=== OUTPUT FORMAT ===
Return ONLY a valid JSON object (no markdown fences, no commentary) with EXACTLY this structure:
{{
  "target_role": "<resolved target role>",
  "company_name": "<resolved company name>",
  "interview_stage": "{interview_stage}",
  "readiness_score": <integer 0-100 representing realistic interview readiness based on CV vs JD>,
  "grade": "<A+|A|B+|B|C+|C>",
  "fit_verdict_ar": "<2-3 sentences in executive Arabic assessing interview readiness, biggest competitive edge, and main focus area>",
  "fit_verdict_en": "<2-3 sentences in executive English assessing interview readiness, biggest competitive edge, and main focus area>",
  "section_scores": {{
    "role_alignment": <int 0-100>,
    "star_story_readiness": <int 0-100>,
    "technical_depth": <int 0-100>,
    "executive_presence": <int 0-100>,
    "gap_defense": <int 0-100>
  }},
  "interviewer_mindset": {{
    "what_they_really_want": [
      "<hidden priority 1 the hiring manager is screening for>",
      "<hidden priority 2>",
      "<hidden priority 3>"
    ],
    "red_flags_to_avoid": [
      "<red flag 1 for this specific role/seniority>",
      "<red flag 2>",
      "<red flag 3>"
    ],
    "winning_positioning": "<1-2 sharp sentences defining the exact persona/angle the candidate should project>"
  }},
  "elevator_pitch": {{
    "pitch_30s": "<concise 30-second Tell Me About Yourself script tailored to this JD>",
    "pitch_90s": "<executive 90-second narrative connecting past achievements to this company's needs>",
    "key_proof_points": [
      "<proof point 1 from CV>",
      "<proof point 2 from CV>",
      "<proof point 3 from CV>"
    ]
  }},
  "gap_defense_strategies": [
    {{
      "gap": "<specific requirement in JD that is weak or missing in CV>",
      "risk_level": "High",
      "dont_say": "<defensive or weak answer to avoid>",
      "say_instead": "<confident, diplomatic Bridge & Pivot script>",
      "bridge_proof": "<transferable skill/project from CV to cite>"
    }},
    {{
      "gap": "<second gap or potential objection>",
      "risk_level": "Medium",
      "dont_say": "<what not to say>",
      "say_instead": "<diplomatic pivot script>",
      "bridge_proof": "<transferable proof>"
    }},
    {{
      "gap": "<third gap or transition question>",
      "risk_level": "Medium",
      "dont_say": "<what not to say>",
      "say_instead": "<diplomatic pivot script>",
      "bridge_proof": "<transferable proof>"
    }}
  ],
  "questions": [
    {{
      "id": 1,
      "category": "Behavioral (STAR)",
      "difficulty": "Standard",
      "question": "<tailored behavioral question>",
      "why_they_ask": "<recruiter intent behind this question>",
      "model_answer": "<full, ready-to-speak personalized executive answer>",
      "star_breakdown": {{
        "situation": "<S from candidate's CV>",
        "task": "<T>",
        "action": "<A>",
        "result": "<R with impact>"
      }},
      "avoid_mistakes": "<common trap to avoid>"
    }}
  ],
  "questions_to_ask_interviewer": [
    {{
      "audience": "Hiring Manager",
      "question": "<high-IQ strategic question>",
      "why_it_impresses": "<why senior recruiters love this question>"
    }}
  ],
  "negotiation_playbook": {{
    "anchor_strategy": "<how to handle salary expectations for this role without underselling or pricing out>",
    "value_levers": [
      "<unique value lever 1 from CV>",
      "<unique value lever 2>",
      "<unique value lever 3>"
    ],
    "closing_statement": "<powerful closing sentence at the end of the interview>",
    "thank_you_email_subject": "<sharp subject line>",
    "thank_you_email_body": "<ready-to-send 48h follow-up email referencing the role>"
  }},
  "prep_checklist": [
    {{"timeframe": "48h Before", "task": "<concrete prep task>"}},
    {{"timeframe": "24h Before", "task": "<concrete prep task>"}},
    {{"timeframe": "2h Before", "task": "<concrete prep task>"}},
    {{"timeframe": "Post-Interview", "task": "<concrete follow-up task>"}}
  ]
}}

CRITICAL RULES:
- Generate AT LEAST 9 tailored questions in `questions`: 4 "Behavioral (STAR)", 3 "Technical / Role-Specific", and 2 "Curveball & Stress".
- Generate EXACTLY 5 smart questions in `questions_to_ask_interviewer` spanning Recruiter, Hiring Manager, and Executive levels.
- Keep JSON strictly valid (escape double quotes inside strings properly).
"""


def _build_answer_eval_prompt(
    question: str,
    user_answer: str,
    jd_text: str = "",
    target_role: str = "",
    company_name: str = "",
    language: str = "both",
) -> str:
    return f"""You are a 25-year Global Executive Interview Coach & Talent Acquisition VP.
Evaluate the candidate's practice answer to the interview question below.

=== INTERVIEW QUESTION ===
{question}

=== TARGET ROLE / COMPANY ===
Role: {target_role or "Target Role"} | Company: {company_name or "Target Company"}
JD Context: {(jd_text or "")[:3000]}

=== CANDIDATE'S PRACTICE ANSWER ===
{user_answer[:6000]}

=== LANGUAGE ===
{language} (Provide feedback_ar and feedback_en; write upgraded_answer in the same language as the candidate's answer or question.)

Return ONLY valid JSON (no markdown fences):
{{
  "score": <int 0-100>,
  "grade": "<A+|A|B+|B|C+|C|D>",
  "star_check": {{
    "situation": <true|false>,
    "task": <true|false>,
    "action": <true|false>,
    "result": <true|false>
  }},
  "feedback_ar": "<2-3 sentences of constructive Arabic HR feedback>",
  "feedback_en": "<2-3 sentences of constructive English HR feedback>",
  "strengths": ["<what worked well 1>", "<what worked well 2>"],
  "improvements": ["<specific fix 1>", "<specific fix 2>"],
  "upgraded_answer": "<rewritten executive-grade version of the candidate's answer preserving their real facts>"
}}"""


class InterviewPrepEngine:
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
                timeout=110.0,
            )
            if r.status_code >= 400:
                raise RuntimeError(f"{r.status_code} {r.text[:300]}")
            payload = r.json()
            candidates = payload.get("candidates") or []
            if not candidates:
                return ""
            parts = (candidates[0].get("content") or {}).get("parts") or []
            return "".join(str(p.get("text") or "") for p in parts).strip()

    def _call_json(self, prompt: str) -> Dict[str, Any]:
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

        cleaned = re.sub(r"^```(?:json)?\s*", "", raw_text, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned).strip()

        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{[\s\S]*\}", cleaned)
            if not match:
                raise RuntimeError("تعذر قراءة استجابة الذكاء الاصطناعي كـ JSON منظم.")
            return json.loads(match.group(0))

    def generate_blueprint(
        self,
        cv_text: str,
        jd_text: str,
        target_role: str = "",
        company_name: str = "",
        interview_stage: str = "technical_functional",
        language: str = "both",
    ) -> Dict[str, Any]:
        if not jd_text or not jd_text.strip():
            raise ValueError("يرجى إدخال الوصف الوظيفي (Job Description) للوظيفة المستهدفة.")
        if not cv_text or not cv_text.strip():
            raise ValueError("يرجى اختيار سيرة ذاتية من المنصة أو رفع/لصق سيرتك الذاتية.")

        prompt = _build_interview_prep_prompt(
            cv_text=cv_text.strip(),
            jd_text=jd_text.strip(),
            target_role=target_role.strip(),
            company_name=company_name.strip(),
            interview_stage=interview_stage or "technical_functional",
            language=language or "both",
        )
        data = self._call_json(prompt)

        # Normalize key fields defensively
        score = int(data.get("readiness_score") or 76)
        score = max(0, min(100, score))
        data["readiness_score"] = score
        data["grade"] = data.get("grade") or (
            "A+" if score >= 90 else "A" if score >= 82 else "B+" if score >= 74 else "B" if score >= 65 else "C+"
        )
        data["target_role"] = data.get("target_role") or target_role or "Target Position"
        data["company_name"] = data.get("company_name") or company_name or "Target Organization"
        data["interview_stage"] = data.get("interview_stage") or interview_stage
        if not isinstance(data.get("section_scores"), dict):
            data["section_scores"] = {
                "role_alignment": score,
                "star_story_readiness": max(55, score - 4),
                "technical_depth": max(55, score - 2),
                "executive_presence": min(96, score + 3),
                "gap_defense": max(50, score - 8),
            }
        data.setdefault("questions", [])
        data.setdefault("gap_defense_strategies", [])
        data.setdefault("questions_to_ask_interviewer", [])
        data.setdefault("prep_checklist", [])
        return data

    def translate_blueprint(self, blueprint: Dict[str, Any], target_lang: str) -> Dict[str, Any]:
        """Translate all narrative fields of an interview blueprint into 'ar' or 'en' preserving JSON structure."""
        is_ar = target_lang.lower().startswith("ar")
        lang_desc = (
            "modern executive Arabic (keep standard technical terms, frameworks, company names, and acronyms like STAR, ATS, Python, React, ISO 9001 in English)"
            if is_ar
            else "crisp, executive Fortune-500 English"
        )
        prompt = f"""You are a senior bilingual HR & Executive Career Translator.
Translate ALL text values inside the JSON object below into {lang_desc}.

RULES:
- Return ONLY a valid JSON object with the EXACT SAME keys, array lengths, integers, and structure.
- Do NOT translate JSON keys or numeric scores.
- Translate every question, model_answer, star_breakdown (situation, task, action, result), why_they_ask, avoid_mistakes, elevator_pitch (pitch_30s, pitch_90s, key_proof_points), gap_defense_strategies (gap, dont_say, say_instead, bridge_proof), interviewer_mindset, questions_to_ask_interviewer, negotiation_playbook (anchor_strategy, value_levers, closing_statement, thank_you_email_subject, thank_you_email_body), and prep_checklist tasks.
- Keep `category` in English/Arabic cleanly (e.g., if Arabic: "سلوكي (STAR)" / "فني / تخصصي" / "أسئلة ضغط وتحدي"; if English: "Behavioral (STAR)" / "Technical / Role-Specific" / "Curveball & Stress").

=== SOURCE JSON ===
{json.dumps(blueprint, ensure_ascii=False)}
"""
        translated = self._call_json(prompt)
        if not isinstance(translated, dict) or not translated.get("questions"):
            return dict(blueprint)
        translated["readiness_score"] = blueprint.get("readiness_score", translated.get("readiness_score", 76))
        translated["grade"] = blueprint.get("grade", translated.get("grade", "A"))
        translated["section_scores"] = blueprint.get("section_scores", translated.get("section_scores", {}))
        return translated

    def generate_bilingual_blueprints(
        self,
        cv_text: str,
        jd_text: str,
        target_role: str = "",
        company_name: str = "",
        interview_stage: str = "technical_functional",
        language: str = "both",
    ) -> Dict[str, Any]:
        """Generate primary blueprint plus complete Arabic and English versions for dual PDF export."""
        primary = self.generate_blueprint(
            cv_text=cv_text,
            jd_text=jd_text,
            target_role=target_role,
            company_name=company_name,
            interview_stage=interview_stage,
            language=language,
        )
        sample_txt = " ".join([
            str((primary.get("elevator_pitch") or {}).get("pitch_30s") or ""),
            str(((primary.get("questions") or [{}])[0] if primary.get("questions") else {}).get("question") or ""),
        ])
        ar_chars = sum(1 for ch in sample_txt if "\u0600" <= ch <= "\u06FF")
        primary_is_ar = ar_chars >= 20

        if primary_is_ar:
            ar_bp = primary
            try:
                en_bp = self.translate_blueprint(primary, "en")
            except Exception:
                en_bp = dict(primary)
        else:
            en_bp = primary
            try:
                ar_bp = self.translate_blueprint(primary, "ar")
            except Exception:
                ar_bp = dict(primary)

        return {
            "primary": primary,
            "ar": ar_bp,
            "en": en_bp,
        }

    def evaluate_answer(
        self,
        question: str,
        user_answer: str,
        jd_text: str = "",
        target_role: str = "",
        company_name: str = "",
        language: str = "both",
    ) -> Dict[str, Any]:
        if not question or not question.strip():
            raise ValueError("يرجى تحديد سؤال المقابلة أولاً.")
        if not user_answer or len(user_answer.strip()) < 15:
            raise ValueError("يرجى كتابة إجابتك التدريبية (15 حرفاً على الأقل) ليتم تقييمها.")

        prompt = _build_answer_eval_prompt(
            question=question.strip(),
            user_answer=user_answer.strip(),
            jd_text=jd_text.strip(),
            target_role=target_role.strip(),
            company_name=company_name.strip(),
            language=language or "both",
        )
        data = self._call_json(prompt)
        score = max(0, min(100, int(data.get("score") or 70)))
        data["score"] = score
        data["grade"] = data.get("grade") or ("A" if score >= 85 else "B+" if score >= 75 else "B" if score >= 65 else "C")
        return data
