# -*- coding: utf-8 -*-
"""
AI Executive Portfolio Studio
Transforms structured CV data or raw CV text into an executive web portfolio
(hosted live URL + standalone HTML + Portfolio PDF deck) with 3 luxury themes.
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
        "bg": "#060b16",
        "bg_mesh": "radial-gradient(circle at 12% 10%, rgba(34,211,238,0.14), transparent 38%), radial-gradient(circle at 88% 18%, rgba(16,185,129,0.12), transparent 36%), radial-gradient(circle at 50% 85%, rgba(59,130,246,0.10), transparent 45%)",
        "surface": "rgba(15,23,42,0.78)",
        "surface_solid": "#0f172a",
        "card": "rgba(20,31,56,0.82)",
        "nav_bg": "rgba(6,11,22,0.82)",
        "border": "rgba(56,189,248,0.22)",
        "border_strong": "rgba(56,189,248,0.45)",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "accent": "#22d3ee",
        "accent2": "#10b981",
        "accent_grad": "linear-gradient(135deg, #22d3ee 0%, #10b981 100%)",
        "btn_text": "#041318",
        "shadow": "0 24px 60px -15px rgba(2,6,23,0.75)",
    },
    "minimal_light": {
        "bg": "#f4f7fb",
        "bg_mesh": "radial-gradient(circle at 10% 8%, rgba(37,99,235,0.08), transparent 38%), radial-gradient(circle at 90% 15%, rgba(5,150,105,0.07), transparent 36%)",
        "surface": "rgba(255,255,255,0.92)",
        "surface_solid": "#ffffff",
        "card": "#f8fafc",
        "nav_bg": "rgba(255,255,255,0.88)",
        "border": "#e2e8f0",
        "border_strong": "rgba(37,99,235,0.35)",
        "text": "#0f172a",
        "muted": "#475569",
        "accent": "#2563eb",
        "accent2": "#059669",
        "accent_grad": "linear-gradient(135deg, #2563eb 0%, #059669 100%)",
        "btn_text": "#ffffff",
        "shadow": "0 20px 50px -15px rgba(15,23,42,0.10)",
    },
    "creative_gradient": {
        "bg": "#0d081d",
        "bg_mesh": "radial-gradient(circle at 14% 12%, rgba(232,121,249,0.18), transparent 40%), radial-gradient(circle at 86% 18%, rgba(245,158,11,0.13), transparent 38%), radial-gradient(circle at 50% 88%, rgba(139,92,246,0.15), transparent 45%)",
        "surface": "rgba(26,18,54,0.80)",
        "surface_solid": "#1a1236",
        "card": "rgba(35,24,70,0.84)",
        "nav_bg": "rgba(13,8,29,0.84)",
        "border": "rgba(192,132,252,0.26)",
        "border_strong": "rgba(232,121,249,0.52)",
        "text": "#faf5ff",
        "muted": "#c4b5fd",
        "accent": "#e879f9",
        "accent2": "#f59e0b",
        "accent_grad": "linear-gradient(135deg, #e879f9 0%, #f59e0b 100%)",
        "btn_text": "#170726",
        "shadow": "0 24px 60px -15px rgba(9,4,22,0.82)",
    },
}


def _make_initials(name: str) -> str:
    parts = [p for p in re.split(r"\s+", (name or "").strip()) if p]
    if not parts:
        return "HP"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def _heuristic_portfolio_from_cv(cv_source: str, language: str) -> Dict[str, Any]:
    """Deterministic executive fallback when AI is unavailable or times out."""
    is_ar = language == "ar"
    parsed: Dict[str, Any] = {}
    if cv_source.strip().startswith("{"):
        try:
            parsed = json.loads(cv_source)
        except Exception:
            parsed = {}

    pi = parsed.get("personal_info") if isinstance(parsed.get("personal_info"), dict) else {}
    full_name = pi.get("full_name") or ("محترف تنفيذي" if is_ar else "Executive Professional")
    headline = pi.get("target_title") or ("قائد أعمال واستراتيجي تنفيذي" if is_ar else "Executive Leader & Strategist")
    bio = parsed.get("summary") or (
        cv_source[:420] if not parsed else (
            "قائد تنفيذي بخبرة متراكمة في قيادة المبادرات الاستراتيجية، تعظيم الأثر التشغيلي، وبناء منظومات عمل عالية الكفاءة."
            if is_ar else
            "Executive leader with a proven track record of driving strategic initiatives, operational excellence, and measurable business growth."
        )
    )

    cases: List[Dict[str, Any]] = []
    for proj in (parsed.get("projects") or [])[:4]:
        if isinstance(proj, dict):
            cases.append({
                "title": proj.get("name") or ("مشروع استراتيجي" if is_ar else "Strategic Project"),
                "category": "مشاريع استراتيجية" if is_ar else "Strategic Projects",
                "role": headline,
                "period": proj.get("date") or "",
                "challenge": proj.get("description") or ("تطوير الأداء وتحقيق مستهدفات الأعمال بدقة." if is_ar else "Delivering high-impact operational transformation."),
                "solution": "تطبيق منهجية تنفيذية متكاملة مع قياس مستمر لمؤشرات الأداء." if is_ar else "Applied end-to-end execution governance with rigorous KPI tracking.",
                "impact": proj.get("impact") or ("تحسين ملموس في الكفاءة والجودة والعائد." if is_ar else "Measurable efficiency, quality, and ROI gains."),
                "tags": [s for s in (proj.get("technologies") or [])[:3]] if isinstance(proj.get("technologies"), list) else [],
            })

    timeline: List[Dict[str, str]] = []
    for exp in (parsed.get("experiences") or [])[:5]:
        if isinstance(exp, dict):
            bullets = exp.get("bullets") or []
            period = f"{exp.get('start_date', '')} — {exp.get('end_date', '')}".strip(" —")
            timeline.append({
                "role": exp.get("role") or headline,
                "company": exp.get("company") or "",
                "period": period,
                "highlight": bullets[0] if bullets else ("قيادة العمليات وتحقيق مستهدفات النمو." if is_ar else "Led core operations and strategic delivery."),
            })
            if len(cases) < 6:
                cases.append({
                    "title": f"{exp.get('role', '')} — {exp.get('company', '')}".strip(" —"),
                    "category": "قيادة وتشغيل" if is_ar else "Leadership & Ops",
                    "role": exp.get("role") or headline,
                    "period": period,
                    "challenge": bullets[0] if bullets else ("قيادة المبادرات التشغيلية وتحقيق المستهدفات." if is_ar else "Leading core initiatives and KPIs."),
                    "solution": bullets[1] if len(bullets) > 1 else ("إعادة هيكلة العمليات وتحسين جودة المخرجات." if is_ar else "Streamlined workflows and cross-functional execution."),
                    "impact": bullets[2] if len(bullets) > 2 else ("نتائج موثقة ومؤشرات أداء عالية." if is_ar else "Documented business impact and performance gains."),
                    "tags": [],
                })

    if not cases:
        cases.append({
            "title": "مبادرة مهنية رائدة" if is_ar else "Flagship Professional Initiative",
            "category": "إنجازات" if is_ar else "Flagship Work",
            "role": headline,
            "period": "Recent",
            "challenge": bio[:220],
            "solution": "تصميم وتنفيذ حلول عملية عالية التأثير." if is_ar else "Architected and delivered scalable, high-impact solutions.",
            "impact": "تنفيذ احترافي بمعايير جودة عالمية." if is_ar else "Delivered to global executive standards.",
            "tags": [],
        })

    skill_groups: List[Dict[str, Any]] = []
    flat_skills: List[str] = []
    for comp in (parsed.get("competencies") or [])[:4]:
        if isinstance(comp, dict) and comp.get("skills"):
            items = []
            for idx, sk in enumerate((comp.get("skills") or [])[:6]):
                sk_str = str(sk)
                flat_skills.append(sk_str)
                items.append({"name": sk_str, "level": max(78, 96 - idx * 3)})
            skill_groups.append({
                "category": comp.get("category") or ("كفاءات تخصصية" if is_ar else "Core Domain"),
                "items": items,
            })
    if not skill_groups:
        default_skills = (
            ["التخطيط الاستراتيجي", "إدارة المشاريع", "تحليل البيانات", "القيادة التنفيذية", "الحوكمة والجودة", "تطوير الأعمال"]
            if is_ar else
            ["Strategic Planning", "Program Leadership", "Data Analytics", "Executive Governance", "Process Optimization", "Stakeholder Alignment"]
        )
        flat_skills = default_skills
        skill_groups = [{
            "category": "الكفاءات القيادية والتنفيذية" if is_ar else "Executive & Technical Stack",
            "items": [{"name": s, "level": 94 - i * 3} for i, s in enumerate(default_skills)],
        }]

    edu_items: List[str] = []
    for ed in (parsed.get("education") or [])[:4]:
        if isinstance(ed, dict):
            edu_items.append(f"{ed.get('degree', '')} — {ed.get('institution', '')}".strip(" —"))
    for cert in (parsed.get("certifications") or [])[:5]:
        if isinstance(cert, str):
            edu_items.append(cert)

    pillars = (
        [
            {"title": "القيادة والاستراتيجية", "desc": "تحويل الرؤية المؤسسية إلى خطط تنفيذية قابلة للقياس ذات عائد واضح."},
            {"title": "الكفاءة التشغيلية", "desc": "بناء أنظمة وإجراءات مرنة ترفع الإنتاجية وتقلل الهدر والتكاليف."},
            {"title": "الابتكار وجودة التسليم", "desc": "توظيف أحدث الأدوات والمنهجيات العالمية لضمان تفوق مستدام."},
        ]
        if is_ar else
        [
            {"title": "Strategy & Vision", "desc": "Translating high-level business goals into measurable execution roadmaps."},
            {"title": "Operational Excellence", "desc": "Scaling workflows and governance systems that elevate quality and speed."},
            {"title": "Innovation & Delivery", "desc": "Leveraging modern frameworks and analytics to drive sustainable impact."},
        ]
    )

    return {
        "full_name": full_name,
        "initials": _make_initials(full_name),
        "headline": headline,
        "availability": "متاح للاستشارات والفرص القيادية" if is_ar else "Open to Executive Roles & Advisory",
        "bio": bio,
        "location": pi.get("location") or ("مصر / الخليج" if is_ar else "MENA / Global"),
        "email": pi.get("email") or "",
        "phone": pi.get("phone") or "",
        "impact_metrics": [
            {"value": f"{max(1, len(parsed.get('experiences') or []))}+", "label": "محطات قيادية" if is_ar else "Leadership Roles"},
            {"value": f"{len(cases)}", "label": "دراسات حالة" if is_ar else "Case Studies"},
            {"value": f"{max(6, len(flat_skills))}+", "label": "مهارة متقدمة" if is_ar else "Core Skills"},
            {"value": "100%", "label": "التزام بالنتائج" if is_ar else "Delivery Focus"},
        ],
        "value_pillars": pillars,
        "case_studies": cases,
        "career_timeline": timeline,
        "skill_groups": skill_groups,
        "skills": flat_skills[:18],
        "education_certs": edu_items,
        "leadership_quote": (
            "التميز الحقيقي يُقاس بالأثر المستدام الذي نتركه في الأنظمة وفرق العمل، لا بمجرد إنجاز المهام."
            if is_ar else
            "True executive impact is measured by the scalable systems and empowered teams that outlast every milestone."
        ),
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
    prompt = f"""You are a 25-year world-class executive portfolio designer and personal brand strategist (on par with Framer, Read.cv, and McKinsey executive profiles).
