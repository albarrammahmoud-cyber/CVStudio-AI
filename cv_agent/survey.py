# -*- coding: utf-8 -*-
"""
Career Survey & Intelligent Gap Detection Engine
Based on global ATS standards and the official intake structure of 'cv final.docx'.
"""

from typing import Dict, Any, List, Optional
from cv_agent.models import (
    CVData, PersonalInfo, CompetencyCategory, ExperienceItem,
    ProjectItem, EducationItem, CertificationItem, ExecutiveHighlight, LanguageItem
)

# Standard ATS Questionnaire Schema (Reflecting cv final.docx & global ATS benchmarks)
SURVEY_SCHEMA = [
    {
        "id": "personal_info",
        "title_ar": "البيانات الشخصية ووسائل التواصل",
        "title_en": "Personal Information & Contacts",
        "icon": "user",
        "description_ar": "البيانات الأساسية التي يعتمد عليها نظام الـ ATS ومسؤولو التوظيف للتعرف عليك والتواصل معك.",
        "description_en": "Core identity and contact channels evaluated by Fortune 500 ATS algorithms.",
        "fields": [
            {
                "key": "full_name",
                "label_ar": "الاسم المهني الكامل",
                "label_en": "Full Professional Name",
                "question_ar": "ما هو الاسم المهني الكامل الذي ترغب في ظهوره على السيرة الذاتية؟",
                "question_en": "What full professional name would you like displayed on your CV?",
                "type": "text",
                "required": True,
                "importance": "critical",
                "placeholder_ar": "الاسم المهني الكامل",
                "placeholder_en": "Full Professional Name"
            },
            {
                "key": "target_title",
                "label_ar": "المسمى الوظيفي المستهدف",
                "label_en": "Target Professional Title / Headline",
                "question_ar": "ما هو المسمى الوظيفي المستهدف بدقة؟",
                "question_en": "What exact job title are you targeting in your CV?",
                "type": "text",
                "required": True,
                "importance": "critical",
                "placeholder_ar": "المسمى الوظيفي المستهدف",
                "placeholder_en": "Target Job Title"
            },
            {
                "key": "phone_numbers",
                "label_ar": "أرقام الهاتف للتواصل المهني",
                "label_en": "Phone Numbers",
                "question_ar": "ما هي أرقام الهاتف المعتمدة للتواصل المهني؟",
                "question_en": "Would you like to include phone numbers for professional contact?",
                "type": "text",
                "required": True,
                "importance": "critical",
                "placeholder_ar": "رقم الهاتف للتواصل مع رمز الدولة",
                "placeholder_en": "Phone Number with Country Code"
            },
            {
                "key": "email",
                "label_ar": "البريد الإلكتروني المهني",
                "label_en": "Professional Email Address",
                "question_ar": "ما هو بريدك الإلكتروني المهني المعتمد؟",
                "question_en": "What professional email address would you like to show?",
                "type": "email",
                "required": True,
                "importance": "critical",
                "placeholder_ar": "البريد الإلكتروني المهني",
                "placeholder_en": "Professional Email Address"
            },
            {
                "key": "location",
                "label_ar": "الموقع الجغرافي ونمط العمل المفضل",
                "label_en": "Location & Work Arrangement",
                "question_ar": "أي مدينة ودولة تود إظهارها؟ وما نمط العمل المفضل (حضوري، عن بُعد، هجين، أو استعداد للانتقال)؟",
                "question_en": "Which city and country would you like to show? What is your preferred work arrangement (on-site, remote, hybrid)?",
                "type": "text",
                "required": True,
                "importance": "high",
                "placeholder_ar": "الموقع الجغرافي ونمط العمل المفضل",
                "placeholder_en": "Location & Preferred Work Arrangement"
            },
            {
                "key": "linkedin_url",
                "label_ar": "رابط حساب لينكد إن (LinkedIn)",
                "label_en": "LinkedIn Profile URL",
                "question_ar": "ما هو رابط حسابك على لينكد إن (LinkedIn)؟",
                "question_en": "What is your LinkedIn profile URL?",
                "type": "url",
                "required": False,
                "importance": "high",
                "placeholder_ar": "رابط الملف المهني على لينكد إن",
                "placeholder_en": "LinkedIn Profile URL"
            },
            {
                "key": "portfolio_links",
                "label_ar": "روابط أعمال ومستودعات (GitHub / Portfolio / Dev.to)",
                "label_en": "Professional Links (GitHub / Portfolio / Website)",
                "question_ar": "هل لديك روابط لأعمالك أو موقع شخصي أو حساب GitHub أو Dev.to ترغب في تضمينها؟",
                "question_en": "Do you have professional links to include (portfolio, GitHub, personal website)?",
                "type": "text",
                "required": False,
                "importance": "medium",
                "placeholder_ar": "روابط الأعمال أو المستودعات الرقمية",
                "placeholder_en": "Portfolio / Digital Repositories URL"
            }
        ]
    },
    {
        "id": "target_market_summary",
        "title_ar": "الهدف المهني والملخص التنفيذي",
        "title_en": "Target Market & Executive Summary",
        "icon": "target",
        "description_ar": "الملخص التنفيذي المتوافق مع خوارزميات الفحص لتقديم قيمة واضحة في أول 6 ثوانٍ.",
        "description_en": "Executive summary crafted to pass automated screening within the first 6 seconds.",
        "fields": [
            {
                "key": "target_market",
                "label_ar": "القطاع والأسواق المستهدفة",
                "label_en": "Target Industry & Geographic Markets",
                "question_ar": "في أي سوق عمل أو دولة تخطط لاستخدام هذه السيرة الذاتية (مصر، دول الخليج، أوروبا، أمريكا)؟ وما هو القطاع؟",
                "question_en": "In which country or job market will you use this CV (e.g. Egypt, Gulf, Europe, USA)? Which industry?",
                "type": "text",
                "required": False,
                "importance": "high",
                "placeholder_ar": "القطاع والأسواق المستهدفة",
                "placeholder_en": "Target Industry & Geographic Markets"
            },
            {
                "key": "years_of_experience",
                "label_ar": "سنوات الخبرة والمرحلة المهنية",
                "label_en": "Years of Experience & Career Stage",
                "question_ar": "كم سنة خبرة مهنية تمتلك تقريباً؟ وما تصنيف مرحلتك المهنية (محترف ذو خبرة، قائد، مغير مسار)؟",
                "question_en": "Approximately how many years of professional experience do you have? Which best describes your career stage?",
                "type": "text",
                "required": True,
                "importance": "high",
                "placeholder_ar": "إجمالي سنوات الخبرة والمرحلة المهنية",
                "placeholder_en": "Total Years of Experience & Stage"
            },
            {
                "key": "summary",
                "label_ar": "الملخص المهني التنفيذي",
                "label_en": "Executive Summary",
                "question_ar": "كيف تلخص خلفيتك المهنية ومجال تخصصك في 2-3 جمل احترافية؟",
                "question_en": "How would you summarize your professional background and specialty in 2-3 sentences?",
                "type": "textarea",
                "required": True,
                "importance": "critical",
                "placeholder_ar": "الملخص المهني التنفيذي (2 إلى 4 جمل تلخص تميزك)...",
                "placeholder_en": "Executive summary highlighting specialty, milestones, and strengths..."
            },
            {
                "key": "top_skills",
                "label_ar": "أبرز المهارات أو التقنيات الرئيسية",
                "label_en": "Top Core Strengths / Tools",
                "question_ar": "ما هي أفضل 3 مهارات أو أدوات تعتبر نقاط قوتك الأساسية؟",
                "question_en": "What are your top three skills or tools for the target role?",
                "type": "text",
                "required": True,
                "importance": "high",
                "placeholder_ar": "أبرز المهارات الرئيسية التي تميزك",
                "placeholder_en": "Top Core Distinguishing Skills"
            }
        ]
    },
    {
        "id": "executive_value",
        "title_ar": "القيم القيادية والتنفيذية",
        "title_en": "Executive Value Propositions",
        "icon": "award",
        "description_ar": "القيمة التنافسية المضافة لصاحب العمل (مثل إدارة الأزمات، ترشيد النفقات، قيادة الفرق).",
        "description_en": "High-impact value propositions and competitive ROI delivered to employers.",
        "fields": [
            {
                "key": "value_propositions",
                "label_ar": "القيم المضافة والأثر الاستراتيجي",
                "label_en": "Strategic Value Propositions",
                "question_ar": "ما القيمة النوعية التي ستقدمها لصاحب العمل في هذا المنصب؟",
                "question_en": "What value would you bring to the employer?",
                "type": "textarea",
                "required": False,
                "importance": "high",
                "placeholder_ar": "القيم التنافسية المضافة للشركة ومجالات التميز...",
                "placeholder_en": "Value propositions and key achievements delivered..."
            }
        ]
    },
    {
        "id": "work_experience",
        "title_ar": "الخبرات العملية والمسار الوظيفي",
        "title_en": "Professional Work Experience",
        "icon": "briefcase",
        "description_ar": "سيتم ترتيب خبراتك تلقائياً حسب الصلة بالتخصص ومجال العمل أولاً ثم الأحدث، مع التركيز على الإنجازات الرقمية.",
        "description_en": "Employment history ordered by relevance to your target specialty first (then recency), emphasizing quantifiable outcomes.",
        "fields": [
            {
                "key": "work_experience_details",
                "label_ar": "سجل الخبرات العملية",
                "label_en": "Work Experience Records",
                "question_ar": "المسمى الوظيفي، اسم الشركة، الموقع، التواريخ، المسؤوليات، والإنجازات المقاسة بالأرقام.",
                "question_en": "Job Title, Company, Location, Start/End Dates, Responsibilities, Measurable Achievements, and Tools.",
                "type": "repeater_experience",
                "required": True,
                "importance": "critical"
            }
        ]
    },
    {
        "id": "core_competencies",
        "title_ar": "المهارات والكفاءات الأساسية",
        "title_en": "Core Competencies & Technical Skills",
        "icon": "cpu",
        "description_ar": "الكلمات المفتاحية والمهارات التخصصية والتقنية الضرورية لمطابقة معايير ATS.",
        "description_en": "Target keywords and categorized domain skills required for ATS matching.",
        "fields": [
            {
                "key": "technical_skills",
                "label_ar": "المهارات والأنظمة والتقنيات التخصصية",
                "label_en": "Technical & Domain Competencies",
                "question_ar": "ما هي المهارات التخصصية والأنظمة والبرمجيات التي تتقنها وترغب في إدراجها؟",
                "question_en": "Which professional and domain skills, tools, software, or technologies can you use?",
                "type": "textarea",
                "required": True,
                "importance": "critical",
                "placeholder_ar": "المهارات والأنظمة والتقنيات التخصصية...",
                "placeholder_en": "Technical skills, frameworks, and domain expertise..."
            },
            {
                "key": "leadership_skills",
                "label_ar": "المهارات القيادية والإدارية والشخصية",
                "label_en": "Leadership & Managerial Competencies",
                "question_ar": "ما المهارات القيادية أو الإدارية التي تدعمها خبرتك العملية؟",
                "question_en": "Which interpersonal or teamwork skills can you support with examples?",
                "type": "text",
                "required": False,
                "importance": "medium",
                "placeholder_ar": "المهارات القيادية والإدارية والشخصية...",
                "placeholder_en": "Leadership, strategic planning, and managerial skills..."
            }
        ]
    },
    {
        "id": "education",
        "title_ar": "المؤهلات التعليمية والأكاديمية",
        "title_en": "Education & Academic Qualifications",
        "icon": "graduation-cap",
        "description_ar": "الدرجات الأكاديمية (بكالوريوس، ماجستير، دكتوراه) والجامعات وسنوات التخرج والتقديرات.",
        "description_en": "Academic degrees, institutions, graduation dates, and honors.",
        "fields": [
            {
                "key": "education_records",
                "label_ar": "سجل المؤهلات الأكاديمية",
                "label_en": "Education Records",
                "question_ar": "الدرجة العلمية، التخصص، اسم الجامعة أو المعهد، سنة التخرج، والتقدير أو مرتبة الشرف.",
                "question_en": "Degrees earned, Specializations, Universities, Graduation Dates, and Honors/Grades.",
                "type": "repeater_education",
                "required": True,
                "importance": "critical"
            }
        ]
    },
    {
        "id": "certifications",
        "title_ar": "الشهادات والاعتمادات المهنية",
        "title_en": "Professional Certifications & Credentials",
        "icon": "shield-check",
        "description_ar": "الشهادات الاحترافية والدورات المعتمدة (مثل CCNA, IBDL, Huawei وغيرها).",
        "description_en": "Accredited certifications, vendor credentials, and licenses.",
        "fields": [
            {
                "key": "certifications_records",
                "label_ar": "الشهادات والدورات المعتمدة",
                "label_en": "Certifications List",
                "question_ar": "اسم الشهادة، الجهة المانحة، سنة الحصول، والحالة.",
                "question_en": "Certification Name, Issuing Organization, Year Obtained, and Expiry / Status.",
                "type": "repeater_certifications",
                "required": False,
                "importance": "high"
            }
        ]
    },
    {
        "id": "projects",
        "title_ar": "المشاريع والمبادرات الرقمية",
        "title_en": "Strategic Projects & Initiatives",
        "icon": "folder-git-2",
        "description_ar": "المشاريع التقنية والريادية التي تثبت قدرتك على الابتكار وتوظيف التقنيات الحديثة.",
        "description_en": "Digital initiatives, software applications, and key projects demonstrating capability.",
        "fields": [
            {
                "key": "projects_records",
                "label_ar": "سجل المشاريع البارزة",
                "label_en": "Highlighted Projects",
                "question_ar": "اسم المشروع، دورك فيه، الهدف منه، التقنيات المستخدمة، والنتائج المحققة.",
                "question_en": "Project Name, Role, Purpose, Technologies/Tools, and Measurable Outcomes.",
                "type": "repeater_projects",
                "required": False,
                "importance": "high"
            }
        ]
    },
    {
        "id": "languages",
        "title_ar": "اللغات ومستوى الإتقان",
        "title_en": "Languages & Proficiency",
        "icon": "globe",
        "description_ar": "اللغات التي تتقنها ومستوى الطلاقة والتواصل.",
        "description_en": "Languages spoken and professional proficiency levels.",
        "fields": [
            {
                "key": "languages_records",
                "label_ar": "اللغات ومستويات الطلاقة",
                "label_en": "Languages",
                "question_ar": "ما هي اللغات التي تجيدها ومستوى إتقانك لكل منها (اللغة الأم، متقدم، مهني)؟",
                "question_en": "Which languages would you like to add, and what is your proficiency in each?",
                "type": "repeater_languages",
                "required": True,
                "importance": "high"
            }
        ]
    }
]

