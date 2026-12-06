# -*- coding: utf-8 -*-
"""
InterviewReportBuilder — Executive Interview Preparation Playbook PDF Generator
Compiles full Job-Specific Interview Prep blueprints into pixel-perfect A4 Vector PDFs
in both Arabic (RTL) and English (LTR).
"""

import os
import datetime
import uuid
from typing import Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader
from cv_agent.pdf_builder import PDFBuilder


STAGE_LABELS_AR = {
    "hr_screening": "مقابلة الموارد البشرية الأولية (HR Screening)",
    "technical_functional": "المقابلة الفنية ومدير القسم (Technical & Hiring Manager)",
    "executive_panel": "المقابلة التنفيذية ولجنة التقييم (Executive Panel)",
    "case_behavioral": "تقييم الكفاءات السلوكية ودراسة الحالة (STAR & Case)",
}

STAGE_LABELS_EN = {
    "hr_screening": "HR & Talent Acquisition Screening (First Round)",
    "technical_functional": "Technical & Functional Hiring Manager Interview",
    "executive_panel": "Executive / VP / Panel Interview",
    "case_behavioral": "Competency, Behavioral (STAR) & Case Assessment",
}


class InterviewReportBuilder:
    def __init__(self, templates_dir: Optional[str] = None):
        if templates_dir is None:
            templates_dir = os.path.join(os.path.dirname(__file__), "templates")
        self.env = Environment(loader=FileSystemLoader(templates_dir))

    def generate_report(
        self,
        blueprint: Dict[str, Any],
        language: str = "ar",
        candidate_name: Optional[str] = None,
        output_dir: str = "./output/interview_reports",
    ) -> Dict[str, Any]:
        """Generate HTML + Vector A4 PDF for the full Interview Prep Playbook."""
        is_ar = language.lower().startswith("ar")
        template_name = (
            "template_interview_report_ar.html.j2"
            if is_ar
            else "template_interview_report_en.html.j2"
        )
        template = self.env.get_template(template_name)

        ref_id = str(uuid.uuid4())[:8].upper()
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

        safe = dict(blueprint or {})
        score = int(safe.get("readiness_score") or 75)
        safe["readiness_score"] = max(0, min(100, score))
        safe.setdefault("grade", "A")
        safe.setdefault("target_role", "المسمى الوظيفي المستهدف" if is_ar else "Target Executive Role")
        safe.setdefault("company_name", "الشركة المستهدفة" if is_ar else "Target Organization")
        safe.setdefault("fit_verdict_ar", "")
        safe.setdefault("fit_verdict_en", "")

        sec = safe.get("section_scores") or {}
        if not isinstance(sec, dict):
            sec = {}
        for k in ("role_alignment", "star_story_readiness", "technical_depth", "executive_presence", "gap_defense"):
            sec.setdefault(k, score)
        safe["section_scores"] = sec

        mindset = safe.get("interviewer_mindset") or {}
        if not isinstance(mindset, dict):
            mindset = {}
        mindset.setdefault("what_they_really_want", [])
        mindset.setdefault("red_flags_to_avoid", [])
        mindset.setdefault("winning_positioning", "")
        safe["interviewer_mindset"] = mindset

        pitch = safe.get("elevator_pitch") or {}
        if not isinstance(pitch, dict):
            pitch = {}
        pitch.setdefault("pitch_30s", "")
        pitch.setdefault("pitch_90s", "")
        pitch.setdefault("key_proof_points", [])
        safe["elevator_pitch"] = pitch

        safe.setdefault("gap_defense_strategies", [])
        safe.setdefault("questions", [])
        safe.setdefault("questions_to_ask_interviewer", [])
        neg = safe.get("negotiation_playbook") or {}
        if not isinstance(neg, dict):
            neg = {}
        neg.setdefault("anchor_strategy", "")
        neg.setdefault("value_levers", [])
        neg.setdefault("closing_statement", "")
        neg.setdefault("thank_you_email_subject", "")
        neg.setdefault("thank_you_email_body", "")
        safe["negotiation_playbook"] = neg
        safe.setdefault("prep_checklist", [])

        stage_key = str(safe.get("interview_stage") or "technical_functional")
        stage_label = (STAGE_LABELS_AR if is_ar else STAGE_LABELS_EN).get(stage_key, stage_key)

        rendered_html = template.render(
            r=safe,
            candidate_name=candidate_name or ("المرشح التنفيذي" if is_ar else "Executive Candidate"),
            stage_label=stage_label,
            report_date=now_str,
            ref_id=ref_id,
        )

        os.makedirs(output_dir, exist_ok=True)
        lang_suffix = "AR" if is_ar else "EN"
        file_base = f"Interview_Playbook_{lang_suffix}_{ref_id}"
        html_path = os.path.join(output_dir, f"{file_base}.html")
        pdf_path = os.path.join(output_dir, f"{file_base}.pdf")

        with open(html_path, "w", encoding="utf-8") as f:
            f.write(rendered_html)

        pdf_result = PDFBuilder.html_to_pdf(html_path, pdf_path, generate_previews=False)

        return {
            "ref_id": ref_id,
            "language": "ar" if is_ar else "en",
            "html_path": html_path,
            "pdf_path": pdf_result.get("pdf_path") or pdf_path,
            "pdf_url": f"/output/interview_reports/{file_base}.pdf",
            "html_url": f"/output/interview_reports/{file_base}.html",
        }