Transform the candidate CV below into a compelling, flagship executive web portfolio in {lang_name}.
Every metric, case study, and skill must be grounded in the CV (never invent fake employers or degrees).
Return ONLY valid JSON matching this exact schema:
{{
  "full_name": "string",
  "headline": "string (sharp, high-authority executive positioning)",
  "availability": "string (short badge, e.g. Open to Executive Roles & Advisory)",
  "bio": "string (3 crisp, high-impact executive sentences)",
  "location": "string",
  "email": "string",
  "phone": "string",
  "impact_metrics": [
    {{"value": "12+", "label": "Years Experience"}}
  ],
  "value_pillars": [
    {{"title": "Pillar Title", "desc": "1 crisp sentence on executive value delivered"}}
  ],
  "case_studies": [
    {{
      "title": "Project or Initiative Title",
      "category": "Short 1-2 word category for filtering (e.g. Architecture, Operations, Growth)",
      "role": "Role",
      "period": "2022 - Present",
      "challenge": "1-2 sentences on problem/scope",
      "solution": "1-2 sentences on approach & execution",
      "impact": "1-2 sentences on measurable outcome",
      "tags": ["Tag1", "Tag2", "Tag3"]
    }}
  ],
  "career_timeline": [
    {{
      "role": "Job Title",
      "company": "Company Name",
      "period": "2021 - Present",
      "highlight": "1 crisp sentence on top achievement"
    }}
  ],
  "skill_groups": [
    {{
      "category": "Category Name",
      "items": [{{"name": "Skill Name", "level": 92}}]
    }}
  ],
  "education_certs": ["Degree or Certification"],
  "leadership_quote": "1 inspiring executive philosophy sentence tailored to this candidate's domain"
}}

