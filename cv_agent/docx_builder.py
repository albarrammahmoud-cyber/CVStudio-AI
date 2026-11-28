# -*- coding: utf-8 -*-
"""
Executive ATS Word Document (.docx) Builder
Generates professionally formatted, ATS-compliant Microsoft Word documents
for both English (LTR) and Arabic (RTL) resumes.
"""

import os
from typing import Optional
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

from cv_agent.models import CVData


def set_cell_margins(cell, top=50, bottom=50, left=100, right=100):
    """Set inner cell padding in twips (1/20th of a point)"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_rtl_paragraph(paragraph):
    """Force right-to-left layout for Arabic paragraphs in Word"""
    pPr = paragraph._p.get_or_add_pPr()
    bidi = OxmlElement('w:bidi')
    bidi.set(qn('w:val'), '1')
    pPr.append(bidi)


class DocxResumeBuilder:
    NAVY = RGBColor(15, 41, 66)        # #0f2942
    SLATE = RGBColor(71, 85, 105)      # #475569
    DARK = RGBColor(17, 24, 39)        # #111827
    BLUE = RGBColor(37, 99, 235)       # #2563eb

    @classmethod
    def build_docx(cls, cv_data: CVData, output_docx_path: str, language: str = "en") -> str:
        """
        Build an executive ATS resume in .docx format.
        language: 'en' for English (LTR), 'ar' for Arabic (RTL)
        """
        os.makedirs(os.path.dirname(os.path.abspath(output_docx_path)), exist_ok=True)
        is_ar = language.lower() in ["ar", "arabic"]

        doc = Document()

        # Set tight professional margins (0.55 in = ~14mm)
        for section in doc.sections:
            section.top_margin = Inches(0.55)
            section.bottom_margin = Inches(0.55)
            section.left_margin = Inches(0.6)
            section.right_margin = Inches(0.6)
            section.page_width = Inches(8.27)   # A4 Width
            section.page_height = Inches(11.69) # A4 Height

        font_name = "Arial" if is_ar else "Calibri"

        # ----------------------------------------------------------------------
        # 1. HEADER (Candidate Name & Target Title)
        # ----------------------------------------------------------------------
        p_name = doc.add_paragraph()
        p_name.paragraph_format.space_before = Pt(0)
        p_name.paragraph_format.space_after = Pt(2)
        p_name.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
        if is_ar:
            set_rtl_paragraph(p_name)

        run_name = p_name.add_run(cv_data.personal_info.full_name.upper() if not is_ar else cv_data.personal_info.full_name)
        run_name.font.name = font_name
        run_name.font.size = Pt(20)
        run_name.font.bold = True
        run_name.font.color.rgb = cls.NAVY

        # Target Headline
        p_title = doc.add_paragraph()
        p_title.paragraph_format.space_before = Pt(0)
        p_title.paragraph_format.space_after = Pt(4)
        p_title.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
        if is_ar:
            set_rtl_paragraph(p_title)

        run_title = p_title.add_run(cv_data.personal_info.target_title)
        run_title.font.name = font_name
        run_title.font.size = Pt(11)
        run_title.font.bold = True
        run_title.font.color.rgb = cls.BLUE

        # Contacts line
        contact_parts = []
        if cv_data.personal_info.location:
            contact_parts.append(cv_data.personal_info.location)
        if cv_data.personal_info.phone_numbers:
            contact_parts.append(" / ".join(cv_data.personal_info.phone_numbers))
        if cv_data.personal_info.email:
            contact_parts.append(cv_data.personal_info.email)
        if cv_data.personal_info.linkedin_url:
            contact_parts.append(cv_data.personal_info.linkedin_url.replace("https://www.", "").replace("https://", ""))
        if cv_data.personal_info.github_url:
            contact_parts.append(cv_data.personal_info.github_url.replace("https://www.", "").replace("https://", ""))

        p_contact = doc.add_paragraph()
        p_contact.paragraph_format.space_before = Pt(0)
        p_contact.paragraph_format.space_after = Pt(10)
        p_contact.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
        if is_ar:
            set_rtl_paragraph(p_contact)

        run_contact = p_contact.add_run("  •  ".join(contact_parts))
        run_contact.font.name = font_name
        run_contact.font.size = Pt(8.5)
        run_contact.font.color.rgb = cls.SLATE

        # ----------------------------------------------------------------------
        # 2. EXECUTIVE SUMMARY
        # ----------------------------------------------------------------------
        cls._add_section_heading(doc, "الموجز التنفيذي" if is_ar else "EXECUTIVE SUMMARY", font_name, is_ar)
        p_summary = doc.add_paragraph()
        p_summary.paragraph_format.space_before = Pt(3)
        p_summary.paragraph_format.space_after = Pt(8)
        p_summary.paragraph_format.line_spacing = 1.18
        p_summary.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if is_ar:
            set_rtl_paragraph(p_summary)

        run_sum = p_summary.add_run(cv_data.summary)
        run_sum.font.name = font_name
        run_sum.font.size = Pt(9.5)
        run_sum.font.color.rgb = cls.DARK

        # ----------------------------------------------------------------------
        # 3. CORE COMPETENCIES
        # ----------------------------------------------------------------------
        if cv_data.competencies:
            cls._add_section_heading(doc, "الكفاءات والخبرات الجوهرية" if is_ar else "CORE COMPETENCIES & TECHNICAL PROFICIENCY", font_name, is_ar)
            for comp in cv_data.competencies:
                p_comp = doc.add_paragraph()
                p_comp.paragraph_format.space_before = Pt(1)
                p_comp.paragraph_format.space_after = Pt(2)
                p_comp.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
                if is_ar:
                    set_rtl_paragraph(p_comp)

                r_cat = p_comp.add_run(f"•  {comp.category_name}: ")
                r_cat.font.name = font_name
                r_cat.font.bold = True
                r_cat.font.size = Pt(9)
                r_cat.font.color.rgb = cls.NAVY

                r_skills = p_comp.add_run(", ".join(comp.skills))
                r_skills.font.name = font_name
                r_skills.font.size = Pt(9)
                r_skills.font.color.rgb = cls.DARK

            # Spacer
            p_spacer = doc.add_paragraph()
            p_spacer.paragraph_format.space_after = Pt(4)

        # ----------------------------------------------------------------------
        # 4. PROFESSIONAL WORK EXPERIENCE
        # ----------------------------------------------------------------------
        if cv_data.work_experience:
            cls._add_section_heading(doc, "الخبرات المهنية وسجل الإنجازات" if is_ar else "PROFESSIONAL WORK EXPERIENCE", font_name, is_ar)
            for exp in cv_data.work_experience:
                p_exp_header = doc.add_paragraph()
                p_exp_header.paragraph_format.space_before = Pt(4)
                p_exp_header.paragraph_format.space_after = Pt(1)
                p_exp_header.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
                if is_ar:
                    set_rtl_paragraph(p_exp_header)

                r_role = p_exp_header.add_run(f"{exp.job_title} | {exp.company_name}")
                r_role.font.name = font_name
                r_role.font.bold = True
                r_role.font.size = Pt(9.5)
                r_role.font.color.rgb = cls.NAVY

                date_loc = f"  ({exp.start_date} – {exp.end_date} | {exp.location})"
                r_sub = p_exp_header.add_run(date_loc)
                r_sub.font.name = font_name
                r_sub.font.italic = True
                r_sub.font.size = Pt(8.5)
                r_sub.font.color.rgb = cls.SLATE

                # Achievements bullets
                for ach in exp.achievements:
                    p_ach = doc.add_paragraph()
                    p_ach.paragraph_format.space_before = Pt(1)
                    p_ach.paragraph_format.space_after = Pt(2)
                    p_ach.paragraph_format.left_indent = Inches(0.2) if not is_ar else Inches(0)
                    p_ach.paragraph_format.right_indent = Inches(0.2) if is_ar else Inches(0)
                    p_ach.paragraph_format.line_spacing = 1.15
                    p_ach.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    if is_ar:
                        set_rtl_paragraph(p_ach)

                    r_bullet = p_ach.add_run("▪  " + ach)
                    r_bullet.font.name = font_name
                    r_bullet.font.size = Pt(9)
                    r_bullet.font.color.rgb = cls.DARK

                if exp.tools_used:
                    p_tools = doc.add_paragraph()
                    p_tools.paragraph_format.space_before = Pt(1)
                    p_tools.paragraph_format.space_after = Pt(4)
                    p_tools.paragraph_format.left_indent = Inches(0.2) if not is_ar else Inches(0)
                    p_tools.paragraph_format.right_indent = Inches(0.2) if is_ar else Inches(0)
                    if is_ar:
                        set_rtl_paragraph(p_tools)

                    r_tl_label = p_tools.add_run("البيئة والأنظمة: " if is_ar else "Environment & Tools: ")
                    r_tl_label.font.name = font_name
                    r_tl_label.font.bold = True
                    r_tl_label.font.size = Pt(8.5)
                    r_tl_label.font.color.rgb = cls.SLATE

                    r_tl_val = p_tools.add_run(exp.tools_used)
                    r_tl_val.font.name = font_name
                    r_tl_val.font.size = Pt(8.5)
                    r_tl_val.font.color.rgb = cls.DARK

        # ----------------------------------------------------------------------
        # 5. KEY STRATEGIC PROJECTS
        # ----------------------------------------------------------------------
        if cv_data.projects:
            cls._add_section_heading(doc, "المشاريع الاستراتيجية والابتكارات" if is_ar else "STRATEGIC PROJECTS & DIGITAL INITIATIVES", font_name, is_ar)
            for proj in cv_data.projects:
                p_proj = doc.add_paragraph()
                p_proj.paragraph_format.space_before = Pt(3)
                p_proj.paragraph_format.space_after = Pt(1)
                p_proj.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
                if is_ar:
                    set_rtl_paragraph(p_proj)

                r_pname = p_proj.add_run(f"{proj.project_name} ({proj.role})")
                r_pname.font.name = font_name
                r_pname.font.bold = True
                r_pname.font.size = Pt(9.5)
                r_pname.font.color.rgb = cls.NAVY

                for b in proj.bullets:
                    p_b = doc.add_paragraph()
                    p_b.paragraph_format.space_before = Pt(1)
                    p_b.paragraph_format.space_after = Pt(2)
                    p_b.paragraph_format.left_indent = Inches(0.2) if not is_ar else Inches(0)
                    p_b.paragraph_format.right_indent = Inches(0.2) if is_ar else Inches(0)
                    if is_ar:
                        set_rtl_paragraph(p_b)
                    r_b = p_b.add_run("▪  " + b)
                    r_b.font.name = font_name
                    r_b.font.size = Pt(9)
                    r_b.font.color.rgb = cls.DARK

        # ----------------------------------------------------------------------
        # 6. EDUCATION & ACADEMIC CREDENTIALS
        # ----------------------------------------------------------------------
        if cv_data.education:
            cls._add_section_heading(doc, "المؤهلات العلمية والأكاديمية" if is_ar else "EDUCATION & ACADEMIC QUALIFICATIONS", font_name, is_ar)
            for edu in cv_data.education:
                p_edu = doc.add_paragraph()
                p_edu.paragraph_format.space_before = Pt(2)
                p_edu.paragraph_format.space_after = Pt(2)
                p_edu.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
                if is_ar:
                    set_rtl_paragraph(p_edu)

                r_deg = p_edu.add_run(f"•  {edu.degree} - {edu.field_of_study}")
                r_deg.font.name = font_name
                r_deg.font.bold = True
                r_deg.font.size = Pt(9)
                r_deg.font.color.rgb = cls.NAVY

                sub_info = f" | {edu.institution} ({edu.graduation_date})"
                if edu.honors_or_grade:
                    sub_info += f" - {edu.honors_or_grade}"
                r_sub = p_edu.add_run(sub_info)
                r_sub.font.name = font_name
                r_sub.font.size = Pt(8.5)
                r_sub.font.color.rgb = cls.SLATE

        # ----------------------------------------------------------------------
        # 7. CERTIFICATIONS & LANGUAGES (Combined Table or Sections)
        # ----------------------------------------------------------------------
        if cv_data.certifications:
            cls._add_section_heading(doc, "الشهادات والاعتمادات المهنية" if is_ar else "PROFESSIONAL CERTIFICATIONS & LICENSES", font_name, is_ar)
            for cert in cv_data.certifications:
                p_cert = doc.add_paragraph()
                p_cert.paragraph_format.space_before = Pt(1)
                p_cert.paragraph_format.space_after = Pt(2)
                p_cert.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
                if is_ar:
                    set_rtl_paragraph(p_cert)

                r_c = p_cert.add_run(f"•  {cert.name} - {cert.issuing_organization} ({cert.year})")
                r_c.font.name = font_name
                r_c.font.size = Pt(9)
                r_c.font.color.rgb = cls.DARK

        if cv_data.languages:
            cls._add_section_heading(doc, "اللغات ومستوى الإتقان" if is_ar else "LANGUAGES & FLUENCY", font_name, is_ar)
            p_lang = doc.add_paragraph()
            p_lang.paragraph_format.space_before = Pt(2)
            p_lang.paragraph_format.space_after = Pt(4)
            p_lang.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
            if is_ar:
                set_rtl_paragraph(p_lang)

            lang_strs = [f"{l.language}: {l.proficiency}" for l in cv_data.languages]
            r_l = p_lang.add_run("  •  ".join(lang_strs))
            r_l.font.name = font_name
            r_l.font.size = Pt(9)
            r_l.font.color.rgb = cls.DARK

        doc.save(output_docx_path)
        return output_docx_path

    @classmethod
    def _add_section_heading(cls, doc: Document, title: str, font_name: str, is_ar: bool):
        """Add a professional ATS section divider with underline"""
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(9)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
        if is_ar:
            set_rtl_paragraph(p)

        run = p.add_run(title)
        run.font.name = font_name
        run.font.size = Pt(10.5)
        run.font.bold = True
        run.font.color.rgb = cls.NAVY

        # Add bottom border in XML
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(r'<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                         r'<w:bottom w:val="single" w:sz="8" w:space="2" w:color="2563EB"/>'
                         r'</w:pBdr>')
        pPr.append(pBdr)


# Convenient alias
DocxBuilder = DocxResumeBuilder
