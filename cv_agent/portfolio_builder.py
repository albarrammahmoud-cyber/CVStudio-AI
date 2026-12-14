# -*- coding: utf-8 -*-
"""
AI Executive Portfolio Studio
Transforms structured CV data or raw CV text into an executive web portfolio
(hosted live URL + standalone HTML + Portfolio PDF deck) with 3 design themes.
"""

import html
import json
import os
import re
import uuid
from typing import Any, Dict, List, Optional

from cv_agent.llm_client import generate_gemini_json
from cv_agent.pdf_builder import PDFBuilder


THEMES: Dict[str, Dict[str, str]] = {
    "executive_dark": {
        "bg": "#070d1a",
        "surface": "#0f172a",
        "card": "#111c33",
        "border": "rgba(56,189,248,0.28)",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "accent": "#22d3ee",
        "accent2": "#10b981",
    },
    "minimal_light": {
        "bg": "#f8fafc",
        "surface": "#ffffff",
        "card": "#ffffff",
        "border": "#e2e8f0",
        "text": "#0f172a",
        "muted": "#475569",
        "accent": "#2563eb",
        "accent2": "#059669",
    },
    "creative_gradient": {
        "bg": "#110d24",
        "surface": "#1c1538",
        "card": "#231a46",
        "border": "rgba(192,132,252,0.32)",
        "text": "#faf5ff",
        "muted": "#c4b5fd",
        "accent": "#e879f9",
        "accent2": "#f59e0b",
    },
}


def _heuristic_portfolio_from_cv(cv_source: str, language: str) -> Dict[str, Any]:
    """Deterministic fallback when AI is unavailable."""
    is_ar = language == "ar"
    parsed: Dict[str, Any] = {}
    if cv_source.strip().startswith("{"):
        try:
            parsed = json.loads(cv_source)
        except Exception:
            parsed = {}

    pi = parsed.get("personal_info") if isinstance(parsed.get("personal_info"), dict) else {}
    full_name = pi.get("full_name") or ("محترف تنفيذي" if is_ar else "Executive Professional")
    headline = pi.get("target_title") or ("قائد أعمال واستراتيجي" if is_ar else "Senior Specialist & Strategist")
    bio = parsed.get("summary") or (
        cv_source[:380] if not parsed else ("ملف أعمال تنفيذي يستعرض أبرز الإنجازات والمشاريع." if is_ar else "Executive portfolio showcasing key projects and measurable outcomes.")
    )

    cases: List[Dict[str, str]] = []
    for proj in (parsed.get("projects") or [])[:4]:
        if isinstance(proj, dict):
            cases.append({
                "title": proj.get("name") or ("مشروع استراتيجي" if is_ar else "Strategic Project"),
                "role": headline,
                "period": proj.get("date") or "",
                "challenge": proj.get("description") or ("تطوير الأداء وتحقيق أهداف العمل." if is_ar else "Delivering high-impact operational results."),
                "impact": proj.get("impact") or ("تحسين ملموس في الكفاءة والجودة." if is_ar else "Measurable efficiency and quality gains."),
            })
    for exp in (parsed.get("experiences") or [])[: max(0, 4 - len(cases))]:
        if isinstance(exp, dict):
            bullets = exp.get("bullets") or []
            cases.append({
                "title": f"{exp.get('role', '')} — {exp.get('company', '')}".strip(" —"),
                "role": exp.get("role") or headline,
                "period": f"{exp.get('start_date', '')} - {exp.get('end_date', '')}".strip(" -"),
                "challenge": bullets[0] if bullets else ("قيادة المبادرات التشغيلية وتحقيق المستهدفات." if is_ar else "Leading core initiatives and KPIs."),
                "impact": bullets[1] if len(bullets) > 1 else ("نتائج موثقة ومؤشرات أداء عالية." if is_ar else "Documented business impact."),
            })
    if not cases:
        cases.append({
            "title": "مشروع مهني متميز" if is_ar else "Flagship Professional Initiative",
            "role": headline,
            "period": "Recent",
            "challenge": bio[:220],
            "impact": "تنفيذ احترافي بمعايير جودة عالية." if is_ar else "Delivered to global executive standards.",
        })

    skills: List[str] = []
    for comp in (parsed.get("competencies") or [])[:4]:
        if isinstance(comp, dict):
            skills.extend([str(s) for s in (comp.get("skills") or [])[:6]])
    if not skills:
        skills = ["Leadership", "Strategy", "Execution", "Analytics"]

    edu_items: List[str] = []
    for ed in (parsed.get("education") or [])[:3]:
        if isinstance(ed, dict):
            edu_items.append(f"{ed.get('degree', '')} — {ed.get('institution', '')}".strip(" —"))
    for cert in (parsed.get("certifications") or [])[:4]:
        if isinstance(cert, str):
            edu_items.append(cert)

    return {
        "full_name": full_name,
        "headline": headline,
        "bio": bio,
        "location": pi.get("location") or ("مصر / الخليج" if is_ar else "Egypt / MENA"),
        "email": pi.get("email") or "",
        "phone": pi.get("phone") or "",
        "impact_metrics": [
            {"value": f"{max(1, len(parsed.get('experiences') or []))}+", "label": "محطات قيادية" if is_ar else "Career Roles"},
            {"value": f"{len(cases)}", "label": "مشاريع بارزة" if is_ar else "Key Case Studies"},
            {"value": f"{len(skills)}+", "label": "مهارة تخصصية" if is_ar else "Core Skills"},
        ],
        "case_studies": cases,
        "skills": skills[:16],
        "education_certs": edu_items,
    }