Constraints:
- impact_metrics: 4 items
- value_pillars: 3 items
- case_studies: 3 to 6 items
- career_timeline: up to 5 items (most recent first)
- skill_groups: 2 to 4 groups, 4 to 6 items each (level between 75 and 98)

CANDIDATE CV:
{cv_source[:11000]}
"""
    try:
        data = generate_gemini_json(prompt, api_key=api_key, model=model or "gemini-3.5-flash", timeout=65.0)
        if isinstance(data, dict) and data.get("full_name"):
            data.setdefault("initials", _make_initials(data.get("full_name", "")))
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

    initials = esc(data.get("initials") or _make_initials(data.get("full_name", "")))
    font_import = (
        "https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&family=Tajawal:wght@400;500;700;800&display=swap"
        if is_ar else
        "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Inter:wght@400;500;600;700&display=swap"
    )
    font_family = (
        "'Cairo', 'Tajawal', 'Segoe UI', system-ui, sans-serif"
        if is_ar else
        "'Plus Jakarta Sans', 'Inter', 'Segoe UI', system-ui, sans-serif"
    )

    # Localized UI Labels
    nav_overview = "نظرة عامة" if is_ar else "Overview"
    nav_pillars = "مجالات القيمة" if is_ar else "Expertise"
    nav_cases = "دراسات الحالة" if is_ar else "Case Studies"
    nav_timeline = "المسار المهني" if is_ar else "Experience"
    nav_skills = "الكفاءات" if is_ar else "Skills"
    btn_print = "تحميل / طباعة PDF" if is_ar else "Print / PDF"
    btn_copy_link = "نسخ الرابط" if is_ar else "Copy Link"
    btn_contact = "تواصل الآن" if is_ar else "Get in Touch"

    lbl_pillars = "القيمة التنفيذية المضافة" if is_ar else "Executive Value Proposition"
    lbl_cases = "أبرز المشاريع ودراسات الحالة" if is_ar else "Featured Case Studies & Impact"
    lbl_all_cat = "الكل" if is_ar else "All"
    lbl_challenge = "التحدي والنطاق" if is_ar else "Challenge"
    lbl_solution = "المنهجية والتنفيذ" if is_ar else "Execution"
    lbl_impact = "الأثر والنتائج" if is_ar else "Impact"
    lbl_timeline = "المسار القيادي والخبرات" if is_ar else "Executive Career Timeline"
    lbl_skills = "مصفوفة المهارات والكفاءات" if is_ar else "Core Competencies & Stack"
    lbl_edu = "التعليم والاعتمادات المهنية" if is_ar else "Education & Credentials"
    lbl_cta_title = "هل تبحث عن قيادة تنفيذية أو شراكة استراتيجية؟" if is_ar else "Ready to Collaborate on High-Impact Initiatives?"
    lbl_cta_sub = "يسعدني التواصل المباشر لمناقشة الفرص القيادية، الاستشارات، أو المشاريع الاستراتيجية." if is_ar else "Available for executive leadership, strategic advisory, and flagship transformation projects."
    copied_msg = "تم النسخ!" if is_ar else "Copied!"

    # Metrics
    metrics_html = "".join(
        f"""
        <div class="kpi">
          <div class="kpi-val">{esc(m.get("value"))}</div>
          <div class="kpi-lbl">{esc(m.get("label"))}</div>
        </div>
        """
        for m in (data.get("impact_metrics") or [])[:4]
    )

    # Value Pillars
    pillar_icons = [
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>',
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>',
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
    ]
    pillars_list = data.get("value_pillars") or []
    pillars_html = "".join(
        f"""
        <div class="pillar-card">
          <div class="pillar-icon">{pillar_icons[i % len(pillar_icons)]}</div>
          <h3>{esc(p.get("title"))}</h3>
          <p>{esc(p.get("desc"))}</p>
        </div>
        """
        for i, p in enumerate(pillars_list[:3])
    )

    # Case studies + Categories
    cases_list = (data.get("case_studies") or [])[:6]
    categories: List[str] = []
    for c in cases_list:
        cat = str(c.get("category") or "").strip()
        if cat and cat not in categories:
            categories.append(cat)

    filter_buttons_html = ""
    if len(categories) > 1:
        btns = [f'<button type="button" class="filter-btn active" data-cat="all">{lbl_all_cat}</button>']
        for cat in categories:
            btns.append(f'<button type="button" class="filter-btn" data-cat="{esc(cat)}">{esc(cat)}</button>')
        filter_buttons_html = f'<div class="filter-bar no-print">{"".join(btns)}</div>'

    cases_html_parts = []
    for idx, c in enumerate(cases_list, 1):
        cat_val = str(c.get("category") or "").strip()
        tags_html = "".join(f'<span class="tag">{esc(tg)}</span>' for tg in (c.get("tags") or [])[:4])
        sol_block = (
            f'<div class="case-row"><span class="row-lbl">{lbl_solution}:</span> {esc(c.get("solution"))}</div>'
            if c.get("solution") else ""
        )
        cases_html_parts.append(
            f"""
            <article class="case-card" data-cat="{esc(cat_val)}">
              <div class="case-head">
                <span class="case-num">0{idx}</span>
                {f'<span class="case-cat">{esc(cat_val)}</span>' if cat_val else ''}
              </div>
              <h3>{esc(c.get("title"))}</h3>
              <div class="case-meta">{esc(c.get("role"))}{(" • " + esc(c.get("period"))) if c.get("period") else ""}</div>
              <div class="case-body">
                <div class="case-row"><span class="row-lbl">{lbl_challenge}:</span> {esc(c.get("challenge"))}</div>
                {sol_block}
                <div class="case-impact-box">
                  <span class="impact-lbl">{lbl_impact}:</span> {esc(c.get("impact"))}
                </div>
              </div>
              {f'<div class="case-tags">{tags_html}</div>' if tags_html else ''}
            </article>
            """
        )
    cases_html = "".join(cases_html_parts)

    # Career Timeline
    timeline_list = (data.get("career_timeline") or [])[:5]
    timeline_html = "".join(
        f"""
        <div class="tl-item">
          <div class="tl-dot"></div>
          <div class="tl-card">
            <div class="tl-top">
              <div>
                <h3>{esc(item.get("role"))}</h3>
                <div class="tl-company">{esc(item.get("company"))}</div>
              </div>
              {f'<span class="tl-period">{esc(item.get("period"))}</span>' if item.get("period") else ''}
            </div>
            <p>{esc(item.get("highlight"))}</p>
          </div>
        </div>
        """
        for item in timeline_list
    )

    # Skill Groups (fallback to flat skills if AI returned flat only)
    skill_groups = data.get("skill_groups") or []
    if not skill_groups and data.get("skills"):
        skill_groups = [{
            "category": lbl_skills,
            "items": [{"name": s, "level": max(80, 95 - i * 2)} for i, s in enumerate((data.get("skills") or [])[:12])],
        }]

    skills_html_parts = []
    for grp in skill_groups[:4]:
        items_html = []
        for it in (grp.get("items") or [])[:6]:
            if isinstance(it, dict):
                nm = esc(it.get("name"))
                lvl = min(100, max(50, int(it.get("level") or 88)))
            else:
                nm = esc(it)
                lvl = 88
            items_html.append(
                f"""
                <div class="sk-row">
                  <div class="sk-head"><span>{nm}</span><span>{lvl}%</span></div>
                  <div class="sk-track"><div class="sk-fill" style="width:{lvl}%"></div></div>
                </div>
                """
            )
        skills_html_parts.append(
            f"""
            <div class="skill-group-card">
              <h3>{esc(grp.get("category"))}</h3>
              <div class="sk-list">{"".join(items_html)}</div>
            </div>
            """
        )
    skills_html = "".join(skills_html_parts)

    edu_html = "".join(
        f'<div class="edu-item"><span class="edu-bullet">◆</span><span>{esc(e)}</span></div>'
        for e in (data.get("education_certs") or [])[:8]
    )

    # Social & Contact CTAs
    social_links = []
    email_val = str(data.get("email") or "").strip()
    phone_val = str(data.get("phone") or "").strip()
    if email_val:
        social_links.append(
            f'<a class="btn-primary" href="mailto:{esc(email_val)}">✉️ {esc(email_val)}</a>'
        )
        social_links.append(
            f'<button type="button" class="btn-ghost no-print" onclick="copyText(\'{esc(email_val)}\', this)">📋 {"نسخ البريد" if is_ar else "Copy Email"}</button>'
        )
    if phone_val:
        social_links.append(f'<a class="btn-ghost" href="tel:{esc(phone_val)}">📞 {esc(phone_val)}</a>')
    if socials.get("linkedin"):
        social_links.append(f'<a class="btn-ghost" href="{esc(socials["linkedin"])}" target="_blank" rel="noopener">LinkedIn ↗</a>')
    if socials.get("github"):
        social_links.append(f'<a class="btn-ghost" href="{esc(socials["github"])}" target="_blank" rel="noopener">GitHub / Behance ↗</a>')
    if socials.get("whatsapp"):
        wa_clean = re.sub(r"[^0-9]", "", socials["whatsapp"])
        if wa_clean:
            social_links.append(f'<a class="btn-ghost" href="https://wa.me/{wa_clean}" target="_blank" rel="noopener">WhatsApp ↗</a>')

    quote_text = str(data.get("leadership_quote") or "").strip()

    return f"""<!DOCTYPE html>
