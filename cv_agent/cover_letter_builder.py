# -*- coding: utf-8 -*-
"""
CoverLetterBuilder — Executive Cover Letter Generation Engine
Generates tailored, ATS-aligned cover letters combining candidate facts and job requirements.
Supports PDF rendering and deterministic fallback during network/503 spikes.
"""

import os
import re
import datetime
import uuid
from typing import Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader
from cv_agent.pdf_builder import PDFBuilder


class CoverLetterBuilder:
    def __init__(self, templates_dir: Optional[str] = None):
        if templates_dir is None:
            templates_dir = os.path.join(os.path.dirname(__file__), "templates")
        self.env = Environment(loader=FileSystemLoader(templates_dir))

    def generate(
        self,
        cv_data: Optional[Dict[str, Any]] = None,
        jd_text: str = "",
        company_name: str = "Target Organization",
        target_role: str = "Target Role",
        language: str = "en",
        tone: str = "Executive",
        api_key: Optional[str] = None,
        output_dir: str = "./output/cover_letters"
    ) -> Dict[str, Any]:
        """
        Generate both text and styled A4 Vector PDF for an executive cover letter.
        """
        is_ar = language.lower() in ["ar", "arabic"]
        cv = cv_data or {}
        pinfo = cv.get("personal_info") or {}

        candidate_name = pinfo.get("full_name") or ("محمود البرام" if is_ar else "Mahmoud Albarram")
        candidate_title = target_role or pinfo.get("target_title") or ("مهندس استشاري" if is_ar else "Senior Executive")
        location = pinfo.get("location") or ""
        phones = pinfo.get("phone_numbers") or []
        phone = phones[0] if phones else ""
        email = pinfo.get("email") or ""
        linkedin = pinfo.get("linkedin_url") or ""

        # 1. Generate Letter Body Text (AI or Resilient Heuristic)
        letter_content_html = self._generate_letter_body(
            cv=cv,
            jd_text=jd_text,
            company_name=company_name,
            target_role=target_role,
            is_ar=is_ar,
            tone=tone,
            api_key=api_key
        )

        # 2. Render Template
        template_name = "template_cover_letter_ar.html.j2" if is_ar else "template_cover_letter_en.html.j2"
        template = self.env.get_template(template_name)

        now_str = datetime.datetime.now().strftime("%B %d, %Y" if not is_ar else "%d/%m/%Y")
        ref_id = str(uuid.uuid4())[:8].upper()

        rendered_html = template.render(
            candidate_name=candidate_name,
            candidate_title=candidate_title,
            location=location,
            phone=phone,
            email=email,
            linkedin_url=linkedin,
            company_name=company_name,
            target_role=target_role,
            letter_date=now_str,
            letter_content=letter_content_html
        )

        os.makedirs(output_dir, exist_ok=True)
        lang_suffix = "AR" if is_ar else "EN"
        file_base = f"Cover_Letter_{lang_suffix}_{ref_id}"

        html_path = os.path.join(output_dir, f"{file_base}.html")
        pdf_path = os.path.join(output_dir, f"{file_base}.pdf")

        with open(html_path, "w", encoding="utf-8") as f:
            f.write(rendered_html)

        pdf_result = PDFBuilder.html_to_pdf(html_path, pdf_path, generate_previews=False)

        # Plain text version for clipboard
        plain_text = re.sub(r'<[^>]+>', '\n', letter_content_html)
        plain_text = re.sub(r'\n+', '\n\n', plain_text).strip()

        return {
            "ref_id": ref_id,
            "language": "ar" if is_ar else "en",
            "candidate_name": candidate_name,
            "target_role": target_role,
            "company_name": company_name,
            "plain_text": plain_text,
            "html_path": html_path,
            "pdf_path": pdf_result["pdf_path"],
            "pdf_url": f"/output/cover_letters/{os.path.basename(pdf_path)}"
        }

    def _generate_letter_body(
        self,
        cv: Dict[str, Any],
        jd_text: str,
        company_name: str,
        target_role: str,
        is_ar: bool,
        tone: str,
        api_key: Optional[str]
    ) -> str:
        """
        Calls Gemini API with fail-safe fallback to heuristic letter generator.
        """
        # Try AI generation first
        clean_key = (api_key or "").strip() or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if clean_key and clean_key.lower() not in ["null", "undefined"]:
            try:
                from google import genai
                client = genai.Client(api_key=clean_key)
                
                lang_str = "Arabic" if is_ar else "English"
                prompt = f"""
Write an outstanding, executive-level Cover Letter in {lang_str} tailored for:
Target Role: {target_role}
Company: {company_name}
Tone: {tone}

Candidate Profile Highlights:
Summary: {cv.get('summary', '')}
Top Experience: {[e.get('job_title') for e in cv.get('work_experience', [])[:2]]}
Top Competencies: {[c.get('skills') for c in cv.get('competencies', [])[:2]]}

Job Description Context:
{jd_text[:1200]}

Guidelines:
1. Write 3-4 structured paragraphs in valid HTML (use <p> tags for paragraphs and one <div class="highlight-card"> for key metrics/achievements).
2. Directly align candidate strengths with the specific needs of {company_name}.
3. Avoid generic clichés; focus on demonstrable ROI and leadership impact.
4. Return ONLY the HTML markup for the body paragraphs (no <html>, <head>, or <body> wrappers).
"""
                for m in ["gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.8-flash"]:
                    try:
                        res = client.models.generate_content(model=m, contents=prompt)
                        text = res.text.strip()
                        # Clean code fences if present
                        text = re.sub(r'^```(?:html)?\s*', '', text, flags=re.MULTILINE)
                        text = re.sub(r'\s*```$', '', text, flags=re.MULTILINE).strip()
                        if text:
                            return text
                    except Exception:
                        continue
            except Exception as e:
                print(f"[CoverLetterBuilder] AI generation notice: {e}, using heuristic generator...")

        # Deterministic Heuristic Generator (Zero-Failure Guarantee)
        return self._heuristic_letter_body(cv, company_name, target_role, is_ar)

    def _heuristic_letter_body(self, cv: Dict[str, Any], company_name: str, target_role: str, is_ar: bool) -> str:
        """
        High-impact deterministic template generator utilizing real CV achievements.
        """
        exps = cv.get("work_experience") or []
        first_exp = exps[0] if exps else {}
        top_achievements = first_exp.get("achievements") or []
        achieve_1 = top_achievements[0] if len(top_achievements) > 0 else (
            "Directed large-scale operational initiatives resulting in measurable performance optimization." if not is_ar else "قيادة مبادرات تشغيلية استراتيجية أثمرت عن تحسينات ملموسة في كفاءة الأداء المؤسسي."
        )
        achieve_2 = top_achievements[1] if len(top_achievements) > 1 else (
            "Delivered mission-critical deliverables while sustaining stringent SLA and quality benchmarks." if not is_ar else "تنفيذ مستهدفات حيوية مع الحفاظ على أعلى معايير اتفاقيات مستوى الخدمة والجودة."
        )

        if is_ar:
            return f"""
<p>يسعدني ويشرفني أن أتقدم بطلبي لشغل منصب <strong>{target_role}</strong> لدى <strong>{company_name}</strong>، بعد اطلاعي الوافي على مسيرة مؤسستكم المتميزة ورؤيتها الريادية. وانطلاقاً من سجلي المهني الممتد وخبراتي المتراكمة في قيادة العمليات الاستراتيجية وإدارة المشاريع المعقدة، أثق في قدرتي على تقديم قيمة مضافة فورية تخدم أهدافكم التوسعية.</p>

<p>خلال مسيرتي العملية، ركزت دائماً على تحويل التحديات التشغيلية إلى فرص نجاح مستدامة من خلال تطبيق أحدث المعايير الدولية وهندسة الحلول المبتكرة. ويشهد على ذلك تحقيقي للعديد من الإنجازات المحورية، ومن أبرزها:</p>

<div class="highlight-card">
  ▪ {achieve_1}<br><br>
  ▪ {achieve_2}
</div>

<p>إن ما يُميز <strong>{company_name}</strong> من ريادة وابتكار يمثل البيئة المثالية التي أتطلع من خلالها إلى توظيف كفاءاتي الإدارية والفنية لتعزيز مستويات الإنتاجية وخفض التكاليف التشغيلية. أتطلع بشوق لإتاحة الفرصة لإجراء مقابلة شخصية لمناقشة أوجه التعاون ومساهمتي في دعم خططكم المستقبلية.</p>
"""
        else:
            return f"""
<p>I am writing to express my enthusiastic interest in the <strong>{target_role}</strong> position at <strong>{company_name}</strong>. Having closely followed your organization's impressive growth and leadership in the market, I am confident that my executive track record, strategic problem-solving abilities, and technical rigor make me a prime candidate to deliver immediate, sustainable impact.</p>

<p>Throughout my career, I have specialized in transforming operational frameworks and driving mission-critical projects that exceed performance and profitability benchmarks. My core philosophy centers on disciplined execution and alignment with premier industry standards, as reflected in key career achievements including:</p>

<div class="highlight-card">
  ▪ {achieve_1}<br><br>
  ▪ {achieve_2}
</div>

<p>The forward-thinking trajectory of <strong>{company_name}</strong> represents the exact environment where my leadership acumen and technical competencies can best serve organizational priorities. I welcome the opportunity to discuss how my expertise directly aligns with your strategic goals during an upcoming interview.</p>
"""
