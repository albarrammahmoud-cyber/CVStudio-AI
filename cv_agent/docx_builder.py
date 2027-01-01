# -*- coding: utf-8 -*-
"""
Executive ATS Word Document (.docx) Builder
Generates professionally formatted, ATS-compliant Microsoft Word documents
matching the executive PDF visual hierarchy for both English (LTR) and Arabic (RTL).
"""

import os
from typing import List, Tuple
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn

from cv_agent.models import CVData


def _set_cell_margins(cell, top=30, bottom=30, left=80, right=80):
    """Set inner cell padding in twips (1/20th of a point)."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("w:top", top), ("w:bottom", bottom), ("w:left", left), ("w:right", right)]:
        node = OxmlElement(m)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borderless(table, is_ar: bool = False, col_widths_inches: List[float] | None = None):
    """Remove all table borders, force full fixed width via OOXML tblW/tblGrid, and set RTL direction."""
    tblPr = table._tbl.tblPr
    for tag in ("w:tblW", "w:tblBorders", "w:tblLayout", "w:bidiVisual"):
        old = tblPr.find(qn(tag))
        if old is not None:
            tblPr.remove(old)

    if col_widths_inches:
        total_dxa = sum(int(round(w * 1440)) for w in col_widths_inches)
        tblPr.append(parse_xml(
            f'<w:tblW xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            f'w:w="{total_dxa}" w:type="dxa"/>'
        ))
    else:
        tblPr.append(parse_xml(
            '<w:tblW xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            'w:w="5000" w:type="pct"/>'
        ))

    tblPr.append(parse_xml(
        '<w:tblLayout xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:type="fixed"/>'
    ))

    borders = parse_xml(
        '<w:tblBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        "</w:tblBorders>"
    )
    tblPr.append(borders)
    if is_ar:
        bidi = OxmlElement("w:bidiVisual")
        tblPr.append(bidi)

    if col_widths_inches:
        old_grid = table._tbl.find(qn("w:tblGrid"))
        if old_grid is not None:
            table._tbl.remove(old_grid)
        tblGrid = OxmlElement("w:tblGrid")
        for w in col_widths_inches:
            gc = OxmlElement("w:gridCol")
            gc.set(qn("w:w"), str(int(round(w * 1440))))
            tblGrid.append(gc)
        table._tbl.insert(1, tblGrid)
        for row in table.rows:
            for i, w in enumerate(col_widths_inches):
                if i < len(row.cells):
                    tcPr = row.cells[i]._tc.get_or_add_tcPr()
                    old_tcW = tcPr.find(qn("w:tcW"))
                    if old_tcW is not None:
                        tcPr.remove(old_tcW)
                    tcW = OxmlElement("w:tcW")
                    tcW.set(qn("w:w"), str(int(round(w * 1440))))
                    tcW.set(qn("w:type"), "dxa")
                    tcPr.insert(0, tcW)


def _set_cell_shading(cell, hex_color: str):
    """Apply subtle background shading to a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(
        f'<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        f'w:val="clear" w:color="auto" w:fill="{hex_color}"/>'
    )
    tcPr.append(shd)


def _set_rtl_paragraph(paragraph, visual_align: str = "start"):
    """
    Force true right-to-left layout for Arabic paragraphs in Word 2013-365 / Google Docs / LibreOffice.
    In OOXML with <w:bidi w:val="1"/>:
      - w:jc="start"  -> Visual RIGHT (Arabic start edge)
      - w:jc="end"    -> Visual LEFT  (Arabic end edge)
      - w:jc="center" -> Visual CENTER
    """
    pPr = paragraph._p.get_or_add_pPr()
    old_bidi = pPr.find(qn("w:bidi"))
    if old_bidi is not None:
        pPr.remove(old_bidi)
    bidi = OxmlElement("w:bidi")
    bidi.set(qn("w:val"), "1")
    pPr.append(bidi)

    old_jc = pPr.find(qn("w:jc"))
    if old_jc is not None:
        pPr.remove(old_jc)
    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), visual_align)
    pPr.append(jc)