<html lang="{language}" dir="{dir_attr}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(data.get("full_name"))} — Executive Portfolio</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{font_import}" rel="stylesheet">
  <style>
    :root {{
      --bg: {t['bg']};
      --surface: {t['surface']};
      --surface-solid: {t['surface_solid']};
      --card: {t['card']};
      --border: {t['border']};
      --border-strong: {t['border_strong']};
      --text: {t['text']};
      --muted: {t['muted']};
      --accent: {t['accent']};
      --accent2: {t['accent2']};
      --grad: {t['accent_grad']};
      --btn-text: {t['btn_text']};
      --shadow: {t['shadow']};
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      background-color: var(--bg);
      background-image: {t['bg_mesh']};
      background-attachment: fixed;
      color: var(--text);
      font-family: {font_family};
      line-height: 1.7;
      -webkit-font-smoothing: antialiased;
      padding-bottom: 56px;
    }}
    /* Subtle architectural grid */
    body::before {{
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      background-image: linear-gradient(to right, var(--border) 1px, transparent 1px),
                        linear-gradient(to bottom, var(--border) 1px, transparent 1px);
      background-size: 64px 64px;
      opacity: 0.12;
      z-index: -1;
    }}
    /* Sticky Glass Navbar */
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 50;
      background: {t['nav_bg']};
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      max-width: 1120px;
      margin: 0 auto;
      padding: 12px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 12px;
      text-decoration: none;
      color: var(--text);
      font-weight: 800;
      font-size: 15px;
    }}
    .brand-mark {{
      width: 36px;
      height: 36px;
      border-radius: 10px;
      background: var(--grad);
      color: var(--btn-text);
      display: grid;
      place-items: center;
      font-weight: 900;
      font-size: 14px;
      letter-spacing: 0.5px;
    }}
    .nav-links {{
      display: flex;
      align-items: center;
      gap: 18px;
      flex-wrap: wrap;
    }}
    .nav-links a {{
      color: var(--muted);
      text-decoration: none;
      font-size: 13.5px;
      font-weight: 700;
      transition: color 0.2s;
    }}
    .nav-links a:hover {{ color: var(--accent); }}
    .nav-actions {{
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .wrap {{
      max-width: 1120px;
      margin: 28px auto 0;
      padding: 0 24px;
      display: flex;
      flex-direction: column;
      gap: 28px;
    }}
    /* Hero Grid */
    .hero {{
      background: var(--surface);
      backdrop-filter: blur(18px);
      border: 1px solid var(--border);
      border-radius: 28px;
      padding: 40px;
      box-shadow: var(--shadow);
      display: grid;
      grid-template-columns: 1.4fr 1fr;
      gap: 32px;
      align-items: center;
      position: relative;
      overflow: hidden;
    }}
    .hero::after {{
      content: "";
      position: absolute;
      top: -90px;
      inset-inline-end: -90px;
      width: 260px;
      height: 260px;
      background: var(--grad);
      opacity: 0.10;
      filter: blur(55px);
      pointer-events: none;
    }}
    .avail-pill {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 12px;
      font-weight: 800;
      color: var(--accent2);
      background: var(--card);
      border: 1px solid var(--border);
      padding: 6px 14px;
      border-radius: 999px;
      margin-bottom: 16px;
    }}
    .pulse-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--accent2);
      box-shadow: 0 0 0 4px rgba(16,185,129,0.22);
    }}
    h1 {{
      font-size: clamp(28px, 4vw, 42px);
      font-weight: 900;
      line-height: 1.22;
      margin-bottom: 10px;
      letter-spacing: -0.02em;
    }}
    .headline {{
      font-size: clamp(16px, 2vw, 20px);
      font-weight: 800;
      background: var(--grad);
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
      margin-bottom: 14px;
    }}
    .bio {{
      font-size: 15.5px;
      color: var(--muted);
      max-width: 650px;
    }}
    .loc-tag {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      margin-top: 12px;
      font-size: 13px;
      color: var(--muted);
      font-weight: 700;
    }}
    .links {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 22px;
    }}
    .btn-primary, .btn-ghost, .btn-mini {{
      display: inline-flex;
      align-items: center;
      gap: 7px;
      text-decoration: none;
      font-family: inherit;
      font-size: 13.5px;
      font-weight: 800;
      padding: 10px 18px;
      border-radius: 12px;
      cursor: pointer;
      transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
    }}
    .btn-primary {{
      background: var(--grad);
      color: var(--btn-text);
      border: none;
      box-shadow: 0 10px 25px -8px var(--accent);
    }}
    .btn-ghost {{
      background: var(--card);
      color: var(--text);
      border: 1px solid var(--border);
    }}
    .btn-mini {{
      background: var(--card);
      color: var(--text);
      border: 1px solid var(--border);
      padding: 7px 13px;
      font-size: 12.5px;
    }}
    .btn-primary:hover, .btn-ghost:hover, .btn-mini:hover {{
      transform: translateY(-2px);
      border-color: var(--border-strong);
    }}
    /* Hero Right Column: Monogram + KPI Bento */
    .hero-side {{
      display: flex;
      flex-direction: column;
      gap: 14px;
    }}
    .monogram-banner {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 18px 20px;
      display: flex;
      align-items: center;
      gap: 16px;
    }}
    .monogram-circle {{
      width: 58px;
      height: 58px;
      border-radius: 16px;
      background: var(--grad);
      color: var(--btn-text);
      display: grid;
      place-items: center;
      font-size: 22px;
      font-weight: 900;
      flex-shrink: 0;
    }}
    .monogram-meta strong {{ display: block; font-size: 14.5px; font-weight: 800; }}
    .monogram-meta span {{ font-size: 12.5px; color: var(--muted); }}
    .kpis {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 12px;
    }}
    .kpi {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 18px 14px;
      text-align: center;
    }}
    .kpi-val {{
      font-size: 28px;
      font-weight: 900;
      line-height: 1.1;
      background: var(--grad);
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
      margin-bottom: 4px;
    }}
    .kpi-lbl {{
      font-size: 12px;
      color: var(--muted);
      font-weight: 700;
    }}
    /* Sections */
    .section {{
      background: var(--surface);
      backdrop-filter: blur(14px);
      border: 1px solid var(--border);
      border-radius: 26px;
      padding: 32px;
      box-shadow: var(--shadow);
    }}
    .section-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 14px;
      margin-bottom: 22px;
    }}
    .section-head h2 {{
      font-size: 22px;
      font-weight: 900;
      display: flex;
      align-items: center;
      gap: 10px;
    }}
    .section-head h2::before {{
      content: "";
      width: 5px;
      height: 22px;
      border-radius: 99px;
      background: var(--grad);
      display: inline-block;
    }}
    /* Value Pillars */
    .pillars-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
      gap: 16px;
    }}
    .pillar-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 22px;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }}
    .pillar-card:hover {{ transform: translateY(-3px); border-color: var(--border-strong); }}
    .pillar-icon {{
      width: 42px;
      height: 42px;
      border-radius: 12px;
      background: rgba(34,211,238,0.10);
      border: 1px solid var(--border);
      color: var(--accent);
      display: grid;
      place-items: center;
      margin-bottom: 14px;
    }}
    .pillar-card h3 {{ font-size: 16px; font-weight: 800; margin-bottom: 6px; }}
    .pillar-card p {{ font-size: 13.5px; color: var(--muted); }}
    /* Filter Bar */
    .filter-bar {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .filter-btn {{
      background: var(--card);
      color: var(--muted);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 6px 14px;
      font-family: inherit;
      font-size: 12.5px;
      font-weight: 800;
      cursor: pointer;
      transition: all 0.18s;
    }}
    .filter-btn.active, .filter-btn:hover {{
      background: var(--grad);
      color: var(--btn-text);
      border-color: transparent;
    }}
    /* Case Studies */
    .cases {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(310px, 1fr));
      gap: 18px;
    }}
    .case-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 22px;
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }}
    .case-card:hover {{ transform: translateY(-4px); border-color: var(--border-strong); }}
    .case-card.is-hidden {{ display: none; }}
    .case-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}
    .case-num {{
      font-size: 12px;
      font-weight: 900;
      color: var(--accent);
      letter-spacing: 1px;
    }}
    .case-cat {{
      font-size: 11.5px;
      font-weight: 800;
      color: var(--accent2);
      border: 1px solid var(--border);
      padding: 3px 10px;
      border-radius: 999px;
    }}
    .case-card h3 {{ font-size: 17px; font-weight: 800; color: var(--text); line-height: 1.4; }}
    .case-meta {{ font-size: 12.5px; color: var(--muted); font-weight: 600; }}
    .case-body {{ display: flex; flex-direction: column; gap: 8px; margin-top: 4px; flex: 1; }}
    .case-row {{ font-size: 13.5px; color: var(--muted); }}
    .row-lbl {{ font-weight: 800; color: var(--text); }}
    .case-impact-box {{
      margin-top: auto;
      padding: 12px 14px;
      border-radius: 14px;
      background: rgba(16,185,129,0.08);
      border: 1px solid var(--border);
      font-size: 13.5px;
      color: var(--text);
    }}
    .impact-lbl {{ font-weight: 900; color: var(--accent2); }}
    .case-tags {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }}
    .tag {{
      font-size: 11.5px;
      font-weight: 700;
      color: var(--muted);
      background: var(--surface-solid);
      border: 1px solid var(--border);
      padding: 3px 9px;
      border-radius: 8px;
    }}
    /* Career Timeline */
    .timeline {{
      position: relative;
      display: flex;
      flex-direction: column;
      gap: 16px;
      padding-inline-start: 24px;
      border-inline-start: 2px solid var(--border);
    }}
    .tl-item {{ position: relative; }}
    .tl-dot {{
      position: absolute;
      inset-inline-start: -31px;
      top: 20px;
      width: 12px;
      height: 12px;
      border-radius: 50%;
      background: var(--grad);
      box-shadow: 0 0 0 4px var(--surface-solid);
    }}
    .tl-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 18px 22px;
    }}
    .tl-top {{
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      margin-bottom: 8px;
    }}
    .tl-top h3 {{ font-size: 16px; font-weight: 800; }}
    .tl-company {{ font-size: 13.5px; color: var(--accent); font-weight: 700; }}
    .tl-period {{
      font-size: 12px;
      font-weight: 800;
      color: var(--muted);
      border: 1px solid var(--border);
      padding: 4px 10px;
      border-radius: 999px;
    }}
    .tl-card p {{ font-size: 13.5px; color: var(--muted); }}
    /* Skills Matrix */
    .skills-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 16px;
    }}
    .skill-group-card {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 20px;
      padding: 20px;
    }}
    .skill-group-card h3 {{
      font-size: 15px;
      font-weight: 800;
      color: var(--accent);
      margin-bottom: 14px;
    }}
    .sk-list {{ display: flex; flex-direction: column; gap: 11px; }}
    .sk-head {{
      display: flex;
      justify-content: space-between;
      font-size: 13px;
      font-weight: 700;
      margin-bottom: 5px;
    }}
    .sk-head span:last-child {{ color: var(--muted); font-size: 12px; }}
    .sk-track {{
      height: 7px;
      border-radius: 999px;
      background: var(--surface-solid);
      border: 1px solid var(--border);
      overflow: hidden;
    }}
    .sk-fill {{
      height: 100%;
      border-radius: 999px;
      background: var(--grad);
    }}
    /* Education + Quote */
    .edu-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 10px; }}
    .edu-item {{
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 12px 16px;
      font-size: 13.5px;
      font-weight: 700;
      display: flex;
      align-items: center;
      gap: 10px;
    }}
    .edu-bullet {{ color: var(--accent); font-size: 11px; }}
    .quote-banner {{
      background: var(--card);
      border: 1px solid var(--border-strong);
      border-radius: 24px;
      padding: 28px 32px;
      text-align: center;
      font-size: 17px;
      font-weight: 700;
      color: var(--text);
    }}
    .cta-footer {{
      background: var(--surface);
      border: 1px solid var(--border-strong);
      border-radius: 26px;
      padding: 36px;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 12px;
    }}
    .cta-footer h2 {{ font-size: 22px; font-weight: 900; }}
    .cta-footer p {{ font-size: 14.5px; color: var(--muted); max-width: 600px; }}
    footer {{ text-align: center; font-size: 12px; color: var(--muted); padding-top: 8px; }}
    @media (max-width: 860px) {{
      .hero {{ grid-template-columns: 1fr; padding: 26px; }}
      .section {{ padding: 22px; }}
      .nav-links {{ display: none; }}
    }}
    @media print {{
      @page {{ size: A4; margin: 10mm; }}
      body {{ padding: 0; background-image: none !important; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
      body::before, .topbar, .no-print {{ display: none !important; }}
      .wrap {{ margin: 0; padding: 0; gap: 14px; max-width: 100%; }}
      .hero, .section, .case-card, .tl-card, .skill-group-card, .pillar-card {{
        break-inside: avoid;
        box-shadow: none !important;
      }}
      .case-card.is-hidden {{ display: flex !important; }}
    }}
  </style>
</head>
<body>
  <header class="topbar no-print">
    <div class="topbar-inner">
      <a href="#top" class="brand">
        <span class="brand-mark">{initials}</span>
        <span>{esc(data.get("full_name"))}</span>
      </a>
      <nav class="nav-links">
        <a href="#top">{nav_overview}</a>
        <a href="#pillars">{nav_pillars}</a>
        <a href="#cases">{nav_cases}</a>
        {f'<a href="#timeline">{nav_timeline}</a>' if timeline_html else ''}
        <a href="#skills">{nav_skills}</a>
      </nav>
      <div class="nav-actions">
        <button type="button" class="btn-mini" onclick="copyText(window.location.href, this)">🔗 {btn_copy_link}</button>
        <button type="button" class="btn-mini" onclick="window.print()">🖨️ {btn_print}</button>
        <a href="#contact" class="btn-primary" style="padding:7px 14px;font-size:12.5px;">{btn_contact}</a>
      </div>
    </div>
  </header>

  <main id="top" class="wrap">
    <section class="hero">
      <div>
        <div class="avail-pill"><span class="pulse-dot"></span><span>{esc(data.get("availability"))}</span></div>
        <h1>{esc(data.get("full_name"))}</h1>
        <div class="headline">{esc(data.get("headline"))}</div>
        <p class="bio">{esc(data.get("bio"))}</p>
        {f'<div class="loc-tag">📍 {esc(data.get("location"))}</div>' if data.get("location") else ''}
        <div class="links">{"".join(social_links)}</div>
      </div>
      <div class="hero-side">
        <div class="monogram-banner">
          <div class="monogram-circle">{initials}</div>
          <div class="monogram-meta">
            <strong>{esc(data.get("full_name"))}</strong>
            <span>{esc(data.get("headline"))}</span>
          </div>
        </div>
        <div class="kpis">{metrics_html}</div>
      </div>
    </section>

    {f'<section id="pillars" class="section"><div class="section-head"><h2>{lbl_pillars}</h2></div><div class="pillars-grid">{pillars_html}</div></section>' if pillars_html else ''}

    <section id="cases" class="section">
      <div class="section-head">
        <h2>{lbl_cases}</h2>
        {filter_buttons_html}
      </div>
      <div class="cases">{cases_html}</div>
    </section>

    {f'<section id="timeline" class="section"><div class="section-head"><h2>{lbl_timeline}</h2></div><div class="timeline">{timeline_html}</div></section>' if timeline_html else ''}

    <section id="skills" class="section">
      <div class="section-head"><h2>{lbl_skills}</h2></div>
      <div class="skills-grid">{skills_html}</div>
    </section>

    {f'<section class="section"><div class="section-head"><h2>{lbl_edu}</h2></div><div class="edu-grid">{edu_html}</div></section>' if edu_html else ''}

    {f'<blockquote class="quote-banner">“{esc(quote_text)}”</blockquote>' if quote_text else ''}

    <section id="contact" class="cta-footer">
      <h2>{lbl_cta_title}</h2>
      <p>{lbl_cta_sub}</p>
      <div class="links" style="justify-content:center;">{"".join(social_links)}</div>
    </section>

    <footer>Crafted with HirePath AI™ Executive Portfolio Studio</footer>
  </main>

  <script>
    function copyText(txt, btn) {{
      if (!txt) return;
      navigator.clipboard?.writeText(txt).then(() => {{
        const orig = btn.textContent;
        btn.textContent = "✅ {copied_msg}";
        setTimeout(() => {{ btn.textContent = orig; }}, 1600);
      }}).catch(() => {{}});
    }}
    document.querySelectorAll('.filter-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const cat = btn.getAttribute('data-cat');
        document.querySelectorAll('.case-card').forEach(card => {{
          if (cat === 'all' || card.getAttribute('data-cat') === cat) {{
            card.classList.remove('is-hidden');
          }} else {{
            card.classList.add('is-hidden');
          }}
        }});
      }});
    }});
  </script>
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
