# -*- coding: utf-8 -*-
"""
Main CLI Interface for the ATS CV AI Agent
Usage:
  python run_agent.py --input "cv final.docx"
  python run_agent.py --demo
"""

import os
import sys
import argparse
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

from cv_agent.pipeline import CVAgentPipeline
from cv_agent.models import (
    CVData, PersonalInfo, CompetencyCategory, ExperienceItem,
    ProjectItem, EducationItem, CertificationItem, ExecutiveHighlight, LanguageItem
)

def run_demo_pipeline():
    """
    Runs the pipeline using verified golden data for Mahmoud Albarram
    to demonstrate end-to-end template compilation, vector PDF generation, and page audit.
    """
    print("\n========================================================")
    print("   ATS CV MAKER AI AGENT - VERIFICATION DEMO")
    print("========================================================\n")
    
    cv_en = CVData(
        personal_info=PersonalInfo(
            full_name="Mahmoud Mohammed Albarram",
            target_title="Senior Access Network Operations & Maintenance Engineer | Regional Project Manager",
            location="Damanhur, Beheira, Egypt (Open to Hybrid / Relocation: Arab Gulf, Europe, USA)",
            phone_numbers=["(+20) 1064226523", "(+20) 1551466614"],
            email=None,
            linkedin_url="https://www.linkedin.com/in/mahmoud-elbaram-1b4894105/",
            github_url="https://github.com/albarrammahmoud-cyber",
            portfolio_url="https://dev.to/albarrammahmoudcyber"
        ),
        summary="Accomplished Telecommunications Engineering Leader with 23+ years of dedicated expertise in Access Network Operations & Maintenance (O&M), Network Operations Center (NOC) governance, and multi-vendor infrastructure lifecycle management. Demonstrated track record leading large-scale deployment and field operations of MSAN, GPON/FTTH, 4G LTE eNodeB, Microwave, IMS, and TDM systems across high-density regional territories (Alexandria, North Coast, West Delta, and Middle Delta). Proven success spearheading legacy exchange displacement, engineering intelligent predictive maintenance systems, reducing OPEX through big data telemetry, and sustaining world-class Service Level Agreements (SLAs). Executive mindset combining deep engineering acumen with advanced corporate business administration (DBA Candidate, MBA), certified corporate training expertise, and technical leadership across Telecom Egypt strategic committees.",
        competencies=[
            CompetencyCategory(category_name="Access Technologies", skills=["GPON (FTTH)", "MSAN", "FTTx", "4G LTE eNodeB", "Microwave", "Wi-Fi", "Wi-MAX", "IMS", "TDM", "ODN"]),
            CompetencyCategory(category_name="Network Management (NMS/EMS)", skills=["Huawei U2000", "NCM", "Nokia AMS", "ZTE NetNumen", "TE UNMS", "IBM ICD (Tivoli)"]),
            CompetencyCategory(category_name="Hardware Platforms", skills=["Huawei MA5600T / MA5800T", "ZTE & Nokia MSAN/GPON", "Cisco Routers/Switches"]),
            CompetencyCategory(category_name="Operations & Reliability", skills=["Predictive Maintenance", "SLA Management", "Crisis Response", "Fault Isolation", "RCA"]),
            CompetencyCategory(category_name="Project & Strategy", skills=["Regional PM", "Infrastructure Auditing", "CAPEX/OPEX Reduction", "Resource Optimization"]),
            CompetencyCategory(category_name="Data Analytics & Software", skills=["Power BI", "Big Data Operational Analytics", "KPI Dashboards", "Next.js", "TypeScript", "Supabase"])
        ],
        work_experience=[
            ExperienceItem(
                job_title="Senior Access Networks O&M Engineer & Regional Project Manager",
                company_name="Telecom Egypt (WE)",
                location="Alexandria, North Coast, West Delta & Middle Delta, Egypt",
                start_date="March 2003",
                end_date="Present",
                is_current=True,
                achievements=[
                    "Regional O&M Leadership: Direct mission-critical operations and maintenance for multi-vendor access networks (Huawei, ZTE, Nokia) across four key regional territories, maintaining high availability for enterprise and residential customer segments.",
                    "TDM to MSAN/GPON Migration: Architected and executed nationwide modernization projects displacing legacy TDM copper exchanges with advanced MSAN cabinets and ultra-fast GPON/FTTH networks, drastically upgrading bandwidth capacity.",
                    "Predictive Maintenance Framework: Formulated and deployed a proactive predictive maintenance model for hundreds of MSAN cabinets, transforming maintenance from reactive repairs to predictive health analysis and decreasing network outages.",
                    "SLA & Crisis Management: Enforced rigorous Service Level Agreements across voice and broadband domains (Access, TDM, IMS Core); orchestrated emergency intervention protocols during core outages, guaranteeing operational continuity and zero critical data loss.",
                    "Cost Optimization & Big Data: Utilized Big Data analytics to monitor telemetry, isolate recurring technical bottlenecks, and streamline operational expenditures (OPEX) while maximizing physical network asset efficiency.",
                    "Infrastructure & Data Center Audits: Supervised technical facility audits across regional data centers, power systems, and telecom rooms to ensure total compliance with international safety and performance criteria.",
                    "National Technical Committee Member: Active member of Telecom Egypt's strategic internal technical committees, contributing to technical specifications, procurement evaluations, and operational procedure standardizations."
                ],
                tools_used="Huawei U2000, NCM; Nokia AMS; ZTE NetNumen; TE UNMS; IBM ICD; Huawei MA5600T/MA5800T, ZTE, Nokia Access Systems."
            ),
            ExperienceItem(
                job_title="Certified Corporate Trainer – Data Analysis & Access Systems",
                company_name="Telecom Egypt (Training & Development Division)",
                location="Egypt",
                start_date="2023",
                end_date="Present",
                is_current=True,
                achievements=[
                    "Data Analysis with Power BI: Developed and led advanced corporate training programs teaching telecom managers and engineers how to transform raw network data into actionable visual dashboards and data-driven operational decisions.",
                    "MSAN & GPON Technical Workshops: Delivered specialized hands-on technical workshops on installation, fiber splicing, commissioning, and deep diagnostic fault-clearing across Huawei, ZTE, and Nokia equipment.",
                    "NMS & EMS Software Enablement: Mentored junior and mid-level engineers on utilizing management software for real-time alarm correlation, performance metric collection, and expedited incident resolution."
                ],
                tools_used="Microsoft Power BI, Interactive Performance Dashboards, Microsoft Teams, Zoom, Virtual Labs."
            )
        ],
        projects=[
            ProjectItem(
                project_name="Commercial AI Agent Platform for Career Intelligence & ATS Optimization",
                role="Project Owner & Product Lead",
                context="Independent Production Innovation | Live Web Application",
                bullets=[
                    "Spearheaded product architecture and development of an intelligent career suite featuring automated ATS compatibility evaluation, resume enhancement, AI interview simulation, and LinkedIn profile optimization.",
                    "Engineered a robust, scalable architecture using Next.js App Router, TypeScript, React, Supabase database storage, and OpenAI API for context-aware career fact extraction.",
                    "Implemented multi-format parsing and exporting pipelines (PDF / DOCX) with native bilingual support (English LTR and Arabic RTL localization)."
                ]
            )
        ],
        education=[
            EducationItem(
                degree="Doctor of Business Administration (DBA)",
                field_of_study="Strategic Management & Corporate Governance",
                institution="Kafr El-Sheikh University, Faculty of Commerce",
                graduation_date="Expected May 2025"
            ),
            EducationItem(
                degree="Master of Business Administration (MBA)",
                field_of_study="Business Administration & Operations Management",
                institution="Kafr El-Sheikh University, Faculty of Commerce",
                graduation_date="May 2022"
            ),
            EducationItem(
                degree="B.Sc. in Communications & Electronics Engineering",
                field_of_study="Alexandria University, Faculty of Engineering",
                institution="Alexandria University",
                graduation_date="July 2001",
                honors_or_grade="Very Good (High Honors)"
            )
        ],
        certifications=[
            CertificationItem(name="CCNA (Cisco Certified Network Associate)", issuing_organization="Cisco Systems", year="2022", status="Active"),
            CertificationItem(name="IBDL (International Business Driving License)", issuing_organization="Missouri State University", year="2020", status="Active"),
            CertificationItem(name="Huawei GPON MA5600T & MA5800T Specialist", issuing_organization="Huawei Technologies", year="2018", status="Active"),
            CertificationItem(name="Certified Corporate Trainer (Data Analysis & Telecom)", issuing_organization="Telecom Egypt T&D", year="2023", status="Active")
        ],
        executive_highlights=[
            ExecutiveHighlight(
                title="Crisis & Outage Mastery",
                description="Proven agility in designing contingency architectures and emergency protocols that preserve operational integrity during critical core outages."
            ),
            ExecutiveHighlight(
                title="Bridging Engineering & Business",
                description="Rare dual-strength combining 23 years of physical network engineering with doctoral-level strategic management and financial OPEX control."
            )
        ],
        languages=[
            LanguageItem(language="Arabic", proficiency="Native Proficiency (اللغة الأم)"),
            LanguageItem(language="English", proficiency="Advanced / Full Professional Working Proficiency")
        ]
    )

    cv_ar = CVData(
        personal_info=PersonalInfo(
            full_name="محمود محمد البرام",
            target_title="مهندس أول تشغيل وصيانة شبكات النفاذ | مدير مشروعات إقليمي لقطاع الاتصالات",
            location="دمنهور، محافظة البحيرة، مصر (متاح للعمل الهجين / والانتقال للخليج وأوروبا وأمريكا)",
            phone_numbers=["(+20) 1064226523", "(+20) 1551466614"],
            email=None,
            linkedin_url="https://www.linkedin.com/in/mahmoud-elbaram-1b4894105/",
            github_url="https://github.com/albarrammahmoud-cyber",
            portfolio_url="https://dev.to/albarrammahmoudcyber"
        ),
        summary="قيادي وخبير هندسي في قطاع الاتصالات بخبرة تتجاوز 23 عاماً في إدارة وتشغيل وصيانة شبكات النفاذ (Access Networks O&M)، ومراكز التحكم والمراقبة (NOC)، وإدارة المشروعات الكبرى للبنية التحتية متعددة الموردين (Huawei, ZTE, Nokia). سجل حافل بالريادة في تشغيل وصيانة أنظمة MSAN, GPON/FTTH, 4G LTE eNodeB, Microwave, IMS, TDM عبر أقاليم حيوية (الإسكندرية، الساحل الشمالي، غرب الدلتا، وسط الدلتا). خبير في قيادة خطط الإحلال والتجديد من السنترالات التقليدية النحاسية إلى كبائن الألياف الضوئية، وتطبيق استراتيجيات الصيانة التنبؤية الذكية المدعومة بتحليل البيانات الضخمة لخفض تكاليف التشغيل (OPEX) وتحقيق أعلى معايير اتفاقيات مستوى الخدمة (SLA). يجمع بين التميز الفني والعمق الإداري الاستراتيجي (باحث دكتوراه إدارة أعمال DBA، وحاصل على MBA)، ومدرب معتمد لدى المصرية للاتصالات في تحليل البيانات (Power BI) وعضو لجان فنية استشارية عليا.",
        competencies=[
            CompetencyCategory(category_name="تكنولوجيات شبكات النفاذ", skills=["GPON", "FTTH", "MSAN", "FTTx", "4G LTE eNodeB", "Microwave", "Wi-Fi", "Wi-MAX", "IMS", "TDM", "ODN"]),
            CompetencyCategory(category_name="أنظمة الإدارة والتحكم (NMS/EMS)", skills=["Huawei U2000", "NCM", "Nokia AMS", "ZTE NetNumen", "TE UNMS", "IBM ICD (Tivoli)"]),
            CompetencyCategory(category_name="الأجهزة والمنصات التقنية", skills=["Huawei MA5600T / MA5800T", "كبائن وأنظمة ZTE و Nokia", "موجهات وسويتشات Cisco"]),
            CompetencyCategory(category_name="تشغيل الشبكات واستمراريتها", skills=["الصيانة التنبؤية والوقائية", "إدارة اتفاقيات SLA", "إدارة الأزمات والطوارئ", "استكشاف الأعطال (RCA)"]),
            CompetencyCategory(category_name="إدارة المشروعات والاستراتيجية", skills=["إدارة المشروعات الإقليمية", "مراجعة وتدقيق مراكز البيانات", "ترشيد تكاليف OPEX/CAPEX", "إدارة الموارد"]),
            CompetencyCategory(category_name="تحليل البيانات والحلول الرقمية", skills=["Microsoft Power BI", "تحليلات البيانات الضخمة", "لوحات القيادة (Dashboards)", "Next.js", "TypeScript", "Supabase"])
        ],
        work_experience=[
            ExperienceItem(
                job_title="مهندس أول تشغيل وصيانة شبكات النفاذ ومدير مشروعات إقليمي",
                company_name="الشركة المصرية للاتصالات (WE)",
                location="الإسكندرية، الساحل الشمالي، غرب ووسط الدلتا، مصر",
                start_date="مارس 2003",
                end_date="حتى الآن",
                is_current=True,
                achievements=[
                    "قيادة العمليات الإقليمية: إدارة عمليات التشغيل والصيانة لأنظمة شبكات النفاذ لعدة موردين (Huawei, ZTE, Nokia) عبر أربعة أقاليم حيوية، وضمان استمرارية الخدمات بكفاءة عالية لقطاعات الأفراد والشركات.",
                    "مشروعات الإحلال والتحديث (TDM to MSAN/GPON): قيادة وتنفيذ خطة إحلال السنترالات التقليدية القديمة واستبدالها بكبائن MSAN وشبكات الألياف الضوئية الحديثة GPON/FTTH، مما أسهم في مضاعفة سعات النطاق العريض وتحسين جودة الخدمة.",
                    "نظام الصيانة التنبؤية الذكي: تصميم وتطبيق منظومة متكاملة للصيانة الوقائية والتنبؤية لكبائن MSAN، والتحول الجذري من الصيانة الارتجالية (الرد على الأعطال) إلى المراقبة الاستباقية، مما قلل معدلات الانقطاع بنسب قياسية.",
                    "إدارة اتفاقيات مستوى الخدمة (SLA) والأزمات: الحفاظ الصارم على معايير SLA لخدمات الصوت والبيانات عبر نطاقات (Access, TDM, IMS Core)؛ ووضع وتنفيذ خطط الطوارئ والاستجابة الفورية أثناء أعمال الصيانة المخططة للشبكة الأساسية (Core).",
                    "توظيف تحليل البيانات وترشيد التكاليف: استثمار تقنيات تحليل البيانات التشغيلية لتحديد الاختناقات، ورفع كفاءة استغلال الأصول والمعدات، وتحقيق خفض ملموس في النفقات التشغيلية (OPEX).",
                    "المراجعة الفنية لمراكز البيانات والبنية التحتية: إجراء الفحوصات والتدقيق الفني لمنشآت مراكز البيانات وغرف الاتصالات وأنظمة التغذية الكهربائية لضمان مطابقتها للمواصفات القياسية.",
                    "عضوية اللجان الفنية العليا: المشاركة الفعالة في لجان البت الفني واللجان الاستشارية بالشركة المصرية للاتصالات لتقييم العطاءات ووضع المواصفات الفنية وتطوير لوائح التشغيل القياسية."
                ],
                tools_used="Huawei U2000, NCM; Nokia AMS; ZTE NetNumen; TE UNMS; IBM ICD; Huawei MA5600T/MA5800T, ZTE, Nokia Systems."
            ),
            ExperienceItem(
                job_title="مدرب مؤسسي معتمد – تحليل البيانات وأنظمة شبكات النفاذ",
                company_name="الشركة المصرية للاتصالات (قطاع التدريب والتطوير)",
                location="مصر",
                start_date="2023",
                end_date="حتى الآن",
                is_current=True,
                achievements=[
                    "برامج تحليل البيانات المتقدمة (Power BI): تصميم وتقديم برامج تدريبية احترافية لقيادات ومهندسي الشركة لتمكينهم من تحويل بيانات الشبكات إلى لوحات قيادة تفاعلية تدعم اتخاذ القرارات السديدة.",
                    "ورش عمل تشغيل وصيانة MSAN & GPON: تقديم ورش عمل تطبيقية متقدمة لفرق العمل الفنية حول تركيب وتشغيل وصيانة كبائن MSAN وGPON واستكشاف وإصلاح الأعطال المعقدة.",
                    "التدريب على برمجيات إدارة الشبكات (NMS): تأهيل المهندسين على التعامل الاحترافي مع برمجيات إدارة الشبكات وتحليل الإنذارات لتسريع حل المشكلات التقنية في الميدان وغرف العمليات."
                ],
                tools_used="Power BI, لوحات المتابعة التفاعلية (Dashboards), Microsoft Teams, Zoom, المعامل الافتراضية."
            )
        ],
        projects=[
            ProjectItem(
                project_name="منصة الذكاء الاصطناعي التجارية لبناء السير الذاتية والتحضير للمقابلات (Commercial AI Agent)",
                role="مالك المشروع وقائد المنتج (Project Owner & Product Lead)",
                context="مشروع ابتكاري تجاري متكامل | تطبيق ويب مباشر على خوادم الإنتاج",
                bullets=[
                    "قيادة وتطوير منصة رقمية متكاملة مدعومة بالذكاء الاصطناعي لفحص السير الذاتية ومطابقتها مع أنظمة ATS واقتراح التحسينات الاحترافية والمحاكاة التفاعلية للمقابلات الشخصية.",
                    "بناء معمارية تقنية مرنة وقابلة للتوسع بالاعتماد على Next.js App Router و TypeScript و React وقاعدة بيانات Supabase، مع دمج واجهات OpenAI API لاستخلاص الحقائق المهنية بدقة.",
                    "معالجة متقدمة لملفات PDF و Word للاستيراد والتصدير مع دعم كامل ثنائي اللغة والتوجيه (العربية RTL والإنجليزية LTR)."
                ]
            )
        ],
        education=[
            EducationItem(
                degree="دكتوراه في إدارة الأعمال (DBA)",
                field_of_study="تخصص الإدارة الاستراتيجية والحوكمة المؤسسية",
                institution="جامعة كفر الشيخ، كلية التجارة",
                graduation_date="متوقع مايو 2025"
            ),
            EducationItem(
                degree="ماجستير إدارة الأعمال (MBA)",
                field_of_study="تخصص إدارة الأعمال والعمليات",
                institution="جامعة كفر الشيخ، كلية التجارة",
                graduation_date="مايو 2022"
            ),
            EducationItem(
                degree="بكالوريوس هندسة الإلكترونيات والاتصالات الكهربية",
                field_of_study="جامعة الإسكندرية، كلية الهندسة",
                institution="جامعة الإسكندرية",
                graduation_date="يوليو 2001",
                honors_or_grade="التقدير العام: جيد جداً (مرتبة شرف)"
            )
        ],
        certifications=[
            CertificationItem(name="شهادة سيسكو المعتمدة للشبكات (CCNA)", issuing_organization="Cisco Systems", year="2022", status="سارية"),
            CertificationItem(name="رخصة قيادة الأعمال الدولية (IBDL)", issuing_organization="جامعة ولاية ميسوري، الولايات المتحدة", year="2020", status="سارية"),
            CertificationItem(name="أخصائي معتمد لأنظمة GPON MA5600T & MA5800T", issuing_organization="شركة هواوي العالمية", year="2018", status="سارية"),
            CertificationItem(name="مدرب مؤسسي معتمد (تحليل البيانات وهندسة الاتصالات)", issuing_organization="قطاع التدريب بالشركة المصرية للاتصالات", year="2023", status="سارية")
        ],
        executive_highlights=[
            ExecutiveHighlight(
                title="إدارة الأزمات واستمرارية الأعمال",
                description="براعة استثنائية في ابتكار حلول غير تقليدية وخطط طوارئ تضمن استدامة العمليات التشغيلية دون انقطاع أثناء الطوارئ الكبرى."
            ),
            ExecutiveHighlight(
                title="الربط بين الريادة الهندسية ورؤية الأعمال",
                description="ميزة تنافسية نادرة تجمع بين 23 عاماً من التميز الهندسي الميداني وخلفية إدارة أعمال على مستوى الدكتوراه وترشيد نفقات OPEX."
            )
        ],
        languages=[
            LanguageItem(language="اللغة العربية", proficiency="اللغة الأم (Native)"),
            LanguageItem(language="اللغة الإنجليزية", proficiency="متقدم / كفاءة مهنية كاملة (Advanced Professional Proficiency)")
        ]
    )

    pipeline = CVAgentPipeline()
    out_dir = os.path.abspath("./output")
    results = pipeline.generate_from_existing_data(cv_en, cv_ar, output_dir=out_dir, base_name="Agent_Verified_CV")

    print("\n✅ Verification Successful!")
    print(f"EN PDF: {results['en']['pdf_path']} (Pages: {results['en']['page_count']}, Balanced: {results['en']['is_balanced_2_page']})")
    print(f"AR PDF: {results['ar']['pdf_path']} (Pages: {results['ar']['page_count']}, Balanced: {results['ar']['is_balanced_2_page']})")
    print("\nPreviews Generated:")
    for p in results['en']['previews'] + results['ar']['previews']:
        print(f" - {p}")