def _enrich_portfolio_with_ai(
    cv_source: str,
    language: str,
    api_key: Optional[str],
    model: str,
) -> Dict[str, Any]:
    if not api_key:
        return _heuristic_portfolio_from_cv(cv_source, language)

    lang_name = "Arabic" if language == "ar" else "English"
    prompt = f"""You are a 25-year global executive portfolio designer and career strategist.
Transform the candidate CV below into a high-impact, concise web portfolio in {lang_name}.
Return ONLY valid JSON matching this exact schema:
{{
  "full_name": "string",
  "headline": "string (concise executive positioning)",
  "bio": "string (2-3 compelling sentences)",
  "location": "string",
  "email": "string",
  "phone": "string",
  "impact_metrics": [{{"value": "10+", "label": "Years Experience"}}],
  "case_studies": [
    {{
      "title": "Project or Role Title",
      "role": "Role",
      "period": "2022 - Present",
      "challenge": "1-2 sentences on problem/scope",
      "impact": "1-2 sentences on measurable outcome"
    }}
  ],
  "skills": ["skill1", "skill2"],
  "education_certs": ["Degree or Cert"]
}}

CANDIDATE CV:
{cv_source[:10000]}
"""
    try:
        data = generate_gemini_json(prompt, api_key=api_key, model=model or "gemini-3.5-flash", timeout=60.0)
        if isinstance(data, dict) and data.get("full_name"):
            return data
    except Exception:
        pass
    return _heuristic_portfolio_from_cv(cv_source, language)


