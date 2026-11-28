# -*- coding: utf-8 -*-
"""
ATSReportBuilder — Professional Executive ATS Audit Report Generator
Compiles comprehensive ATS diagnostic reports into pixel-perfect Vector PDFs
in both Arabic and English.
"""

import os
import datetime
import uuid
from typing import Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader
from cv_agent.pdf_builder import PDFBuilder


class ATSReportBuilder:
    def __init__(self, templates_dir: Optional[str] = None):
        if templates_dir is None:
            templates_dir = os.path.join(os.path.dirname(__file__), "templates")
        self.env = Environment(loader=FileSystemLoader(templates_dir))

    def generate_report(
        self,
        ats_result: Dict[str, Any],
        language: str = "ar",
        candidate_name: Optional[str] = None,
        target_title: Optional[str] = None,
        output_dir: str = "./output/ats_reports"
    ) -> Dict[str, Any]:
        """
        Generate both HTML and Vector PDF ATS Diagnostic Report with full safety fallbacks.
        """
        is_ar = language.lower() in ["ar", "arabic"]
        template_name = "template_ats_report_ar.html.j2" if is_ar else "template_ats_report_en.html.j2"
        template = self.env.get_template(template_name)

        ref_id = str(uuid.uuid4())[:8].upper()
        now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

        # Defensive fallbacks for all required template fields
        safe_r = dict(ats_result or {})
        safe_r.setdefault("ats_score", 0)
        safe_r.setdefault("grade", "—")
        safe_r.setdefault("summary_ar", "")
        safe_r.setdefault("summary_en", "")
        safe_r.setdefault("matched_keywords", [])
        safe_r.setdefault("missing_critical", [])
        safe_r.setdefault("missing_recommended", [])
        safe_r.setdefault("cv_strengths", [])
        safe_r.setdefault("improvement_roadmap", [])

        # Section scores safety
        sec_scores = safe_r.get("section_scores") or {}
        if not isinstance(sec_scores, dict):
            sec_scores = {}
        sec_scores.setdefault("skills", 0)
        sec_scores.setdefault("experience", 0)
        sec_scores.setdefault("education", 0)
        sec_scores.setdefault("certifications", 0)
        safe_r["section_scores"] = sec_scores

        # Keyword density safety
        kw_density = safe_r.get("keyword_density") or {}
        if not isinstance(kw_density, dict):
            kw_density = {}
        matched_cnt = kw_density.get("matched", len(safe_r.get("matched_keywords", [])))
        total_cnt = kw_density.get("total_jd", (
            matched_cnt +
            len(safe_r.get("missing_critical", [])) +
            len(safe_r.get("missing_recommended", []))
        ) or 1)
        pct = kw_density.get("percentage")
        if pct is None:
            pct = round((matched_cnt / total_cnt) * 100) if total_cnt > 0 else 0
        kw_density["matched"] = matched_cnt
        kw_density["total_jd"] = total_cnt
        kw_density["percentage"] = pct
        safe_r["keyword_density"] = kw_density

        rendered_html = template.render(
            r=safe_r,
            candidate_name=candidate_name or ("محمود البرام" if is_ar else "Mahmoud Albarram"),
            target_title=target_title or ("المسمى الوظيفي المستهدف" if is_ar else "Target Executive Role"),
            audit_date=now_str,
            ref_id=ref_id
        )

        os.makedirs(output_dir, exist_ok=True)
        lang_suffix = "AR" if is_ar else "EN"
        report_id = f"ATS_Audit_Report_{lang_suffix}_{ref_id}"

        html_path = os.path.join(output_dir, f"{report_id}.html")
        pdf_path = os.path.join(output_dir, f"{report_id}.pdf")

        with open(html_path, "w", encoding="utf-8") as f:
            f.write(rendered_html)

        pdf_result = PDFBuilder.html_to_pdf(html_path, pdf_path, generate_previews=False)

        return {
            "ref_id": ref_id,
            "language": "ar" if is_ar else "en",
            "html_path": html_path,
            "pdf_path": pdf_result["pdf_path"],
            "filename": os.path.basename(pdf_path)
        }