def main():
    parser = argparse.ArgumentParser(description="AI Agent for Converting Word Documents to ATS-Compliant Resumes")
    parser.add_argument("--input", "-i", type=str, help="Path to client .docx resume file")
    parser.add_argument("--output", "-o", type=str, default="./output", help="Output directory for generated files")
    parser.add_argument("--languages", "-l", nargs="+", default=["en", "ar"], help="Languages to generate (en, ar, or both)")
    parser.add_argument("--provider", "-p", type=str, default="auto", choices=["gemini", "openai", "auto"], help="AI LLM provider")
    parser.add_argument("--model", "-m", type=str, help="Model name (e.g. gemini-2.5-flash or gpt-4o)")
    parser.add_argument("--api-key", "-k", type=str, help="API key for Gemini or OpenAI (optional if set in env)")
    parser.add_argument("--demo", action="store_true", help="Run self-testing demo pipeline")

    args = parser.parse_args()

    if args.demo or not args.input:
        if args.demo:
            run_demo_pipeline()
            return
        elif not args.input:
            print("No input document specified. Running demo test pipeline...")
            run_demo_pipeline()
            return

    # Check input file
    if not os.path.exists(args.input):
        print(f"Error: Input file '{args.input}' not found.")
        sys.exit(1)

    print(f"Starting CV Agent for: {args.input}")
    pipeline = CVAgentPipeline(provider=args.provider, api_key=args.api_key, model=args.model)
    
    try:
        results = pipeline.process_docx(
            docx_path=args.input,
            output_dir=args.output,
            languages=args.languages
        )
        print("\n🎉 All Resumes Successfully Created!")
        for lang, res in results.items():
            print(f"[{lang.upper()}] PDF: {res['pdf_path']} (Pages: {res['page_count']})")
    except Exception as e:
        print(f"\n❌ Error during processing: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