def _render_portfolio_html(
    data: Dict[str, Any],
    language: str,
    theme_key: str,
    socials: Dict[str, str],
) -> str:
    t = THEMES.get(theme_key, THEMES["executive_dark"])
    is_ar = language == "ar"
    dir_attr = "rtl" if is_ar else "ltr"
    esc = lambda s: html.escape(str(s or ""))

    lbl_projects = "أبرز المشاريع ودراسات الحالة" if is_ar else "Featured Case Studies & Impact"
    lbl_skills = "المهارات والكفاءات الأساسية" if is_ar else "Core Competencies & Stack"
    lbl_edu = "التعليم والشهادات المهنية" if is_ar else "Education & Certifications"
    lbl_contact = "تواصل مباشر" if is_ar else "Direct Contact"
    lbl_challenge = "النطاق والتحدي:" if is_ar else "Scope & Challenge:"
    lbl_impact = "الأثر والنتيجة:" if is_ar else "Measurable Impact:"

    metrics_html = "".join(
        f'<div class="kpi"><strong>{esc(m.get("value"))}</strong><span>{esc(m.get("label"))}</span></div>'
        for m in (data.get("impact_metrics") or [])[:4]
    )
    cases_html = "".join(
        f"""
        <article class="case-card">
          <div class="case-top">
            <div>
              <h3>{esc(c.get("title"))}</h3>
              <div class="case-meta">{esc(c.get("role"))}{(" • " + esc(c.get("period"))) if c.get("period") else ""}</div>
            </div>
          </div>
          <p class="case-p"><strong>{lbl_challenge}</strong> {esc(c.get("challenge"))}</p>
          <p class="case-impact"><strong>{lbl_impact}</strong> {esc(c.get("impact"))}</p>
        </article>
        """
        for c in (data.get("case_studies") or [])[:6]
    )
    skills_html = "".join(f'<span class="chip">{esc(s)}</span>' for s in (data.get("skills") or [])[:20])
    edu_html = "".join(f'<li>{esc(e)}</li>' for e in (data.get("education_certs") or [])[:8])

    social_links = []
    if data.get("email"):
        social_links.append(f'<a class="btn-link" href="mailto:{esc(data["email"])}">✉️ {esc(data["email"])}</a>')
    if data.get("phone"):
        social_links.append(f'<a class="btn-link" href="tel:{esc(data["phone"])}">📞 {esc(data["phone"])}</a>')
    if socials.get("linkedin"):
        social_links.append(f'<a class="btn-link" href="{esc(socials["linkedin"])}" target="_blank" rel="noopener">LinkedIn ↗</a>')
    if socials.get("github"):
        social_links.append(f'<a class="btn-link" href="{esc(socials["github"])}" target="_blank" rel="noopener">Portfolio / GitHub ↗</a>')
    if socials.get("whatsapp"):
        wa_clean = re.sub(r"[^0-9]", "", socials["whatsapp"])
        if wa_clean:
            social_links.append(f'<a class="btn-link" href="https://wa.me/{wa_clean}" target="_blank" rel="noopener">WhatsApp ↗</a>')

    return f"""<!DOCTYPE html>
<html lang="{language}" dir="{dir_attr}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(data.get("full_name"))} — Executive Portfolio</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: {t['bg']};
      color: {t['text']};
      font-family: 'Segoe UI', 'Tahoma', system-ui, sans-serif;
      line-height: 1.65;
      padding: 36px 20px;
    }}
    .wrap {{ max-width: 980px; margin: 0 auto; display: flex; flex-direction: column; gap: 28px; }}
    .hero {{
      background: {t['surface']};
      border: 1px solid {t['border']};
      border-radius: 24px;
      padding: 36px;
    }}
    .badge {{
      display: inline-block;
      font-size: 12px; font-weight: 800; letter-spacing: 0.4px;
      color: {t['accent']};
      border: 1px solid {t['border']};
      padding: 6px 14px; border-radius: 999px; margin-bottom: 14px;
    }}
    h1 {{ font-size: 34px; font-weight: 900; margin-bottom: 8px; }}
    .headline {{ font-size: 18px; font-weight: 700; color: {t['accent']}; margin-bottom: 14px; }}
    .bio {{ font-size: 15px; color: {t['muted']}; max-width: 780px; }}
    .kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 14px; margin-top: 24px; }}
    .kpi {{ background: {t['card']}; border: 1px solid {t['border']}; border-radius: 16px; padding: 16px; text-align: center; }}
    .kpi strong {{ display: block; font-size: 26px; font-weight: 900; color: {t['accent2']}; }}
    .kpi span {{ font-size: 12px; color: {t['muted']}; font-weight: 700; }}
    .section {{ background: {t['surface']}; border: 1px solid {t['border']}; border-radius: 22px; padding: 28px; }}
    h2 {{ font-size: 20px; font-weight: 800; margin-bottom: 18px; color: {t['text']}; }}
    .cases {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; }}
    .case-card {{ background: {t['card']}; border: 1px solid {t['border']}; border-radius: 18px; padding: 20px; display: flex; flex-direction: column; gap: 10px; }}
    .case-card h3 {{ font-size: 16px; font-weight: 800; color: {t['accent']}; }}
    .case-meta {{ font-size: 12px; color: {t['muted']}; margin-top: 2px; }}
    .case-p, .case-impact {{ font-size: 13.5px; color: {t['text']}; }}
    .case-impact {{ color: {t['accent2']}; }}
    .chips {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .chip {{ background: {t['card']}; border: 1px solid {t['border']}; padding: 7px 14px; border-radius: 999px; font-size: 13px; font-weight: 700; }}
    ul.edu {{ padding-inline-start: 20px; font-size: 14px; color: {t['muted']}; display: flex; flex-direction: column; gap: 6px; }}
    .links {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 18px; }}
    .btn-link {{
      text-decoration: none; font-size: 13px; font-weight: 700;
      color: {t['text']}; background: {t['card']}; border: 1px solid {t['border']};
      padding: 8px 16px; border-radius: 12px;
    }}
    footer {{ text-align: center; font-size: 12px; color: {t['muted']}; padding-top: 8px; }}
    @media print {{
      body {{ padding: 0; }}
      .section, .hero, .case-card {{ break-inside: avoid; }}
    }}
  </style>
</head>
<body>
  <main class="wrap">
    <section class="hero">
      <div class="badge">{esc(data.get("location")) or "EXECUTIVE PORTFOLIO"}</div>
      <h1>{esc(data.get("full_name"))}</h1>
      <div class="headline">{esc(data.get("headline"))}</div>
      <p class="bio">{esc(data.get("bio"))}</p>
      <div class="kpis">{metrics_html}</div>
      <div class="links">{"".join(social_links)}</div>
    </section>

    <section class="section">
      <h2>{lbl_projects}</h2>
      <div class="cases">{cases_html}</div>
    </section>

    <section class="section">
      <h2>{lbl_skills}</h2>
      <div class="chips">{skills_html}</div>
    </section>

    {f'<section class="section"><h2>{lbl_edu}</h2><ul class="edu">{edu_html}</ul></section>' if edu_html else ''}

    <footer>Crafted with HirePath AI™ Portfolio Studio</footer>
  </main>
</body>
</html>"""