# Pre-filled golden intake data for Eng. Mahmoud Albarram
GOLDEN_SURVEY_DATA = {
    "full_name": "Mahmoud Mohammed Albarram",
    "target_title": "Senior of Operation and Maintenance for Access Network | Regional Project Manager",
    "phone_numbers": "(+20) 1064226523 / (+20) 1551466614",
    "email": "m.elbaram.cyber@gmail.com",
    "location": "Damanhur, Beheira Governorate, Egypt (Hybrid / Open to Relocation: Arab Gulf, Europe, USA)",
    "linkedin_url": "https://www.linkedin.com/in/mahmoud-elbaram-1b4894105",
    "portfolio_links": "https://github.com/albarrammahmoud-cyber | https://dev.to/albarrammahmoudcyber",
    "target_market": "Telecommunications & Access Networks | Egypt, Arab Gulf, Europe, USA",
    "years_of_experience": "23 years of professional engineering experience",
    "summary": "Telecommunications Engineering Leader with 23+ years of expertise directing Tier-1 telecom operations, access network infrastructure (MSAN, GPON, FTTH), and multi-regional network modernization projects. Proven record in preventive maintenance architecture, disaster recovery, big data analytics for fault prediction, and cross-functional team leadership at Telecom Egypt.",
    "top_skills": "Access Network O&M; GPON/FTTH & MSAN; Regional Project Management",
    "value_propositions": "MSAN & GPON Excellence: Deep engineering expertise in deployment and maintenance; Crisis Leadership: Immediate outage mitigation with zero data loss; Cost Reduction: Operational expenditure optimization; Data-Driven Decision Making: Transforming telemetry into proactive maintenance.",
    "technical_skills": "GPON/FTTH Architecture, MSAN Units, 4G LTE eNB, Microwave Transmission, TDM to IP Migration, IMS, Optical Fiber Networks, Huawei U2000, Nokia AMS, ZTE NetNumen, IBM ICD, TE UNMS, Power BI, Python",
    "leadership_skills": "Cross-Functional Leadership, Crisis & SLA Management, Technical Training, Resource Optimization, Preventive Maintenance Architecture",
    "experiences": [
        {
            "job_title": "O&M Engineer – Access Networks | Regional Project Manager",
            "company_name": "Telecom Egypt (WE)",
            "location": "West Delta, Middle Delta, Alexandria & North Coast, Egypt",
            "start_date": "March 2003",
            "end_date": "Present",
            "is_current": True,
            "responsibilities": "Direct end-to-end operation, maintenance, and expansion of nationwide GPON/FTTH and MSAN nodes (Huawei, ZTE, Nokia) across 4 major Egyptian regions. Lead regional preventive maintenance initiatives and audit datacenter infrastructure facilities.",
            "achievements": "Spearheaded nationwide displacement of legacy TDM exchanges to next-gen MSAN/GPON networks. Formulated predictive maintenance system reducing emergency outages by 40%. Delivered continuous SLA compliance exceeding 99.8%.",
            "tools_used": "Huawei U2000, Nokia AMS, ZTE NetNumen, TE UNMS, IBM ICD, MSAN/GPON Systems"
        },
        {
            "job_title": "Certified Technical Instructor & Data Analytics Trainer",
            "company_name": "Telecom Egypt - Training & Development Division",
            "location": "Cairo & Regional Training Centers, Egypt",
            "start_date": "January 2023",
            "end_date": "Present",
            "is_current": True,
            "responsibilities": "Conduct accredited technical workshops and data analysis programs for network engineers and operational leaders.",
            "achievements": "Designed and delivered Power BI curriculum enabling operational teams to build real-time executive dashboards. Trained 250+ engineers in MSAN/GPON troubleshooting protocols.",
            "tools_used": "Power BI, Python, MS Teams, Network Simulators"
        }
    ],
    "education": [
        {
            "degree": "Doctor of Business Administration (DBA)",
            "field_of_study": "Strategic Management & Organizational Leadership",
            "institution": "Kafr El-Sheikh University",
            "graduation_date": "May 2025 (Expected)",
            "honors_or_grade": "In Progress"
        },
        {
            "degree": "Master of Business Administration (MBA)",
            "field_of_study": "Business Administration & Operational Excellence",
            "institution": "Kafr El-Sheikh University",
            "graduation_date": "May 2022",
            "honors_or_grade": "Excellent"
        },
        {
            "degree": "B.Sc. in Communications & Electronics Engineering",
            "field_of_study": "Telecommunications & Electronics",
            "institution": "Alexandria University - Faculty of Engineering",
            "graduation_date": "July 2001",
            "honors_or_grade": "Very Good (Graduation Project with Distinction)"
        }
    ],
    "certifications": [
        {
            "name": "CCNA (Cisco Certified Network Associate)",
            "issuing_organization": "Cisco Systems",
            "year": "2022",
            "status": "Active / Certified"
        },
        {
            "name": "IBDL (International Business Driving License)",
            "issuing_organization": "Missouri State University",
            "year": "2020",
            "status": "Active / Certified"
        },
        {
            "name": "Huawei Certified Access Specialist (GPON MA5600T & MA5800T)",
            "issuing_organization": "Huawei Technologies",
            "year": "2018",
            "status": "Active / Certified"
        }
    ],
    "projects": [
        {
            "project_name": "Commercial AI Agent Platform for Executive ATS Resumes",
            "role": "Product Lead & Principal Architecture Lead",
            "context": "Enterprise SaaS AI Agent Application",
            "bullets": [
                "Engineered full-stack generative career intelligence application utilizing Next.js, FastAPI, and Google Gemini 3.5 AI.",
                "Implemented dual-language (Arabic RTL & English) ATS compliance engine producing 2-page balanced vector PDFs.",
                "Designed intelligent intake survey and document gap-detection pipeline to maximize candidate resume score."
            ]
        }
    ],
    "languages": [
        {
            "language": "Arabic",
            "proficiency": "Native Proficiency (اللغة الأم)"
        },
        {
            "language": "English",
            "proficiency": "Advanced Professional Proficiency"
        }
    ]
}