set_rtl_paragraph = _set_rtl_paragraph


def _apply_run_font(run, font_name: str, is_ar: bool):
    """Ensure Word uses the target font for both Latin and Complex Script (Arabic)."""
    run.font.name = font_name
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), font_name)
    rFonts.set(qn("w:hAnsi"), font_name)
    rFonts.set(qn("w:cs"), font_name)
    if is_ar:
        rtl = OxmlElement("w:rtl")
        rtl.set(qn("w:val"), "1")
        rPr.append(rtl)


class DocxResumeBuilder:
    NAVY = RGBColor(15, 41, 66)        # #0f2942
    INK = RGBColor(15, 23, 42)         # #0f172a
    SLATE = RGBColor(71, 85, 105)      # #475569
    MUTED = RGBColor(100, 116, 139)    # #64748b
    DARK = RGBColor(51, 65, 85)        # #334155
    BLUE = RGBColor(30, 64, 175)       # #1e40af
    ACCENT = RGBColor(37, 99, 235)     # #2563eb

    @staticmethod
    def _estimate_page_units(cv_data: CVData, is_ar: bool) -> float:
        """
        Estimate vertical height in A4 page units (~1.0 = full single page)
        to detect slight overflow (1.00 - 1.35) and auto-compact onto 1 crisp page.
        """
        units = 0.14  # Header block (name + title + contact + divider)
        chars_per_line = 92 if is_ar else 108

        def _lines(txt: str, cpl: float = chars_per_line) -> int:
            if not txt:
                return 0
            return max(1, int((len(txt.strip()) + cpl - 1) // cpl))

        # Usable A4 height at normal spacing ≈ 60 lines (~0.0167 per line)
        lh = 0.0165
        if cv_data.summary:
            units += 0.045 + _lines(cv_data.summary) * lh
        if cv_data.competencies:
            rows = (len(cv_data.competencies) + 1) // 2
            units += 0.045 + rows * 0.042
        if cv_data.work_experience:
            units += 0.045
            for exp in cv_data.work_experience:
                units += 0.055
                for ach in exp.achievements:
                    units += _lines(ach, chars_per_line - 6) * lh + 0.005
                if exp.tools_used:
                    units += 0.025
        if cv_data.projects:
            units += 0.045
            for proj in cv_data.projects:
                units += 0.042
                for b in proj.bullets:
                    units += _lines(b, chars_per_line - 6) * lh + 0.005
        if cv_data.education:
            units += 0.045 + len(cv_data.education) * 0.052
        if cv_data.certifications:
            units += 0.045 + len(cv_data.certifications) * 0.026
        if getattr(cv_data, "executive_highlights", None):
            units += 0.055
            for hl in cv_data.executive_highlights:
                units += _lines(f"{hl.title}: {hl.description}", chars_per_line - 8) * lh + 0.008
        if cv_data.languages:
            units += 0.058
        return units

    @classmethod
    def build_docx(
        cls,
        cv_data: CVData,
        output_docx_path: str,
        language: str = "en",
        compact: bool | None = None,
    ) -> str:
        """
        Build an executive ATS resume in .docx format mirroring the PDF visual design.
        language: 'en' for English (LTR), 'ar' for Arabic (RTL)
        compact: None = auto-detect slight overflow (>0.96 and <=1.35 pages) and fit onto 1 page.
        """
        os.makedirs(os.path.dirname(os.path.abspath(output_docx_path)), exist_ok=True)
        is_ar = language.lower() in ["ar", "arabic"]

        if compact is None:
            est_pages = cls._estimate_page_units(cv_data, is_ar)
            compact = 0.96 < est_pages <= 1.38
            if compact:
                print(
                    f"[DocxBuilder] Smart Auto-Fit ({language}): est={est_pages:.2f} pages "
                    f"-> applying compact 1-page profile."
                )

        # Compact vs Standard typography & spacing tokens
        m_v = Inches(0.32 if compact else 0.45)
        m_h = Inches(0.46 if compact else 0.55)
        col_total = 7.35 if compact else 7.17
        sz_name = Pt(17.5 if compact else 20)
        sz_title = Pt(9.8 if compact else 10.5)
        sz_contact = Pt(8.0 if compact else 8.5)
        sz_sum = Pt(8.5 if compact else 9.2)
        sz_head = Pt(9.6 if compact else 10.5)
        sz_body = Pt(8.2 if compact else 8.8)
        sz_sub_hdr = Pt(9.0 if compact else 9.8)
        ls_body = 1.07 if compact else 1.15
        ls_sum = 1.12 if compact else 1.22
        sp_head_before = Pt(4.5 if compact else 8)
        sp_head_after = Pt(1.5 if compact else 3)
        sp_bullet_after = Pt(1 if compact else 2)
        pad_cell_top = 14 if compact else 25
        pad_cell_bot = 16 if compact else 35
        pad_hdr_top = 20 if compact else 40
        pad_hdr_bot = 10 if compact else 25

        doc = Document()

        # Upgrade OOXML compatibility mode to 15 (Word 2013+) so [Compatibility Mode] & RTL flipping disappear
        settings = doc.settings.element
        compat = settings.find(qn("w:compat"))
        if compat is None:
            compat = OxmlElement("w:compat")
            settings.append(compat)
        for old_cs in list(compat.findall(qn("w:compatSetting"))):
            if old_cs.get(qn("w:name")) == "compatibilityMode":
                compat.remove(old_cs)
        compat_setting = OxmlElement("w:compatSetting")
        compat_setting.set(qn("w:name"), "compatibilityMode")
        compat_setting.set(qn("w:uri"), "http://schemas.microsoft.com/office/word")
        compat_setting.set(qn("w:val"), "15")
        compat.append(compat_setting)

        # A4 page setup
        for section in doc.sections:
            section.top_margin = m_v
            section.bottom_margin = m_v
            section.left_margin = m_h
            section.right_margin = m_h
            section.page_width = Inches(8.27)
            section.page_height = Inches(11.69)

        font_name = "Cairo" if is_ar else "Calibri"

        # ----------------------------------------------------------------------
        # 1. EXECUTIVE CENTERED HEADER (matches PDF header & 2pt navy divider)
        # ----------------------------------------------------------------------
        p_name = doc.add_paragraph()
        p_name.paragraph_format.space_before = Pt(0)
        p_name.paragraph_format.space_after = Pt(1 if compact else 2)
        p_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if is_ar:
            set_rtl_paragraph(p_name, "center")

        display_name = cv_data.personal_info.full_name if is_ar else cv_data.personal_info.full_name.upper()
        run_name = p_name.add_run(display_name)
        _apply_run_font(run_name, font_name, is_ar)
        run_name.font.size = sz_name
        run_name.font.bold = True
        run_name.font.color.rgb = cls.INK

        p_title = doc.add_paragraph()
        p_title.paragraph_format.space_before = Pt(0)
        p_title.paragraph_format.space_after = Pt(2 if compact else 4)
        p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if is_ar:
            set_rtl_paragraph(p_title, "center")

        run_title = p_title.add_run(cv_data.personal_info.target_title)
        _apply_run_font(run_title, font_name, is_ar)
        run_title.font.size = sz_title
        run_title.font.bold = True
        run_title.font.color.rgb = cls.BLUE

        # Contact bar centered with bottom navy border (clean text separators — zero emoji □ boxes in Word!)
        contact_parts: List[str] = []
        if cv_data.personal_info.location:
            contact_parts.append(cv_data.personal_info.location)
        if cv_data.personal_info.phone_numbers:
            contact_parts.append(" / ".join(cv_data.personal_info.phone_numbers))
        if cv_data.personal_info.email:
            contact_parts.append(cv_data.personal_info.email)
        if cv_data.personal_info.linkedin_url:
            clean_li = cv_data.personal_info.linkedin_url.replace("https://www.", "").replace("https://", "")
            contact_parts.append(clean_li)
        if cv_data.personal_info.github_url:
            clean_gh = cv_data.personal_info.github_url.replace("https://www.", "").replace("https://", "")
            contact_parts.append(clean_gh)
        if cv_data.personal_info.portfolio_url:
            clean_pt = cv_data.personal_info.portfolio_url.replace("https://www.", "").replace("https://", "")
            contact_parts.append(clean_pt)

        p_contact = doc.add_paragraph()
        p_contact.paragraph_format.space_before = Pt(0)
        p_contact.paragraph_format.space_after = Pt(4 if compact else 8)
        p_contact.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if is_ar:
            set_rtl_paragraph(p_contact, "center")

        run_contact = p_contact.add_run("   •   ".join(contact_parts))
        _apply_run_font(run_contact, font_name, is_ar)
        run_contact.font.size = sz_contact
        run_contact.font.color.rgb = cls.SLATE

        # Crisp 2pt navy bottom border under header
        pPr_hdr = p_contact._p.get_or_add_pPr()
        pPr_hdr.append(parse_xml(
            '<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:bottom w:val="single" w:sz="16" w:space="4" w:color="0F2942"/>'
            "</w:pBdr>"
        ))

        # ----------------------------------------------------------------------
        # 2. EXECUTIVE SUMMARY
        # ----------------------------------------------------------------------
        if cv_data.summary:
            cls._add_section_heading(
                doc,
                "الملخص المهني والتنفيذي" if is_ar else "EXECUTIVE SUMMARY",
                font_name,
                is_ar,
                space_before=sp_head_before,
                space_after=sp_head_after,
                font_size=sz_head,
            )
            p_summary = doc.add_paragraph()
            p_summary.paragraph_format.space_before = Pt(1 if compact else 2)
            p_summary.paragraph_format.space_after = Pt(3 if compact else 6)
            p_summary.paragraph_format.line_spacing = ls_sum
            p_summary.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.JUSTIFY
            if is_ar:
                set_rtl_paragraph(p_summary)

            run_sum = p_summary.add_run(cv_data.summary)
            _apply_run_font(run_sum, font_name, is_ar)
            run_sum.font.size = sz_sum
            run_sum.font.color.rgb = cls.DARK

        # ----------------------------------------------------------------------
        # 3. CORE COMPETENCIES (2-Column Executive Grid)
        # ----------------------------------------------------------------------
        if cv_data.competencies:
            cls._add_section_heading(
                doc,
                "الكفاءات الأساسية والخبرات التقنية" if is_ar else "CORE COMPETENCIES & TECHNICAL PROFICIENCY",
                font_name,
                is_ar,
                space_before=sp_head_before,
                space_after=sp_head_after,
                font_size=sz_head,
            )
            comps = cv_data.competencies
            rows_needed = (len(comps) + 1) // 2
            tbl = doc.add_table(rows=rows_needed, cols=2)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.autofit = False
            _set_table_borderless(tbl, is_ar=is_ar, col_widths_inches=[col_total / 2.0, col_total / 2.0])

            for r_idx in range(rows_needed):
                row = tbl.rows[r_idx]
                for c_idx in range(2):
                    cell = row.cells[c_idx]
                    cell.width = Inches(col_total / 2.0)
                    _set_cell_margins(cell, top=pad_cell_top, bottom=pad_cell_bot, left=60, right=60)
                    item_idx = r_idx * 2 + c_idx
                    p_cell = cell.paragraphs[0]
                    p_cell.paragraph_format.space_before = Pt(0)
                    p_cell.paragraph_format.space_after = Pt(0 if compact else 1)
                    p_cell.paragraph_format.line_spacing = ls_body
                    p_cell.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
                    if is_ar:
                        set_rtl_paragraph(p_cell)

                    if item_idx < len(comps):
                        comp = comps[item_idx]
                        r_cat = p_cell.add_run(f"{comp.category_name}: ")
                        _apply_run_font(r_cat, font_name, is_ar)
                        r_cat.font.bold = True
                        r_cat.font.size = sz_body
                        r_cat.font.color.rgb = cls.INK

                        sep = "، " if is_ar else ", "
                        r_sk = p_cell.add_run(sep.join(comp.skills))
                        _apply_run_font(r_sk, font_name, is_ar)
                        r_sk.font.size = sz_body
                        r_sk.font.color.rgb = cls.DARK

        # ----------------------------------------------------------------------
        # 4. PROFESSIONAL WORK EXPERIENCE (2-Column Role/Date + Company/Loc)
        # ----------------------------------------------------------------------
        if cv_data.work_experience:
            cls._add_section_heading(
                doc,
                "الخبرات المهنية" if is_ar else "PROFESSIONAL EXPERIENCE",
                font_name,
                is_ar,
                space_before=sp_head_before,
                space_after=sp_head_after,
                font_size=sz_head,
            )
            for exp in cv_data.work_experience:
                cls._add_two_col_header(
                    doc=doc,
                    left_top=exp.job_title,
                    right_top=f"{exp.start_date} – {exp.end_date}",
                    left_bottom=exp.company_name,
                    right_bottom=exp.location or "",
                    font_name=font_name,
                    is_ar=is_ar,
                    top_size=sz_sub_hdr,
                    body_size=sz_body,
                    pad_top=pad_hdr_top,
                    pad_bot=pad_hdr_bot,
                    total_width=col_total,
                )

                for ach in exp.achievements:
                    cls._add_bullet(doc, ach, font_name, is_ar, font_size=sz_body, line_spacing=ls_body, space_after=sp_bullet_after)

                if exp.tools_used:
                    p_tools = doc.add_paragraph()
                    p_tools.paragraph_format.space_before = Pt(0.5 if compact else 1)
                    p_tools.paragraph_format.space_after = Pt(2.5 if compact else 5)
                    p_tools.paragraph_format.left_indent = Inches(0.18) if not is_ar else Inches(0)
                    p_tools.paragraph_format.right_indent = Inches(0.18) if is_ar else Inches(0)
                    p_tools.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
                    if is_ar:
                        set_rtl_paragraph(p_tools)

                    r_tl_lbl = p_tools.add_run("الأنظمة والأدوات المستخدمة: " if is_ar else "Environment & Tools: ")
                    _apply_run_font(r_tl_lbl, font_name, is_ar)
                    r_tl_lbl.font.bold = True
                    r_tl_lbl.font.size = Pt(7.9 if compact else 8.4)
                    r_tl_lbl.font.color.rgb = cls.INK

                    r_tl_val = p_tools.add_run(exp.tools_used)
                    _apply_run_font(r_tl_val, font_name, is_ar)
                    r_tl_val.font.size = Pt(7.9 if compact else 8.4)
                    r_tl_val.font.color.rgb = cls.SLATE

        # ----------------------------------------------------------------------
        # 5. KEY STRATEGIC PROJECTS
        # ----------------------------------------------------------------------
        if cv_data.projects:
            cls._add_section_heading(
                doc,
                "المشاريع التقنية والرقمية الرائدة" if is_ar else "STRATEGIC PROJECTS & INITIATIVES",
                font_name,
                is_ar,
                space_before=sp_head_before,
                space_after=sp_head_after,
                font_size=sz_head,
            )
            for proj in cv_data.projects:
                cls._add_two_col_header(
                    doc=doc,
                    left_top=proj.project_name,
                    right_top=proj.role or "",
                    left_bottom="",
                    right_bottom="",
                    font_name=font_name,
                    is_ar=is_ar,
                    top_size=sz_sub_hdr,
                    body_size=sz_body,
                    pad_top=pad_hdr_top,
                    pad_bot=pad_hdr_bot,
                    total_width=col_total,
                )
                for b in proj.bullets:
                    cls._add_bullet(doc, b, font_name, is_ar, font_size=sz_body, line_spacing=ls_body, space_after=sp_bullet_after)

        # ----------------------------------------------------------------------
        # 6. EDUCATION & ACADEMIC CREDENTIALS
        # ----------------------------------------------------------------------
        if cv_data.education:
            cls._add_section_heading(
                doc,
                "المؤهلات الأكاديمية" if is_ar else "EDUCATION & ACADEMIC QUALIFICATIONS",
                font_name,
                is_ar,
                space_before=sp_head_before,
                space_after=sp_head_after,
                font_size=sz_head,
            )
            for edu in cv_data.education:
                inst_line = edu.institution
                if edu.honors_or_grade:
                    inst_line += f" — {edu.honors_or_grade}"
                cls._add_two_col_header(
                    doc=doc,
                    left_top=f"{edu.degree} — {edu.field_of_study}".strip(" —"),
                    right_top=edu.graduation_date or "",
                    left_bottom=inst_line,
                    right_bottom="",
                    font_name=font_name,
                    is_ar=is_ar,
                    bottom_bold=False,
                    top_size=sz_sub_hdr,
                    body_size=sz_body,
                    pad_top=pad_hdr_top,
                    pad_bot=pad_hdr_bot,
                    total_width=col_total,
                )

        # ----------------------------------------------------------------------
        # 7. CERTIFICATIONS
        # ----------------------------------------------------------------------
        if cv_data.certifications:
            cls._add_section_heading(
                doc,
                "الشهادات المهنية والدورات المعتمدة" if is_ar else "PROFESSIONAL CERTIFICATIONS & LICENSES",
                font_name,
                is_ar,
                space_before=sp_head_before,
                space_after=sp_head_after,
                font_size=sz_head,
            )
            for cert in cv_data.certifications:
                cls._add_bullet(
                    doc,
                    f"{cert.name} — {cert.issuing_organization} ({cert.year})",
                    font_name,
                    is_ar,
                    bold_prefix=cert.name,
                    font_size=sz_body,
                    line_spacing=ls_body,
                    space_after=sp_bullet_after,
                )

        # ----------------------------------------------------------------------
        # 8. EXECUTIVE HIGHLIGHTS (when present)
        # ----------------------------------------------------------------------
        if getattr(cv_data, "executive_highlights", None):
            cls._add_section_heading(
                doc,
                "القيم التنفيذية وأبرز الإنجازات" if is_ar else "EXECUTIVE VALUE PROPOSITIONS",
                font_name,
                is_ar,
                space_before=sp_head_before,
                space_after=sp_head_after,
                font_size=sz_head,
            )
            box = doc.add_table(rows=1, cols=1)
            box.alignment = WD_TABLE_ALIGNMENT.CENTER
            box.autofit = False
            _set_table_borderless(box, is_ar=is_ar, col_widths_inches=[col_total])
            cell = box.rows[0].cells[0]
            cell.width = Inches(col_total)
            _set_cell_margins(cell, top=32 if compact else 60, bottom=32 if compact else 60, left=90, right=90)
            _set_cell_shading(cell, "F8FAFC")

            for idx, hl in enumerate(cv_data.executive_highlights):
                p_hl = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
                p_hl.paragraph_format.space_before = Pt(0.5 if compact else 1)
                p_hl.paragraph_format.space_after = Pt(1 if compact else 2)
                p_hl.paragraph_format.line_spacing = ls_body
                p_hl.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
                if is_ar:
                    set_rtl_paragraph(p_hl)

                r_t = p_hl.add_run(f"◆  {hl.title}: ")
                _apply_run_font(r_t, font_name, is_ar)
                r_t.font.bold = True
                r_t.font.size = sz_body
                r_t.font.color.rgb = cls.NAVY

                r_d = p_hl.add_run(hl.description)
                _apply_run_font(r_d, font_name, is_ar)
                r_d.font.size = sz_body
                r_d.font.color.rgb = cls.DARK

        # ----------------------------------------------------------------------
        # 9. LANGUAGES
        # ----------------------------------------------------------------------
        if cv_data.languages:
            cls._add_section_heading(
                doc,
                "اللغات ومستوى الإتقان" if is_ar else "LANGUAGES & FLUENCY",
                font_name,
                is_ar,
                space_before=sp_head_before,
                space_after=sp_head_after,
                font_size=sz_head,
            )
            p_lang = doc.add_paragraph()
            p_lang.paragraph_format.space_before = Pt(1 if compact else 2)
            p_lang.paragraph_format.space_after = Pt(1 if compact else 4)
            p_lang.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
            if is_ar:
                set_rtl_paragraph(p_lang)

            for idx, l in enumerate(cv_data.languages):
                if idx > 0:
                    r_sep = p_lang.add_run("   •   ")
                    _apply_run_font(r_sep, font_name, is_ar)
                    r_sep.font.size = sz_body
                    r_sep.font.color.rgb = cls.MUTED
                r_ln = p_lang.add_run(f"{l.language}: ")
                _apply_run_font(r_ln, font_name, is_ar)
                r_ln.font.bold = True
                r_ln.font.size = sz_body
                r_ln.font.color.rgb = cls.INK

                r_lp = p_lang.add_run(l.proficiency)
                _apply_run_font(r_lp, font_name, is_ar)
                r_lp.font.size = sz_body
                r_lp.font.color.rgb = cls.DARK

        doc.save(output_docx_path)
        return output_docx_path

    @classmethod
    def _add_section_heading(
        cls,
        doc: Document,
        title: str,
        font_name: str,
        is_ar: bool,
        space_before=Pt(8),
        space_after=Pt(3),
        font_size=Pt(10.5),
    ):
        """Add an executive ATS section heading with subtle divider line."""
        p = doc.add_paragraph()
        p.paragraph_format.space_before = space_before
        p.paragraph_format.space_after = space_after
        p.paragraph_format.keep_with_next = True
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
        if is_ar:
            set_rtl_paragraph(p)

        run = p.add_run(title)
        _apply_run_font(run, font_name, is_ar)
        run.font.size = font_size
        run.font.bold = True
        run.font.color.rgb = cls.NAVY

        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(
            '<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:bottom w:val="single" w:sz="10" w:space="2" w:color="CBD5E1"/>'
            "</w:pBdr>"
        )
        pPr.append(pBdr)

    @classmethod
    def _add_two_col_header(
        cls,
        doc: Document,
        left_top: str,
        right_top: str,
        left_bottom: str,
        right_bottom: str,
        font_name: str,
        is_ar: bool,
        bottom_bold: bool = True,
        top_size=Pt(9.8),
        body_size=Pt(8.8),
        pad_top: int = 40,
        pad_bot: int = 25,
        total_width: float = 7.17,
    ):
        """Render a clean 2-column executive header row (Role/Date + Company/Location)."""
        has_bottom = bool(left_bottom or right_bottom)
        tbl = doc.add_table(rows=2 if has_bottom else 1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        _set_table_borderless(tbl, is_ar=is_ar, col_widths_inches=[total_width - 2.00, 2.00])

        # Top row: Primary Title + Dates/Role
        c0 = tbl.rows[0].cells[0]
        c1 = tbl.rows[0].cells[1]
        c0.width = Inches(total_width - 2.00)
        c1.width = Inches(2.00)
        _set_cell_margins(c0, top=pad_top, bottom=4, left=0, right=0)
        _set_cell_margins(c1, top=pad_top, bottom=4, left=0, right=0)

        p0 = c0.paragraphs[0]
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(0)
        p0.paragraph_format.keep_with_next = True
        p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
        if is_ar:
            set_rtl_paragraph(p0)
        r0 = p0.add_run(left_top)
        _apply_run_font(r0, font_name, is_ar)
        r0.font.bold = True
        r0.font.size = top_size
        r0.font.color.rgb = cls.INK

        p1 = c1.paragraphs[0]
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(0)
        p1.paragraph_format.keep_with_next = True
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT if is_ar else WD_ALIGN_PARAGRAPH.RIGHT
        if is_ar:
            set_rtl_paragraph(p1, "end")
        r1 = p1.add_run(right_top)
        _apply_run_font(r1, font_name, is_ar)
        r1.font.bold = True
        r1.font.size = body_size
        r1.font.color.rgb = cls.BLUE

        if has_bottom:
            b0 = tbl.rows[1].cells[0]
            b1 = tbl.rows[1].cells[1]
            b0.width = Inches(total_width - 2.00)
            b1.width = Inches(2.00)
            _set_cell_margins(b0, top=0, bottom=pad_bot, left=0, right=0)
            _set_cell_margins(b1, top=0, bottom=pad_bot, left=0, right=0)

            pb0 = b0.paragraphs[0]
            pb0.paragraph_format.space_before = Pt(0)
            pb0.paragraph_format.space_after = Pt(0)
            pb0.paragraph_format.keep_with_next = True
            pb0.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.LEFT
            if is_ar:
                set_rtl_paragraph(pb0)
            rb0 = pb0.add_run(left_bottom)
            _apply_run_font(rb0, font_name, is_ar)
            rb0.font.bold = bottom_bold
            rb0.font.size = body_size
            rb0.font.color.rgb = cls.SLATE

            pb1 = b1.paragraphs[0]
            pb1.paragraph_format.space_before = Pt(0)
            pb1.paragraph_format.space_after = Pt(0)
            pb1.paragraph_format.keep_with_next = True
            pb1.alignment = WD_ALIGN_PARAGRAPH.LEFT if is_ar else WD_ALIGN_PARAGRAPH.RIGHT
            if is_ar:
                set_rtl_paragraph(pb1, "end")
            rb1 = pb1.add_run(right_bottom)
            _apply_run_font(rb1, font_name, is_ar)
            rb1.font.size = body_size
            rb1.font.color.rgb = cls.MUTED

    @classmethod
    def _add_bullet(
        cls,
        doc: Document,
        text: str,
        font_name: str,
        is_ar: bool,
        bold_prefix: str = "",
        font_size=Pt(8.8),
        line_spacing: float = 1.15,
        space_after=Pt(2),
    ):
        """Render a crisp square-bullet line matching the executive PDF style."""
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0.5)
        p.paragraph_format.space_after = space_after
        p.paragraph_format.line_spacing = line_spacing
        p.paragraph_format.left_indent = Inches(0.18) if not is_ar else Inches(0)
        p.paragraph_format.right_indent = Inches(0.18) if is_ar else Inches(0)
        p.paragraph_format.first_line_indent = Inches(-0.14)
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if is_ar else WD_ALIGN_PARAGRAPH.JUSTIFY
        if is_ar:
            set_rtl_paragraph(p)

        r_sym = p.add_run("▪  ")
        _apply_run_font(r_sym, font_name, is_ar)
        r_sym.font.size = font_size
        r_sym.font.color.rgb = cls.ACCENT

        if bold_prefix and text.startswith(bold_prefix):
            rest = text[len(bold_prefix):]
            r_pre = p.add_run(bold_prefix)
            _apply_run_font(r_pre, font_name, is_ar)
            r_pre.font.bold = True
            r_pre.font.size = font_size
            r_pre.font.color.rgb = cls.INK

            r_rest = p.add_run(rest)
            _apply_run_font(r_rest, font_name, is_ar)
            r_rest.font.size = font_size
            r_rest.font.color.rgb = cls.DARK
        else:
            r_txt = p.add_run(text)
            _apply_run_font(r_txt, font_name, is_ar)
            r_txt.font.size = font_size
            r_txt.font.color.rgb = cls.DARK


# Convenient alias
DocxBuilder = DocxResumeBuilder
