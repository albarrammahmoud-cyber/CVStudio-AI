# -*- coding: utf-8 -*-
"""
End-to-End Pipeline Runner for the ATS CV AI Agent
Supports:
- Multi-format file processing (.docx, .doc, .pdf)
- Full ATS career intake survey
- Two-stage gap detection & mini-survey fulfillment
- Pixel-perfect 2-page vector PDF generation (English & Arabic)
- Executive ATS Word (.docx) generation (English & Arabic)
"""

import os
import json
from typing import Dict, Any, List, Optional
from cv_agent.extractor import DocumentExtractor
from cv_agent.agent import CareerIntelligenceAgent, prioritize_cv_by_relevance
from cv_agent.renderer import ResumeRenderer
from cv_agent.pdf_builder import PDFBuilder
from cv_agent.docx_builder import DocxBuilder
from cv_agent.models import CVData
from cv_agent.survey import detect_cv_gaps, merge_gap_answers, survey_to_prompt_text


class CVAgentPipeline:
    def __init__(self, provider: str = "auto", api_key: Optional[str] = None, model: Optional[str] = None):
        self.agent = CareerIntelligenceAgent(provider=provider, api_key=api_key, model=model)
        self.renderer = ResumeRenderer()

    def process_file(
        self,
        file_path: str,
        output_dir: str = "./output",
        languages: List[str] = ["en", "ar"],
        generate_previews: bool = True
    ) -> Dict[str, Any]:
        """
        Process any supported document (.docx, .pdf) and generate ATS HTML, PDF, and DOCX resumes.
        """
        os.makedirs(output_dir, exist_ok=True)
        base_name = os.path.splitext(os.path.basename(file_path))[0].replace(" ", "_")

        # Step 1: Extract text
        print(f"[1/4] Extracting text from {file_path}...")
        raw_text = DocumentExtractor.extract_text(file_path)
        print(f"      Extracted {len(raw_text.splitlines())} lines.")

        return self._generate_from_raw_text(raw_text, output_dir, base_name, languages, generate_previews)

    # Backward compatibility
    def process_docx(self, docx_path: str, **kwargs) -> Dict[str, Any]:
        return self.process_file(docx_path, **kwargs)

    def extract_and_audit(self, file_path: str) -> Dict[str, Any]:
        """
        Stage 1 of the Gap-Fill flow:
        Extracts document text, runs initial AI structuring, and audits completeness against the ATS survey.
        """
        print(f"[Audit] Extracting text from {file_path}...")
        raw_text = DocumentExtractor.extract_text(file_path)
        
        print("[Audit] Analyzing career facts via AI Agent...")
        # Use English for initial canonical fact extraction
        cv_data = self.agent.analyze_and_structure(raw_text, language="English")

        print("[Audit] Performing ATS completeness audit & gap detection...")
        gap_report = detect_cv_gaps(cv_data)
        print(f"        Completeness score: {gap_report['completeness_score']}% ({gap_report['gaps_count']} gaps found)")

        return {
            "cv_data": cv_data.model_dump(),
            "raw_text_preview": raw_text[:600],
            "gap_report": gap_report
        }

    def process_survey(
        self,
        survey_data: Dict[str, Any],
        output_dir: str = "./output",
        languages: List[str] = ["en", "ar"],
        generate_previews: bool = True
    ) -> Dict[str, Any]:
        """
        Process a full career survey submission and generate ATS resumes (PDF + DOCX).
        """
        os.makedirs(output_dir, exist_ok=True)
        candidate_name = survey_data.get("full_name", "Candidate").replace(" ", "_")
        base_name = f"Survey_{candidate_name}"

        # Convert survey payload to rich text prompt
        raw_text = survey_to_prompt_text(survey_data)
        return self._generate_from_raw_text(raw_text, output_dir, base_name, languages, generate_previews)

    def preview_cv(
        self,
        survey_data: Optional[Dict[str, Any]] = None,
        base_cv_data_dict: Optional[Dict[str, Any]] = None,
        gap_answers: Optional[Dict[str, Any]] = None,
        languages: str = "both",
    ) -> Dict[str, Any]:
        """
        Generate an HTML preview of the CV without building PDF/DOCX or consuming final quota.
        """
        preview_lang = "ar" if str(languages).lower() == "ar" else "en"
        lang_label = "Arabic" if preview_lang == "ar" else "English"

        if survey_data is not None:
            raw_text = survey_to_prompt_text(survey_data)
            active_cv = self.agent.analyze_and_structure(raw_text, language=lang_label)
        elif base_cv_data_dict is not None:
            initial_cv = CVData.model_validate(base_cv_data_dict)
            merged_cv = prioritize_cv_by_relevance(merge_gap_answers(initial_cv, gap_answers or {}))
            # Always run AI language alignment & translation so 100% of preview matches target language
            active_cv = self.agent.analyze_and_structure(merged_cv.model_dump_json(), language=lang_label)
        else:
            raise ValueError("Either survey_data or base_cv_data_dict is required for preview.")

        html_content = self.renderer.render(active_cv, language=preview_lang, layout="2page")
        return {
            "preview_html": html_content,
            "cv_data": active_cv.model_dump(),
            "language": preview_lang,
        }

    def finalize_with_gaps(
        self,
        base_cv_data_dict: Dict[str, Any],
        gap_answers: Dict[str, Any],
        output_dir: str = "./output",
        languages: List[str] = ["en", "ar"],
        generate_previews: bool = True
    ) -> Dict[str, Any]:
        """
        Stage 2 of Gap-Fill flow:
        Merges user answers to the mini-survey, then generates both English & Arabic resumes (PDF + DOCX).
        """
        os.makedirs(output_dir, exist_ok=True)
        initial_cv = CVData.model_validate(base_cv_data_dict)
        
        # Merge gaps into CVData and enforce relevance-first ordering
        merged_cv = prioritize_cv_by_relevance(merge_gap_answers(initial_cv, gap_answers))
        base_name = f"Complete_{merged_cv.personal_info.full_name.replace(' ', '_')}"

        results = {}
        for lang in languages:
            lang_code = "en" if "en" in lang.lower() else "ar"
            lang_label = "English" if lang_code == "en" else "Arabic"

            # Always pass through AI language alignment & full translation so EN is 100% English and AR is 100% Arabic
            print(f"[Finalize] Translating & aligning CV to 100% {lang_label} executive ATS standards...")
            active_cv = self.agent.analyze_and_structure(
                merged_cv.model_dump_json(),
                language=lang_label
            )

            results[lang_code] = self._build_language_outputs(
                cv_data=active_cv,
                output_dir=output_dir,
                base_name=base_name,
                lang_code=lang_code,
                generate_previews=generate_previews,
            )

        return results

    def generate_from_existing_data(
        self,
        cv_data_en: CVData,
        cv_data_ar: CVData,
        output_dir: str = "./output",
        base_name: str = "Client_CV"
    ) -> Dict[str, Any]:
        """
        Render directly from pre-existing CVData without calling LLM (offline mode / demo).
        Generates HTML, PDF, and DOCX for both languages.
        """
        os.makedirs(output_dir, exist_ok=True)
        results = {}

        import re
        from datetime import datetime

        def _parse_sort_key(date_str: str, is_current: bool = False) -> tuple:
            txt = (date_str or "").strip().lower()
            if is_current or any(k in txt for k in ("present", "current", "now", "حتى الآن", "حتي الان", "الآن", "الان", "مستمر")):
                return (9999, 12)
            years = [int(y) for y in re.findall(r"(19\d{2}|20\d{2})", txt)]
            yr = max(years) if years else 0
            months = {
                "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
                "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
                "يناير": 1, "فبراير": 2, "مارس": 3, "أبريل": 4, "ابريل": 4,
                "مايو": 5, "يونيو": 6, "يوليو": 7, "أغسطس": 8, "اغسطس": 8,
                "سبتمبر": 9, "أكتوبر": 10, "اكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12,
            }
            mo = 0
            for name, num in months.items():
                if name in txt:
                    mo = num
                    break
            return (yr, mo)

        def _normalize_ats_cv_data(cv: CVData) -> CVData:
            # 1. Strip incomplete/bare LinkedIn URLs (e.g. "linkedin.com/in" without a username slug)
            li = (cv.personal_info.linkedin_url or "").strip()
            if li:
                li_clean = re.sub(r"^https?://(www\.)?", "", li, flags=re.I).rstrip("/")
                if li_clean.lower() in ("linkedin.com", "linkedin.com/in", "linkedin.com/pub") or (
                    "linkedin.com/in/" in li_clean.lower() and len(li_clean.split("/in/", 1)[1].strip("/ ")) < 2
                ):
                    cv.personal_info.linkedin_url = None

            # 2. Force strict reverse-chronological sort on work_experience (Newest -> Oldest)
            if cv.work_experience and len(cv.work_experience) > 1:
                cv.work_experience.sort(
                    key=lambda e: (
                        _parse_sort_key(e.end_date, bool(e.is_current)),
                        _parse_sort_key(e.start_date, False),
                    ),
                    reverse=True,
                )

            # 3. Force strict reverse-chronological sort on education (Newest -> Oldest)
            if cv.education and len(cv.education) > 1:
                cv.education.sort(
                    key=lambda ed: _parse_sort_key(ed.graduation_date, False),
                    reverse=True,
                )

            return cv

        for lang_code, cv_data in [("en", cv_data_en), ("ar", cv_data_ar)]:
            cv_data = _normalize_ats_cv_data(cv_data)
            # 1. JSON
            json_path = os.path.join(output_dir, f"{base_name}_{lang_code}.json")
            with open(json_path, "w", encoding="utf-8") as f:
                f.write(cv_data.model_dump_json(indent=2))

            # 2. HTML
            html_path = os.path.join(output_dir, f"{base_name}_{lang_code}.html")
            self.renderer.render_to_file(cv_data, html_path, language=lang_code)
            
            # 3. PDF (Master 2-Page)
            pdf_path = os.path.join(output_dir, f"{base_name}_{lang_code}.pdf")
            pdf_result = PDFBuilder.html_to_pdf(html_path, pdf_path, generate_previews=True)

            # 3b. Executive 1-Page PDF
            html_1page_path = os.path.join(output_dir, f"{base_name}_{lang_code}_1page.html")
            self.renderer.render_to_file(cv_data, html_1page_path, language=lang_code, layout="1page")
            pdf_1page_path = os.path.join(output_dir, f"{base_name}_{lang_code}_1page.pdf")
            pdf_1page_result = PDFBuilder.html_to_pdf(html_1page_path, pdf_1page_path, generate_previews=False, strict_single_page=True)

            # 4. DOCX
            docx_path = os.path.join(output_dir, f"{base_name}_{lang_code}.docx")
            DocxBuilder.build_docx(cv_data, docx_path, language=lang_code)

            results[lang_code] = {
                "json_path": json_path,
                "html_path": html_path,
                "pdf_path": pdf_result["pdf_path"],
                "pdf_1page_path": pdf_1page_result["pdf_path"],
                "html_1page_path": html_1page_path,
                "docx_path": docx_path,
                "page_count": pdf_result["page_count"],
                "is_balanced_2_page": pdf_result["is_balanced_2_page"],
                "previews": pdf_result["preview_images"],
                "candidate_name": cv_data.personal_info.full_name,
                "target_title": cv_data.personal_info.target_title
            }

        return results

    def _generate_from_raw_text(
        self,
        raw_text: str,
        output_dir: str,
        base_name: str,
        languages: List[str],
        generate_previews: bool
    ) -> Dict[str, Any]:
        results = {}

        for lang in languages:
            lang_code = "en" if "en" in lang.lower() else "ar"
            lang_label = "English" if lang_code == "en" else "Arabic"
            print(f"\n[AI Agent] Structuring {lang_label} CV...")

            cv_data = self.agent.analyze_and_structure(raw_text, language=lang_label)
            results[lang_code] = self._build_language_outputs(
                cv_data=cv_data,
                output_dir=output_dir,
                base_name=base_name,
                lang_code=lang_code,
                generate_previews=generate_previews,
            )

        return results

    def _build_language_outputs(
        self,
        cv_data: CVData,
        output_dir: str,
        base_name: str,
        lang_code: str,
        generate_previews: bool,
    ) -> Dict[str, Any]:
        """Generate JSON, HTML, 2-page PDF, 1-page PDF, and DOCX outputs for one language."""
        import re

        def _parse_sort_key(date_str: str, is_current: bool = False) -> tuple:
            txt = (date_str or "").strip().lower()
            if is_current or any(k in txt for k in ("present", "current", "now", "حتى الآن", "حتي الان", "الآن", "الان", "مستمر")):
                return (9999, 12)
            years = [int(y) for y in re.findall(r"(19\d{2}|20\d{2})", txt)]
            yr = max(years) if years else 0
            months = {
                "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
                "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
                "يناير": 1, "فبراير": 2, "مارس": 3, "أبريل": 4, "ابريل": 4,
                "مايو": 5, "يونيو": 6, "يوليو": 7, "أغسطس": 8, "اغسطس": 8,
                "سبتمبر": 9, "أكتوبر": 10, "اكتوبر": 10, "نوفمبر": 11, "ديسمبر": 12,
            }
            mo = 0
            for name, num in months.items():
                if name in txt:
                    mo = num
                    break
            return (yr, mo)

        li = (cv_data.personal_info.linkedin_url or "").strip()
        if li:
            li_clean = re.sub(r"^https?://(www\.)?", "", li, flags=re.I).rstrip("/")
            if li_clean.lower() in ("linkedin.com", "linkedin.com/in", "linkedin.com/pub") or (
                "linkedin.com/in/" in li_clean.lower() and len(li_clean.split("/in/", 1)[1].strip("/ ")) < 2
            ):
                cv_data.personal_info.linkedin_url = None
        if cv_data.work_experience and len(cv_data.work_experience) > 1:
            cv_data.work_experience.sort(
                key=lambda e: (
                    _parse_sort_key(e.end_date, bool(e.is_current)),
                    _parse_sort_key(e.start_date, False),
                ),
                reverse=True,
            )
        if cv_data.education and len(cv_data.education) > 1:
            cv_data.education.sort(
                key=lambda ed: _parse_sort_key(ed.graduation_date, False),
                reverse=True,
            )

        json_path = os.path.join(output_dir, f"{base_name}_{lang_code}.json")
        with open(json_path, "w", encoding="utf-8") as f:
            f.write(cv_data.model_dump_json(indent=2))

        html_path = os.path.join(output_dir, f"{base_name}_{lang_code}.html")
        self.renderer.render_to_file(cv_data, html_path, language=lang_code)

        pdf_path = os.path.join(output_dir, f"{base_name}_{lang_code}.pdf")
        pdf_result = PDFBuilder.html_to_pdf(html_path, pdf_path, generate_previews=generate_previews)

        html_1page_path = os.path.join(output_dir, f"{base_name}_{lang_code}_1page.html")
        self.renderer.render_to_file(cv_data, html_1page_path, language=lang_code, layout="1page")
        pdf_1page_path = os.path.join(output_dir, f"{base_name}_{lang_code}_1page.pdf")
        pdf_1page_result = PDFBuilder.html_to_pdf(html_1page_path, pdf_1page_path, generate_previews=False, strict_single_page=True)

        docx_path = os.path.join(output_dir, f"{base_name}_{lang_code}.docx")
        DocxBuilder.build_docx(cv_data, docx_path, language=lang_code)
        print(f"      Successfully created DOCX: {docx_path}")

        return {
            "json_path": json_path,
            "html_path": html_path,
            "pdf_path": pdf_result["pdf_path"],
            "pdf_1page_path": pdf_1page_result["pdf_path"],
            "html_1page_path": html_1page_path,
            "docx_path": docx_path,
            "page_count": pdf_result["page_count"],
            "is_balanced_2_page": pdf_result["is_balanced_2_page"],
            "previews": pdf_result["preview_images"],
            "candidate_name": cv_data.personal_info.full_name,
            "target_title": cv_data.personal_info.target_title,
        }