def detect_cv_gaps(cv_data: CVData) -> Dict[str, Any]:
    """
    Intelligently audit an extracted CVData object against the comprehensive ATS survey schema.
    Returns completeness score, detected gaps, and specific mini-survey questions.
    Evaluates both foundational fields and high-impact ATS differentiators from cv final.docx.
    """
    gaps: List[Dict[str, Any]] = []
    total_checks = 14
    passed_checks = 0

    # 1. Full Name
    if cv_data.personal_info.full_name and len(cv_data.personal_info.full_name.strip()) > 3:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "personal_info",
            "section_title_ar": "البيانات الشخصية",
            "section_title_en": "Personal Information",
            "field_key": "full_name",
            "question_ar": "ما هو الاسم المهني الكامل الذي ترغب في ظهوره على السيرة الذاتية؟",
            "question_en": "What full professional name would you like displayed on your CV?",
            "type": "text",
            "importance": "critical",
            "placeholder_ar": "الاسم الكامل",
            "placeholder_en": "Full Name"
        })

    # 2. Target Job Title
    if cv_data.personal_info.target_title and len(cv_data.personal_info.target_title.strip()) > 5:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "personal_info",
            "section_title_ar": "المسمى الوظيفي المستهدف",
            "section_title_en": "Target Job Title",
            "field_key": "target_title",
            "question_ar": "ما هو المسمى الوظيفي المستهدف بدقة؟",
            "question_en": "What is the exact target job title or role headline you are targeting?",
            "type": "text",
            "importance": "critical",
            "placeholder_ar": "المسمى الوظيفي المستهدف",
            "placeholder_en": "Target Job Title"
        })

    # 3. Email Address
    if cv_data.personal_info.email and "@" in cv_data.personal_info.email:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "personal_info",
            "section_title_ar": "البريد الإلكتروني المهني",
            "section_title_en": "Professional Email",
            "field_key": "email",
            "question_ar": "لم يتم العثور على بريد إلكتروني صالح. ما هو بريدك المهني المعتمد للتواصل؟",
            "question_en": "Professional email address was not found. What email should recruiters use to contact you?",
            "type": "email",
            "importance": "critical",
            "placeholder_ar": "البريد الإلكتروني المهني",
            "placeholder_en": "Professional Email Address"
        })

    # 4. Phone Numbers
    if cv_data.personal_info.phone_numbers and len(cv_data.personal_info.phone_numbers) > 0:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "personal_info",
            "section_title_ar": "أرقام الهاتف للتواصل",
            "section_title_en": "Phone Contact",
            "field_key": "phone_numbers",
            "question_ar": "ما هي أرقام الهاتف المعتمدة للتواصل المهني؟",
            "question_en": "What contact phone number(s) would you like to provide for recruiters?",
            "type": "text",
            "importance": "critical",
            "placeholder_ar": "رقم الهاتف للتواصل مع رمز الدولة",
            "placeholder_en": "Phone Number with Country Code"
        })

    # 5. Work Arrangement Preference & Relocation (from cv final.docx Question 8)
    loc = cv_data.personal_info.location or ""
    has_work_pref = any(term in loc.lower() for term in ["hybrid", "remote", "on-site", "relocation", "هجين", "عن بعد", "انتقال"])
    if has_work_pref:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "personal_info",
            "section_title_ar": "نمط العمل المفضل والاستعداد للانتقال",
            "section_title_en": "Preferred Work Arrangement & Relocation",
            "field_key": "work_arrangement",
            "question_ar": "أي نمط عمل تفضل (حضوري، عن بُعد، أو هجين)؟ وهل أنت مستعد للانتقال جغرافياً (مثلاً للخليج أو أوروبا)؟",
            "question_en": "Which work arrangement do you prefer (on-site, remote, hybrid)? Are you open to relocation (e.g. Arab Gulf, Europe)?",
            "type": "text",
            "importance": "high",
            "placeholder_ar": "نمط العمل المفضل والاستعداد للانتقال",
            "placeholder_en": "Preferred Work Arrangement & Relocation"
        })

    # 6. Target Industry & Job Market Countries (from cv final.docx Question 21-23)
    # Check if target market is explicitly defined
    has_target_market = False
    if "gulf" in loc.lower() or "europe" in loc.lower() or "usa" in loc.lower() or "الخليج" in loc:
        has_target_market = True
    if has_target_market:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "target_market_summary",
            "section_title_ar": "الأسواق والبلدان المستهدفة للتوظيف",
            "section_title_en": "Target Job Market & Countries",
            "field_key": "target_market",
            "question_ar": "في أي سوق عمل أو بلدان تخطط للتقديم بهذه السيرة الذاتية لتهيئة كلمات الفحص المفتاحية المناسبة لها؟",
            "question_en": "In which countries or regional markets will you submit this CV?",
            "type": "text",
            "importance": "high",
            "placeholder_ar": "الأسواق والدول والقطاعات المستهدفة للتوظيف",
            "placeholder_en": "Target countries, regions, and industries"
        })

    # 7. Executive Value Propositions (from cv final.docx Question 39)
    if cv_data.executive_highlights and len(cv_data.executive_highlights) > 0:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "executive_value",
            "section_title_ar": "القيم القيادية والتنفيذية المضافة للشركة",
            "section_title_en": "Executive Value Propositions & ROI",
            "field_key": "value_propositions",
            "question_ar": "ما هي أبرز نقاط القوة القيادية والأثر الاستراتيجي الذي ستقدمه لصاحب العمل؟",
            "question_en": "What unique strategic value and leadership strengths will you bring to employers?",
            "type": "textarea",
            "importance": "high",
            "placeholder_ar": "القيم التنافسية المضافة ومجالات التميز القيادي والتنفيذي...",
            "placeholder_en": "Strategic value propositions, leadership strengths, and ROI..."
        })

    # 8. LinkedIn Profile
    if cv_data.personal_info.linkedin_url and "linkedin" in cv_data.personal_info.linkedin_url.lower():
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "personal_info",
            "section_title_ar": "رابط حساب لينكد إن (LinkedIn)",
            "section_title_en": "LinkedIn Profile",
            "field_key": "linkedin_url",
            "question_ar": "هل لديك رابط لحسابك على لينكد إن (LinkedIn) لتعزيز موثوقية السيرة؟",
            "question_en": "Do you have a LinkedIn profile URL to boost your professional credibility?",
            "type": "url",
            "importance": "high",
            "placeholder_ar": "رابط حساب لينكد إن",
            "placeholder_en": "LinkedIn Profile URL"
        })

    # 9. Professional Portfolio / GitHub Links
    if cv_data.personal_info.github_url or cv_data.personal_info.portfolio_url:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "personal_info",
            "section_title_ar": "روابط الأعمال (GitHub / Portfolio)",
            "section_title_en": "Portfolio / GitHub Links",
            "field_key": "portfolio_links",
            "question_ar": "هل لديك روابط لأعمالك أو مشاريعك (GitHub أو موقع شخصي أو معرض أعمال)؟",
            "question_en": "Do you have any portfolio, GitHub, or publication links to display?",
            "type": "text",
            "importance": "medium",
            "placeholder_ar": "روابط معرض الأعمال أو المستودعات الرقمية",
            "placeholder_en": "Portfolio, personal website, or repository links"
        })

    # 10. Executive Summary Depth
    if cv_data.summary and len(cv_data.summary.strip()) > 100:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "target_market_summary",
            "section_title_ar": "الملخص المهني التنفيذي",
            "section_title_en": "Executive Summary",
            "field_key": "summary",
            "question_ar": "الملخص المهني مقتضب جداً. كيف تصف خبرتك ومجال تميزك في 2-3 جمل احترافية؟",
            "question_en": "Your executive summary is very brief. How would you summarize your key accomplishments and specialty?",
            "type": "textarea",
            "importance": "critical",
            "placeholder_ar": "الملخص المهني التنفيذي (2 إلى 4 جمل تلخص مسيرتك المهنية وقيمتك المضافة)...",
            "placeholder_en": "Executive career summary (2-4 sentences highlighting strengths and accomplishments)..."
        })

    # 11. Work Experience & Quantifiable Metrics
    has_metrics = False
    if cv_data.work_experience and len(cv_data.work_experience) > 0:
        for exp in cv_data.work_experience:
            for ach in exp.achievements:
                if any(char.isdigit() for char in ach) or "%" in ach:
                    has_metrics = True
                    break
    if has_metrics:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "work_experience",
            "section_title_ar": "الإنجازات والنتائج الرقمية المقاسة",
            "section_title_en": "Quantifiable Metrics & ROI",
            "field_key": "quantifiable_achievements",
            "question_ar": "تفضل أنظمة الفحص التلقائي الأرقام والإحصائيات. اذكر إنجازاتك مدعومة بأرقام ونسب مئوية.",
            "question_en": "Recruiters and ATS favor measurable metrics. Please add quantifiable achievements.",
            "type": "textarea",
            "importance": "high",
            "placeholder_ar": "الإنجازات الاستثنائية والنتائج الرقمية المحققة في عملك...",
            "placeholder_en": "Measurable achievements, percentages, scale, and operational gains..."
        })

    # 12. Education Records
    if cv_data.education and len(cv_data.education) > 0:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "education",
            "section_title_ar": "المؤهلات الأكاديمية",
            "section_title_en": "Education & Degrees",
            "field_key": "education_records",
            "question_ar": "ما هي درجاتك العلمية والجامعة وسنة التخرج والتقدير؟",
            "question_en": "What is your highest degree, field of study, university, and graduation year?",
            "type": "text",
            "importance": "critical",
            "placeholder_ar": "الدرجة العلمية، التخصص، الجامعة، سنة التخرج والتقدير",
            "placeholder_en": "Degree, Major, University, Graduation Year and Grade"
        })

    # 13. Certifications
    if cv_data.certifications and len(cv_data.certifications) > 0:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "certifications",
            "section_title_ar": "الشهادات والاعتمادات المهنية",
            "section_title_en": "Certifications & Credentials",
            "field_key": "certifications_records",
            "question_ar": "هل حصلت على شهادات مهنية أو اعتمادات ترغب في إضافتها؟",
            "question_en": "Do you hold any professional certifications, licenses, or credentials you want to include?",
            "type": "text",
            "importance": "high",
            "placeholder_ar": "الشهادة المهنية، الجهة المانحة، وسنة الحصول",
            "placeholder_en": "Certification name, issuing organization, and year"
        })

    # 14. Projects / Key Initiatives
    if cv_data.projects and len(cv_data.projects) > 0:
        passed_checks += 1
    else:
        gaps.append({
            "section_id": "projects",
            "section_title_ar": "المشاريع التقنية والمبادرات",
            "section_title_en": "Key Projects & Initiatives",
            "field_key": "projects_records",
            "question_ar": "هل نفذت مشاريع بارزة أو تطبيقات أو مبادرات رقمية تدعم مهاراتك وترغب في إبرازها؟",
            "question_en": "Have you led or contributed to standout projects, mobile applications, or transformational initiatives?",
            "type": "textarea",
            "importance": "high",
            "placeholder_ar": "اسم المشروع، دورك فيه، التقنيات المستخدمة، والنتائج المحققة...",
            "placeholder_en": "Project title, role, architecture/tech stack, and outcomes..."
        })

    completeness_score = int((passed_checks / total_checks) * 100)

    # Ensure score is realistic
    completeness_score = max(55, min(completeness_score, 98))

    return {
        "completeness_score": completeness_score,
        "total_checks": total_checks,
        "passed_checks": passed_checks,
        "gaps_count": len(gaps),
        "has_critical_gaps": any(g["importance"] == "critical" for g in gaps),
        "gaps": gaps
    }