class PortfolioBuilder:
    """Generates live web portfolio + downloadable HTML + PDF deck from CV data."""

    def generate_portfolio(
        self,
        cv_source: str,
        output_dir: str,
        language: str = "ar",
        theme: str = "executive_dark",
        socials: Optional[Dict[str, str]] = None,
        api_key: Optional[str] = None,
        model: str = "gemini-3.5-flash",
    ) -> Dict[str, Any]:
        os.makedirs(output_dir, exist_ok=True)
        lang = "en" if str(language).lower().startswith("en") else "ar"
        theme_key = theme if theme in THEMES else "executive_dark"
        data = _enrich_portfolio_with_ai(cv_source, lang, api_key, model)
        html_str = _render_portfolio_html(data, lang, theme_key, socials or {})

        raw_name = re.sub(r"[^A-Za-z0-9_-]", "-", str(data.get("full_name") or "portfolio")).strip("-").lower()
        slug = f"{raw_name[:24] or 'pro'}-{uuid.uuid4().hex[:6]}"
        html_filename = f"Portfolio_{slug}.html"
        pdf_filename = f"Portfolio_{slug}.pdf"
        html_path = os.path.join(output_dir, html_filename)
        pdf_path = os.path.join(output_dir, pdf_filename)

        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_str)

        try:
            PDFBuilder.html_to_pdf(html_path, pdf_path, generate_previews=False)
        except Exception:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                try:
                    browser = p.chromium.launch()
                except Exception:
                    browser = p.chromium.launch(channel="msedge")
                page = browser.new_page()
                page.goto("file:///" + os.path.abspath(html_path).replace("\\", "/"), wait_until="networkidle")
                page.pdf(path=pdf_path, format="A4", print_background=True)
                browser.close()

        return {
            "slug": slug,
            "title": f"{data.get('full_name', 'Portfolio')} — {data.get('headline', '')}".strip(" —"),
            "language": lang,
            "theme": theme_key,
            "html_content": html_str,
            "html_filename": html_filename,
            "pdf_filename": pdf_filename,
            "portfolio_data": data,
        }