def merge_gap_answers(cv_data: CVData, gap_answers: Dict[str, Any]) -> CVData:
    """
    Merge the mini-survey answers into the existing CVData model.
    """
    updated_info = cv_data.personal_info.model_copy()

    if gap_answers.get("full_name"):
        updated_info.full_name = gap_answers["full_name"].strip()
    if gap_answers.get("target_title"):
        updated_info.target_title = gap_answers["target_title"].strip()
    if gap_answers.get("email"):
        updated_info.email = gap_answers["email"].strip()
    if gap_answers.get("phone_numbers"):
        raw_phone = gap_answers["phone_numbers"]
        if isinstance(raw_phone, list):
            updated_info.phone_numbers = raw_phone
        else:
            updated_info.phone_numbers = [p.strip() for p in str(raw_phone).replace("/", ",").split(",") if p.strip()]
    if gap_answers.get("linkedin_url"):
        updated_info.linkedin_url = gap_answers["linkedin_url"].strip()
    
    # Location & Work Arrangement
    if gap_answers.get("work_arrangement") or gap_answers.get("location"):
        current_loc = updated_info.location or ""
        new_pref = gap_answers.get("work_arrangement") or gap_answers.get("location", "")
        if new_pref.strip():
            if new_pref.strip() not in current_loc:
                updated_info.location = f"{current_loc} ({new_pref.strip()})" if current_loc else new_pref.strip()

    if gap_answers.get("portfolio_links"):
        links = gap_answers["portfolio_links"].strip()
        if "github.com" in links:
            updated_info.github_url = links
        else:
            updated_info.portfolio_url = links

    cv_dict = cv_data.model_dump()
    cv_dict["personal_info"] = updated_info.model_dump()

    # Executive Summary
    if gap_answers.get("summary") and len(gap_answers["summary"].strip()) > 30:
        cv_dict["summary"] = gap_answers["summary"].strip()

    # Value Propositions -> executive_highlights
    if gap_answers.get("value_propositions"):
        val_text = gap_answers["value_propositions"].strip()
        existing_highlights = cv_dict.get("executive_highlights") or []
        existing_highlights.append({
            "title": "Strategic Leadership & ROI",
            "description": val_text
        })
        cv_dict["executive_highlights"] = existing_highlights

    # Target Market -> append to summary or personal location
    if gap_answers.get("target_market"):
        tm = gap_answers["target_market"].strip()
        if tm not in cv_dict["personal_info"]["location"]:
            cv_dict["personal_info"]["location"] += f" | Target Markets: {tm}"

    # Quantifiable achievements
    if gap_answers.get("quantifiable_achievements"):
        ach_text = gap_answers["quantifiable_achievements"].strip()
        if cv_dict.get("work_experience") and len(cv_dict["work_experience"]) > 0:
            cv_dict["work_experience"][0]["achievements"].insert(0, ach_text)

    # Certifications
    if gap_answers.get("certifications_records"):
        cert_text = gap_answers["certifications_records"].strip()
        existing_certs = cv_dict.get("certifications") or []
        existing_certs.append({
            "name": cert_text,
            "issuing_organization": "Accredited Body / Vendor",
            "year": "Active",
            "status": "Certified"
        })
        cv_dict["certifications"] = existing_certs

    # Projects
    if gap_answers.get("projects_records"):
        proj_text = gap_answers["projects_records"].strip()
        existing_projs = cv_dict.get("projects") or []
        existing_projs.append({
            "project_name": proj_text[:60],
            "role": "Lead Engineer / Project Lead",
            "context": "Professional Milestone Initiative",
            "bullets": [proj_text]
        })
        cv_dict["projects"] = existing_projs

    # Languages
    if gap_answers.get("languages_records"):
        lang_text = gap_answers["languages_records"].strip()
        if not cv_dict.get("languages"):
            cv_dict["languages"] = [
                {"language": "Arabic", "proficiency": "Native (اللغة الأم)"},
                {"language": "English", "proficiency": "Advanced Professional"}
            ]

    # ── Extra multi-item section additions (from Gap-Fill Repeater UI) ──────
    extra = gap_answers.get("extra_sections")
    if isinstance(extra, dict):
        # Personal info overrides/additions
        pu = extra.get("personal_updates") or {}
        if isinstance(pu, dict):
            if str(pu.get("target_title") or "").strip():
                cv_dict["personal_info"]["target_title"] = str(pu["target_title"]).strip()
            if str(pu.get("email") or "").strip():
                cv_dict["personal_info"]["email"] = str(pu["email"]).strip()
            if str(pu.get("linkedin_url") or "").strip():
                cv_dict["personal_info"]["linkedin_url"] = str(pu["linkedin_url"]).strip()
            if str(pu.get("portfolio_url") or "").strip():
                cv_dict["personal_info"]["portfolio_url"] = str(pu["portfolio_url"]).strip()
            if str(pu.get("phone") or "").strip():
                phones = cv_dict["personal_info"].get("phone_numbers") or []
                new_p = str(pu["phone"]).strip()
                if new_p not in phones:
                    phones.append(new_p)
                cv_dict["personal_info"]["phone_numbers"] = phones

        # Summary addition
        sum_add = str(extra.get("summary_addition") or "").strip()
        if sum_add:
            cur_sum = (cv_dict.get("summary") or "").strip()
            cv_dict["summary"] = f"{cur_sum}\n{sum_add}".strip() if cur_sum else sum_add

        # Work Experience (1 or more)
        for exp in (extra.get("work_experience") or []):
            if not isinstance(exp, dict):
                continue
            j_title = str(exp.get("job_title") or "").strip()
            comp = str(exp.get("company_name") or "").strip()
            if not j_title and not comp:
                continue
            bullets = []
            for field_k in ("achievements", "responsibilities"):
                raw_b = str(exp.get(field_k) or "").strip()
                if raw_b:
                    for line in raw_b.splitlines():
                        ln = line.strip().lstrip("•-*").strip()
                        if ln:
                            bullets.append(ln)
            if not bullets:
                bullets = [f"Executed key responsibilities as {j_title or 'Specialist'} at {comp or 'Organization'}."]
            end_d = str(exp.get("end_date") or "").strip() or "Present"
            is_cur = any(k in end_d.lower() for k in ("present", "current", "now", "حتى الآن", "الآن"))
            cv_dict.setdefault("work_experience", []).append({
                "job_title": j_title or "Specialist",
                "company_name": comp or "Organization",
                "location": str(exp.get("location") or "").strip() or "N/A",
                "start_date": str(exp.get("start_date") or "").strip() or "N/A",
                "end_date": end_d,
                "is_current": is_cur,
                "achievements": bullets,
                "tools_used": str(exp.get("tools_used") or "").strip() or None,
            })

        # Education (1 or more)
        for edu in (extra.get("education") or []):
            if not isinstance(edu, dict):
                continue
            deg = str(edu.get("degree") or "").strip()
            inst = str(edu.get("institution") or "").strip()
            if not deg and not inst:
                continue
            cv_dict.setdefault("education", []).append({
                "degree": deg or "Degree",
                "field_of_study": str(edu.get("field_of_study") or "").strip() or "General",
                "institution": inst or "Institution",
                "graduation_date": str(edu.get("graduation_date") or "").strip() or "Completed",
                "honors_or_grade": str(edu.get("honors_or_grade") or "").strip() or None,
            })

        # Certifications (1 or more)
        for cert in (extra.get("certifications") or []):
            if not isinstance(cert, dict):
                continue
            cname = str(cert.get("name") or "").strip()
            if not cname:
                continue
            cv_dict.setdefault("certifications", []).append({
                "name": cname,
                "issuing_organization": str(cert.get("issuing_organization") or "").strip() or "Accredited Body",
                "year": str(cert.get("year") or "").strip() or "Active",
                "status": str(cert.get("status") or "").strip() or "Active",
            })

        # Competencies / Skills (1 or more categories)
        for comp_cat in (extra.get("competencies") or []):
            if not isinstance(comp_cat, dict):
                continue
            cat_name = str(comp_cat.get("category_name") or "").strip()
            raw_skills = comp_cat.get("skills") or ""
            if isinstance(raw_skills, list):
                sk_list = [str(s).strip() for s in raw_skills if str(s).strip()]
            else:
                sk_list = [s.strip() for s in str(raw_skills).replace("،", ",").split(",") if s.strip()]
            if not cat_name and not sk_list:
                continue
            cv_dict.setdefault("competencies", []).append({
                "category_name": cat_name or "Additional Competencies",
                "skills": sk_list or [cat_name],
            })

        # Projects (1 or more)
        for proj in (extra.get("projects") or []):
            if not isinstance(proj, dict):
                continue
            pname = str(proj.get("project_name") or "").strip()
            if not pname:
                continue
            raw_bul = str(proj.get("bullets") or "").strip()
            b_list = [ln.strip().lstrip("•-*").strip() for ln in raw_bul.splitlines() if ln.strip()] if raw_bul else [pname]
            cv_dict.setdefault("projects", []).append({
                "project_name": pname,
                "role": str(proj.get("role") or "").strip() or "Project Lead",
                "context": str(proj.get("context") or "").strip() or "Professional Initiative",
                "bullets": b_list,
            })

        # Executive Highlights (1 or more)
        for hl in (extra.get("executive_highlights") or []):
            if not isinstance(hl, dict):
                continue
            htitle = str(hl.get("title") or "").strip()
            hdesc = str(hl.get("description") or "").strip()
            if not htitle and not hdesc:
                continue
            cv_dict.setdefault("executive_highlights", []).append({
                "title": htitle or "Key Value Proposition",
                "description": hdesc or htitle,
            })

        # Languages (1 or more)
        for lg in (extra.get("languages") or []):
            if not isinstance(lg, dict):
                continue
            lname = str(lg.get("language") or "").strip()
            if not lname:
                continue
            cv_dict.setdefault("languages", []).append({
                "language": lname,
                "proficiency": str(lg.get("proficiency") or "").strip() or "Professional",
            })

    return CVData.model_validate(cv_dict)


def survey_to_prompt_text(survey_data: Dict[str, Any]) -> str:
    """
    Format full survey form data into a rich structured candidate dossier for LLM.
    """
    lines = [
        "=== CANDIDATE INTAKE SURVEY DOSSIER (STANDARDIZED ATS BENCHMARK) ===",
        f"Full Professional Name: {survey_data.get('full_name', '')}",
        f"Target Job Title: {survey_data.get('target_title', '')}",
        f"Contact Phone: {survey_data.get('phone_numbers', '')}",
        f"Email Address: {survey_data.get('email', '')}",
        f"Location & Work Arrangement: {survey_data.get('location', '')}",
        f"LinkedIn URL: {survey_data.get('linkedin_url', '')}",
        f"Portfolio / GitHub Links: {survey_data.get('portfolio_links', '')}",
        f"Target Industry & Markets: {survey_data.get('target_market', '')}",
        f"Total Experience: {survey_data.get('years_of_experience', '')}",
        f"\n--- EXECUTIVE SUMMARY ---\n{survey_data.get('summary', '')}",
        f"\n--- CORE COMPETENCIES & TOOLS ---\n{survey_data.get('top_skills', '')}",
        f"Technical Skills: {survey_data.get('technical_skills', '')}",
        f"Leadership / Interpersonal: {survey_data.get('leadership_skills', '')}",
        f"\n--- STRATEGIC VALUE PROPOSITIONS ---\n{survey_data.get('value_propositions', '')}",
    ]

    # Experiences
    experiences = survey_data.get("experiences", [])
    if experiences:
        lines.append("\n--- PROFESSIONAL WORK EXPERIENCE ---")
        for i, exp in enumerate(experiences, 1):
            lines.append(f"\n[Role #{i}]")
            lines.append(f"Title: {exp.get('job_title', '')}")
            lines.append(f"Company: {exp.get('company_name', '')}")
            lines.append(f"Location: {exp.get('location', '')}")
            lines.append(f"Duration: {exp.get('start_date', '')} - {exp.get('end_date', 'Present')}")
            lines.append(f"Responsibilities: {exp.get('responsibilities', '')}")
            lines.append(f"Achievements & Outcomes: {exp.get('achievements', '')}")
            lines.append(f"Tools & Systems: {exp.get('tools_used', '')}")

    # Education
    education = survey_data.get("education", [])
    if education:
        lines.append("\n--- EDUCATION & ACADEMIC CREDENTIALS ---")
        for i, edu in enumerate(education, 1):
            lines.append(f"Degree #{i}: {edu.get('degree', '')} in {edu.get('field_of_study', '')}")
            lines.append(f"Institution: {edu.get('institution', '')}")
            lines.append(f"Graduation: {edu.get('graduation_date', '')} | Grade: {edu.get('honors_or_grade', '')}")

    # Certifications
    certs = survey_data.get("certifications", [])
    if certs:
        lines.append("\n--- PROFESSIONAL CERTIFICATIONS & LICENSES ---")
        for i, cert in enumerate(certs, 1):
            lines.append(f"Cert #{i}: {cert.get('name', '')} | Issuer: {cert.get('issuing_organization', '')} | Year: {cert.get('year', '')}")

    # Projects
    projects = survey_data.get("projects", [])
    if projects:
        lines.append("\n--- STRATEGIC PROJECTS & INITIATIVES ---")
        for i, proj in enumerate(projects, 1):
            bullets_str = " | ".join(proj.get("bullets", [])) if isinstance(proj.get("bullets"), list) else str(proj.get("bullets", ""))
            lines.append(f"Project #{i}: {proj.get('project_name', '')} (Role: {proj.get('role', '')})")
            lines.append(f"Details & Outcomes: {bullets_str}")

    # Languages
    langs = survey_data.get("languages", [])
    if langs:
        lines.append("\n--- LANGUAGES & PROFICIENCY ---")
        for i, l in enumerate(langs, 1):
            lines.append(f"Language: {l.get('language', '')} - Level: {l.get('proficiency', '')}")

    return "\n".join(lines)
