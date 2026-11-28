# -*- coding: utf-8 -*-
"""
Perfect 2-Page ATS-Compliant Executive Resumes in English and Arabic for Mahmoud Mohammed Albarram
"""

import os
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
import fitz

html_en = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Mahmoud Mohammed Albarram - Resume</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    @page {
      size: A4;
      margin: 11mm 15mm;
    }
    
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }
    
    body {
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      color: #1e293b;
      background-color: #ffffff;
      line-height: 1.42;
      font-size: 9.3pt;
      -webkit-font-smoothing: antialiased;
    }
    
    a {
      color: #1d4ed8;
      text-decoration: none;
    }
    
    .header {
      text-align: center;
      padding-bottom: 9px;
      border-bottom: 2px solid #0f2942;
      margin-bottom: 9px;
    }
    
    .name {
      font-size: 21pt;
      font-weight: 800;
      color: #0f172a;
      letter-spacing: -0.3px;
      text-transform: uppercase;
      margin-bottom: 3px;
    }
    
    .headline {
      font-size: 10.5pt;
      font-weight: 700;
      color: #1e40af;
      margin-bottom: 5px;
      letter-spacing: 0.1px;
    }
    
    .contact-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      align-items: center;
      gap: 11px;
      font-size: 8.8pt;
      color: #475569;
    }
    
    .contact-item {
      display: inline-flex;
      align-items: center;
      gap: 3px;
    }
    
    .contact-bar span.bullet {
      color: #94a3b8;
    }

    .section {
      margin-bottom: 9px;
    }

    .section-title {
      font-size: 10.2pt;
      font-weight: 700;
      color: #0f2942;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      border-bottom: 1.5px solid #cbd5e1;
      padding-bottom: 2px;
      margin-bottom: 6px;
      break-after: avoid;
    }

    .summary-text {
      text-align: justify;
      color: #334155;
      font-size: 9.1pt;
      line-height: 1.44;
    }

    .competencies-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 5px 16px;
      font-size: 8.9pt;
    }

    .comp-item {
      color: #334155;
      line-height: 1.38;
    }

    .comp-item strong {
      color: #0f172a;
    }

    .experience-block {
      margin-bottom: 8px;
    }

    .role-header {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 2px;
      break-after: avoid;
    }

    .role-title {
      font-size: 10pt;
      font-weight: 700;
      color: #0f172a;
    }

    .role-dates {
      font-size: 8.9pt;
      font-weight: 600;
      color: #1e40af;
      white-space: nowrap;
    }

    .company-sub {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      font-size: 9.1pt;
      font-weight: 600;
      color: #475569;
      margin-bottom: 4px;
      break-after: avoid;
    }

    .company-location {
      font-size: 8.7pt;
      font-weight: 400;
      color: #64748b;
    }

    ul.bullet-list {
      list-style-type: none;
      padding-left: 0;
    }

    ul.bullet-list li {
      position: relative;
      padding-left: 14px;
      margin-bottom: 3px;
      color: #334155;
      font-size: 8.95pt;
      line-height: 1.4;
      text-align: justify;
      break-inside: avoid;
    }

    ul.bullet-list li::before {
      content: "▪";
      position: absolute;
      left: 0;
      color: #2563eb;
      font-size: 9pt;
      top: -0.5px;
    }

    .tech-used {
      font-size: 8.6pt;
      color: #475569;
      margin-top: 4px;
      padding-left: 14px;
      break-inside: avoid;
    }

    .tech-used strong {
      color: #0f172a;
    }

    .page-break {
      page-break-before: always;
      break-before: page;
    }

    .edu-item {
      margin-bottom: 5px;
      break-inside: avoid;
    }

    .item-row {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
    }

    .item-title {
      font-weight: 700;
      color: #0f172a;
      font-size: 9.3pt;
    }

    .item-sub {
      font-size: 8.7pt;
      color: #475569;
    }

    .item-date {
      font-size: 8.7pt;
      font-weight: 600;
      color: #1e40af;
      white-space: nowrap;
    }

    .cert-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 5px 16px;
      font-size: 8.8pt;
    }

    .highlights-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 5px 16px;
      font-size: 8.8pt;
    }

    .highlight-box {
      color: #334155;
      line-height: 1.38;
    }

    .highlight-box strong {
      color: #0f172a;
    }

    .languages-bar {
      display: flex;
      gap: 28px;
      font-size: 9pt;
      color: #334155;
    }

    .languages-bar span strong {
      color: #0f172a;
    }
  </style>
</head>
<body>

  <!-- ================= PAGE 1 ================= -->
  <!-- HEADER -->
  <header class="header">
    <h1 class="name">Mahmoud Mohammed Albarram</h1>
    <div class="headline">Senior Access Network Operations & Maintenance Engineer | Regional Project Manager</div>
    <div class="contact-bar">
      <div class="contact-item">📍 Damanhur, Beheira, Egypt (Open to Hybrid / Relocation: Arab Gulf, Europe, USA)</div>
      <span class="bullet">•</span>
      <div class="contact-item">📞 (+20) 1064226523 / (+20) 1551466614</div>
      <span class="bullet">•</span>
      <div class="contact-item">🔗 <a href="https://www.linkedin.com/in/mahmoud-elbaram-1b4894105/">linkedin.com/in/mahmoud-elbaram</a></div>
      <span class="bullet">•</span>
      <div class="contact-item">💻 <a href="https://github.com/albarrammahmoud-cyber">github.com/albarrammahmoud-cyber</a></div>
      <span class="bullet">•</span>
      <div class="contact-item">📝 <a href="https://dev.to/albarrammahmoudcyber">dev.to/albarrammahmoudcyber</a></div>
    </div>
  </header>

  <!-- PROFESSIONAL SUMMARY -->
  <section class="section">
    <h2 class="section-title">Professional Summary</h2>
    <p class="summary-text">
      Accomplished <strong>Telecommunications Engineering Leader with 23+ years</strong> of dedicated expertise in Access Network Operations & Maintenance (O&M), Network Operations Center (NOC) governance, and multi-vendor infrastructure lifecycle management. Demonstrated track record leading large-scale deployment and field operations of <strong>MSAN, GPON/FTTH, 4G LTE eNodeB, Microwave, IMS, and TDM</strong> systems across high-density regional territories (Alexandria, North Coast, West Delta, and Middle Delta). Proven success spearheading legacy exchange displacement, engineering intelligent predictive maintenance systems, reducing OPEX through big data telemetry, and sustaining world-class Service Level Agreements (SLAs). Executive mindset combining deep engineering acumen with advanced corporate business administration (<strong>DBA Candidate, MBA</strong>), certified corporate training expertise, and technical leadership across Telecom Egypt strategic committees.
    </p>
  </section>

  <!-- CORE COMPETENCIES -->
  <section class="section">
    <h2 class="section-title">Core Competencies & Technical Skills</h2>
    <div class="competencies-grid">
      <div class="comp-item"><strong>Access Technologies:</strong> GPON (FTTH), MSAN, FTTx, 4G LTE eNodeB, Microwave, Wi-Fi, Wi-MAX, IMS, TDM, ODN</div>
      <div class="comp-item"><strong>Network Management (NMS/EMS):</strong> Huawei U2000, NCM, Nokia AMS, ZTE NetNumen, TE UNMS, IBM ICD (Tivoli)</div>
      <div class="comp-item"><strong>Hardware Platforms:</strong> Huawei MA5600T / MA5800T, ZTE & Nokia MSAN/GPON, Cisco Routers/Switches</div>
      <div class="comp-item"><strong>Operations & Reliability:</strong> Predictive Maintenance, SLA Management, Crisis Response, Fault Isolation, RCA</div>
      <div class="comp-item"><strong>Project & Strategy:</strong> Regional PM, Infrastructure Auditing, CAPEX/OPEX Reduction, Resource Optimization</div>
      <div class="comp-item"><strong>Data Analytics & Software:</strong> Power BI, Big Data Operational Analytics, KPI Dashboards, Next.js, TypeScript, Supabase</div>
    </div>
  </section>

  <!-- PROFESSIONAL EXPERIENCE - ROLE 1 -->
  <section class="section">
    <h2 class="section-title">Professional Experience</h2>

    <div class="experience-block">
      <div class="role-header">
        <span class="role-title">Senior Access Networks O&M Engineer & Regional Project Manager</span>
        <span class="role-dates">March 2003 – Present</span>
      </div>
      <div class="company-sub">
        <span>Telecom Egypt (WE)</span>
        <span class="company-location">Alexandria, North Coast, West Delta & Middle Delta, Egypt</span>
      </div>
      <ul class="bullet-list">
        <li><strong>Regional O&M Leadership:</strong> Direct mission-critical operations and maintenance for multi-vendor access networks (Huawei, ZTE, Nokia) across four key regional territories, maintaining high availability for enterprise and residential customer segments.</li>
        <li><strong>TDM to MSAN/GPON Migration:</strong> Architected and executed nationwide modernization projects displacing legacy TDM copper exchanges with advanced MSAN cabinets and ultra-fast GPON/FTTH networks, drastically upgrading bandwidth capacity.</li>
        <li><strong>Predictive Maintenance Framework:</strong> Formulated and deployed a proactive predictive maintenance model for hundreds of MSAN cabinets, transforming maintenance from reactive repairs to predictive health analysis and decreasing network outages.</li>
        <li><strong>SLA & Crisis Management:</strong> Enforced rigorous Service Level Agreements across voice and broadband domains (Access, TDM, IMS Core); orchestrated emergency intervention protocols during core outages, guaranteeing operational continuity and zero critical data loss.</li>
        <li><strong>Cost Optimization & Big Data:</strong> Utilized Big Data analytics to monitor telemetry, isolate recurring technical bottlenecks, and streamline operational expenditures (OPEX) while maximizing physical network asset efficiency.</li>
        <li><strong>Infrastructure & Data Center Audits:</strong> Supervised technical facility audits across regional data centers, power systems, and telecom rooms to ensure total compliance with international safety and performance criteria.</li>
        <li><strong>National Technical Committee Member:</strong> Active member of Telecom Egypt's strategic internal technical committees, contributing to technical specifications, procurement evaluations, and operational procedure standardizations.</li>
      </ul>
      <div class="tech-used">
        <strong>Tools & Systems:</strong> Huawei U2000, NCM; Nokia AMS; ZTE NetNumen; TE UNMS; IBM ICD; Huawei MA5600T/MA5800T, ZTE, Nokia Access Systems.
      </div>
    </div>
  </section>

  <!-- ================= PAGE 2 ================= -->
  <div class="page-break"></div>

  <!-- PROFESSIONAL EXPERIENCE - ROLE 2 -->
  <section class="section" style="margin-top: 2px;">
    <h2 class="section-title">Professional Experience (Continued)</h2>

    <div class="experience-block">
      <div class="role-header">
        <span class="role-title">Certified Corporate Trainer – Data Analysis & Access Systems</span>
        <span class="role-dates">2023 – Present</span>
      </div>
      <div class="company-sub">
        <span>Telecom Egypt (Training & Development Division)</span>
        <span class="company-location">Egypt</span>
      </div>
      <ul class="bullet-list">
        <li><strong>Data Analysis with Power BI:</strong> Developed and led advanced corporate training programs teaching telecom managers and engineers how to transform raw network data into actionable visual dashboards and data-driven operational decisions.</li>
        <li><strong>MSAN & GPON Technical Workshops:</strong> Delivered specialized hands-on technical workshops on installation, fiber splicing, commissioning, and deep diagnostic fault-clearing across Huawei, ZTE, and Nokia equipment.</li>
        <li><strong>NMS & EMS Software Enablement:</strong> Mentored junior and mid-level engineers on utilizing management software for real-time alarm correlation, performance metric collection, and expedited incident resolution.</li>
      </ul>
      <div class="tech-used">
        <strong>Platforms & Methods:</strong> Microsoft Power BI, Interactive Performance Dashboards, Microsoft Teams, Zoom, Virtual Labs.
      </div>
    </div>
  </section>

  <!-- KEY TECHNICAL PROJECTS -->
  <section class="section">
    <h2 class="section-title">Key Technical & Digital Projects</h2>
    <div class="experience-block">
      <div class="role-header">
        <span class="role-title">Commercial AI Agent Platform for Career Intelligence & ATS Optimization</span>
        <span class="role-dates">Project Owner & Product Lead</span>
      </div>
      <div class="company-sub">
        <span>Independent Production Innovation</span>
        <span class="company-location">Live Web Application</span>
      </div>
      <ul class="bullet-list">
        <li>Spearheaded product architecture and development of an intelligent career suite featuring automated ATS compatibility evaluation, resume enhancement, AI interview simulation, and LinkedIn profile optimization.</li>
        <li>Engineered a robust, scalable architecture using Next.js App Router, TypeScript, React, Supabase database storage, and OpenAI API for context-aware career fact extraction.</li>
        <li>Implemented multi-format parsing and exporting pipelines (PDF / DOCX) with native bilingual support (English LTR and Arabic RTL localization).</li>
      </ul>
    </div>
  </section>

  <!-- EDUCATION -->
  <section class="section">
    <h2 class="section-title">Education</h2>
    <div class="edu-item">
      <div class="item-row">
        <span class="item-title">Doctor of Business Administration (DBA)</span>
        <span class="item-date">Expected May 2025</span>
      </div>
      <div class="item-sub">Kafr El-Sheikh University, Faculty of Commerce — Strategic Management & Corporate Governance</div>
    </div>
    <div class="edu-item">
      <div class="item-row">
        <span class="item-title">Master of Business Administration (MBA)</span>
        <span class="item-date">May 2022</span>
      </div>
      <div class="item-sub">Kafr El-Sheikh University, Faculty of Commerce — Business Administration & Operations Management</div>
    </div>
    <div class="edu-item">
      <div class="item-row">
        <span class="item-title">B.Sc. in Communications & Electronics Engineering</span>
        <span class="item-date">July 2001</span>
      </div>
      <div class="item-sub">Alexandria University, Faculty of Engineering — Grade: Very Good (High Honors)</div>
    </div>
  </section>

  <!-- CERTIFICATIONS & LICENSES -->
  <section class="section">
    <h2 class="section-title">Certifications & Professional Credentials</h2>
    <div class="cert-grid">
      <div class="comp-item"><strong>CCNA (Cisco Certified Network Associate):</strong> Cisco Systems (2022, Active)</div>
      <div class="comp-item"><strong>IBDL (International Business Driving License):</strong> Missouri State University (2020, Active)</div>
      <div class="comp-item"><strong>Huawei GPON MA5600T & MA5800T Specialist:</strong> Huawei Technologies (2018, Active)</div>
      <div class="comp-item"><strong>Certified Corporate Trainer (Data Analysis & Telecom):</strong> Telecom Egypt T&D (2023, Active)</div>
    </div>
  </section>

  <!-- EXECUTIVE VALUE PROPOSITIONS -->
  <section class="section">
    <h2 class="section-title">Executive Leadership & Operational Highlights</h2>
    <div class="highlights-grid">
      <div class="highlight-box"><strong>Crisis & Outage Mastery:</strong> Proven agility in designing contingency architectures and emergency protocols that preserve operational integrity during critical core outages.</div>
      <div class="highlight-box"><strong>Bridging Engineering & Business:</strong> Rare dual-strength combining 23 years of physical network engineering with doctoral-level strategic management and financial OPEX control.</div>
    </div>
  </section>

  <!-- LANGUAGES -->
  <section class="section">
    <h2 class="section-title">Languages</h2>
    <div class="languages-bar">
      <span><strong>Arabic:</strong> Native Proficiency (اللغة الأم)</span>
      <span><strong>English:</strong> Advanced / Full Professional Working Proficiency</span>
    </div>
  </section>

</body>
</html>
"""

html_ar = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>محمود محمد البرام - السيرة الذاتية المهنية</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&family=Readex+Pro:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    @page {
      size: A4;
      margin: 11mm 15mm;
    }
    
    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }
    
    body {
      font-family: 'Cairo', 'Readex Pro', 'Segoe UI', Tahoma, Arial, sans-serif;
      color: #1e293b;
      background-color: #ffffff;
      line-height: 1.48;
      font-size: 9.3pt;
      -webkit-font-smoothing: antialiased;
      direction: rtl;
      text-align: right;
    }
    
    a {
      color: #1d4ed8;
      text-decoration: none;
    }
    
    .header {
      text-align: center;
      padding-bottom: 9px;
      border-bottom: 2px solid #0f2942;
      margin-bottom: 9px;
    }
    
    .name {
      font-size: 21pt;
      font-weight: 800;
      color: #0f172a;
      margin-bottom: 3px;
    }
    
    .headline {
      font-size: 10.5pt;
      font-weight: 700;
      color: #1e40af;
      margin-bottom: 5px;
    }
    
    .contact-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      align-items: center;
      gap: 11px;
      font-size: 8.8pt;
      color: #475569;
    }
    
    .contact-item {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      direction: ltr;
    }
    
    .contact-item.rtl-item {
      direction: rtl;
    }
    
    .contact-bar span.bullet {
      color: #94a3b8;
    }

    .section {
      margin-bottom: 9px;
    }

    .section-title {
      font-size: 10.5pt;
      font-weight: 700;
      color: #0f2942;
      border-bottom: 1.5px solid #cbd5e1;
      padding-bottom: 2px;
      margin-bottom: 6px;
      break-after: avoid;
    }

    .summary-text {
      text-align: justify;
      color: #334155;
      font-size: 9.2pt;
      line-height: 1.5;
    }

    .competencies-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 5px 16px;
      font-size: 8.9pt;
    }

    .comp-item {
      color: #334155;
      line-height: 1.4;
    }

    .comp-item strong {
      color: #0f172a;
    }

    .experience-block {
      margin-bottom: 8px;
    }

    .role-header {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      margin-bottom: 2px;
      break-after: avoid;
    }

    .role-title {
      font-size: 10pt;
      font-weight: 700;
      color: #0f172a;
    }

    .role-dates {
      font-size: 8.9pt;
      font-weight: 700;
      color: #1e40af;
      white-space: nowrap;
      direction: ltr;
    }

    .company-sub {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      font-size: 9.1pt;
      font-weight: 600;
      color: #475569;
      margin-bottom: 4px;
      break-after: avoid;
    }

    .company-location {
      font-size: 8.7pt;
      font-weight: 400;
      color: #64748b;
    }

    ul.bullet-list {
      list-style-type: none;
      padding-right: 0;
    }

    ul.bullet-list li {
      position: relative;
      padding-right: 15px;
      margin-bottom: 3px;
      color: #334155;
      font-size: 8.95pt;
      line-height: 1.42;
      text-align: justify;
      break-inside: avoid;
    }

    ul.bullet-list li::before {
      content: "▪";
      position: absolute;
      right: 0;
      color: #2563eb;
      font-size: 9.5pt;
      top: -1px;
    }

    .tech-used {
      font-size: 8.6pt;
      color: #475569;
      margin-top: 4px;
      padding-right: 15px;
      break-inside: avoid;
    }

    .tech-used strong {
      color: #0f172a;
    }

    .page-break {
      page-break-before: always;
      break-before: page;
    }

    .edu-item {
      margin-bottom: 5px;
      break-inside: avoid;
    }

    .item-row {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
    }

    .item-title {
      font-weight: 700;
      color: #0f172a;
      font-size: 9.3pt;
    }

    .item-sub {
      font-size: 8.7pt;
      color: #475569;
    }

    .item-date {
      font-size: 8.9pt;
      font-weight: 700;
      color: #1e40af;
      white-space: nowrap;
      direction: ltr;
    }

    .cert-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 5px 16px;
      font-size: 8.8pt;
    }

    .highlights-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 5px 16px;
      font-size: 8.8pt;
    }

    .highlight-box {
      color: #334155;
      line-height: 1.4;
    }

    .highlight-box strong {
      color: #0f172a;
    }

    .languages-bar {
      display: flex;
      gap: 28px;
      font-size: 9.1pt;
      color: #334155;
    }

    .languages-bar span strong {
      color: #0f172a;
    }
  </style>
</head>
<body>

  <!-- ================= PAGE 1 ================= -->
  <!-- HEADER -->
  <header class="header">
    <h1 class="name">محمود محمد البرام</h1>
    <div class="headline">مهندس أول تشغيل وصيانة شبكات النفاذ | مدير مشروعات إقليمي لقطاع الاتصالات</div>
    <div class="contact-bar">
      <div class="contact-item rtl-item">📍 دمنهور، محافظة البحيرة، مصر (متاح للعمل الهجين / والانتقال للخليج وأوروبا وأمريكا)</div>
      <span class="bullet">•</span>
      <div class="contact-item">📞 (+20) 1064226523 / (+20) 1551466614</div>
      <span class="bullet">•</span>
      <div class="contact-item">🔗 <a href="https://www.linkedin.com/in/mahmoud-elbaram-1b4894105/">linkedin.com/in/mahmoud-elbaram</a></div>
      <span class="bullet">•</span>
      <div class="contact-item">💻 <a href="https://github.com/albarrammahmoud-cyber">github.com/albarrammahmoud-cyber</a></div>
      <span class="bullet">•</span>
      <div class="contact-item">📝 <a href="https://dev.to/albarrammahmoudcyber">dev.to/albarrammahmoudcyber</a></div>
    </div>
  </header>

  <!-- PROFESSIONAL SUMMARY -->
  <section class="section">
    <h2 class="section-title">الملخص المهني والتنفيذي</h2>
    <p class="summary-text">
      <strong>قيادي وخبير هندسي في قطاع الاتصالات بخبرة تتجاوز 23 عاماً</strong> في إدارة وتشغيل وصيانة شبكات النفاذ (Access Networks O&M)، ومراكز التحكم والمراقبة (NOC)، وإدارة المشروعات الكبرى للبنية التحتية متعددة الموردين (Huawei, ZTE, Nokia). سجل حافل بالريادة في تشغيل وصيانة أنظمة <strong>MSAN, GPON/FTTH, 4G LTE eNodeB, Microwave, IMS, TDM</strong> عبر أقاليم حيوية (الإسكندرية، الساحل الشمالي، غرب الدلتا، وسط الدلتا). خبير في قيادة خطط الإحلال والتجديد من السنترالات التقليدية النحاسية إلى كبائن الألياف الضوئية، وتطبيق استراتيجيات الصيانة التنبؤية الذكية المدعومة بتحليل البيانات الضخمة لخفض تكاليف التشغيل (OPEX) وتحقيق أعلى معايير اتفاقيات مستوى الخدمة (SLA). يجمع بين التميز الفني والعمق الإداري الاستراتيجي (<strong>باحث دكتوراه إدارة أعمال DBA، وحاصل على MBA</strong>)، ومدرب معتمد لدى المصرية للاتصالات في تحليل البيانات (Power BI) وعضو لجان فنية استشارية عليا.
    </p>
  </section>

  <!-- CORE COMPETENCIES -->
  <section class="section">
    <h2 class="section-title">الكفاءات الأساسية والخبرات التقنية</h2>
    <div class="competencies-grid">
      <div class="comp-item"><strong>تكنولوجيات شبكات النفاذ:</strong> GPON, FTTH, MSAN, FTTx, 4G LTE eNodeB, Microwave, Wi-Fi, Wi-MAX, IMS, TDM, ODN</div>
      <div class="comp-item"><strong>أنظمة الإدارة والتحكم (NMS/EMS):</strong> Huawei U2000, NCM, Nokia AMS, ZTE NetNumen, TE UNMS, IBM ICD (Tivoli)</div>
      <div class="comp-item"><strong>الأجهزة والمنصات التقنية:</strong> Huawei MA5600T / MA5800T, كبائن وأنظمة ZTE و Nokia, موجهات وسويتشات Cisco</div>
      <div class="comp-item"><strong>تشغيل الشبكات واستمراريتها:</strong> الصيانة التنبؤية والوقائية، إدارة اتفاقيات SLA، إدارة الأزمات والطوارئ، استكشاف الأعطال (RCA)</div>
      <div class="comp-item"><strong>إدارة المشروعات والاستراتيجية:</strong> إدارة المشروعات الإقليمية، مراجعة وتدقيق مراكز البيانات، ترشيد تكاليف OPEX/CAPEX، إدارة الموارد</div>
      <div class="comp-item"><strong>تحليل البيانات والحلول الرقمية:</strong> Microsoft Power BI، تحليلات البيانات الضخمة، لوحات القيادة (Dashboards)، Next.js, TypeScript, Supabase</div>
    </div>
  </section>

  <!-- PROFESSIONAL EXPERIENCE - ROLE 1 -->
  <section class="section">
    <h2 class="section-title">الخبرات المهنية</h2>

    <div class="experience-block">
      <div class="role-header">
        <span class="role-title">مهندس أول تشغيل وصيانة شبكات النفاذ ومدير مشروعات إقليمي</span>
        <span class="role-dates">مارس 2003 – حتى الآن</span>
      </div>
      <div class="company-sub">
        <span>الشركة المصرية للاتصالات (WE)</span>
        <span class="company-location">الإسكندرية، الساحل الشمالي، غرب ووسط الدلتا، مصر</span>
      </div>
      <ul class="bullet-list">
        <li><strong>قيادة العمليات الإقليمية:</strong> إدارة عمليات التشغيل والصيانة لأنظمة شبكات النفاذ لعدة موردين (Huawei, ZTE, Nokia) عبر أربعة أقاليم حيوية، وضمان استمرارية الخدمات بكفاءة عالية لقطاعات الأفراد والشركات.</li>
        <li><strong>مشروعات الإحلال والتحديث (TDM to MSAN/GPON):</strong> قيادة وتنفيذ خطة إحلال السنترالات التقليدية القديمة واستبدالها بكبائن MSAN وشبكات الألياف الضوئية الحديثة GPON/FTTH، مما أسهم في مضاعفة سعات النطاق العريض وتحسين جودة الخدمة.</li>
        <li><strong>نظام الصيانة التنبؤية الذكي:</strong> تصميم وتطبيق منظومة متكاملة للصيانة الوقائية والتنبؤية لكبائن MSAN، والتحول الجذري من الصيانة الارتجالية (الرد على الأعطال) إلى المراقبة الاستباقية، مما قلل معدلات الانقطاع بنسب قياسية.</li>
        <li><strong>إدارة اتفاقيات مستوى الخدمة (SLA) والأزمات:</strong> الحفاظ الصارم على معايير SLA لخدمات الصوت والبيانات عبر نطاقات (Access, TDM, IMS Core)؛ ووضع وتنفيذ خطط الطوارئ والاستجابة الفورية أثناء أعمال الصيانة المخططة للشبكة الأساسية (Core).</li>
        <li><strong>توظيف تحليل البيانات وترشيد التكاليف:</strong> استثمار تقنيات تحليل البيانات التشغيلية لتحديد الاختناقات، ورفع كفاءة استغلال الأصول والمعدات، وتحقيق خفض ملموس في النفقات التشغيلية (OPEX).</li>
        <li><strong>المراجعة الفنية لمراكز البيانات والبنية التحتية:</strong> إجراء الفحوصات والتدقيق الفني لمنشآت مراكز البيانات وغرف الاتصالات وأنظمة التغذية الكهربائية لضمان مطابقتها للمواصفات القياسية.</li>
        <li><strong>عضوية اللجان الفنية العليا:</strong> المشاركة الفعالة في لجان البت الفني واللجان الاستشارية بالشركة المصرية للاتصالات لتقييم العطاءات ووضع المواصفات الفنية وتطوير لوائح التشغيل القياسية.</li>
      </ul>
      <div class="tech-used">
        <strong>الأنظمة والأدوات المستخدمة:</strong> Huawei U2000, NCM; Nokia AMS; ZTE NetNumen; TE UNMS; IBM ICD; Huawei MA5600T/MA5800T, ZTE, Nokia Systems.
      </div>
    </div>
  </section>

  <!-- ================= PAGE 2 ================= -->
  <div class="page-break"></div>

  <!-- PROFESSIONAL EXPERIENCE - ROLE 2 -->
  <section class="section" style="margin-top: 2px;">
    <h2 class="section-title">الخبرات المهنية (تابع)</h2>

    <div class="experience-block">
      <div class="role-header">
        <span class="role-title">مدرب مؤسسي معتمد – تحليل البيانات وأنظمة شبكات النفاذ</span>
        <span class="role-dates">2023 – حتى الآن</span>
      </div>
      <div class="company-sub">
        <span>الشركة المصرية للاتصالات (قطاع التدريب والتطوير)</span>
        <span class="company-location">مصر</span>
      </div>
      <ul class="bullet-list">
        <li><strong>برامج تحليل البيانات المتقدمة (Power BI):</strong> تصميم وتقديم برامج تدريبية احترافية لقيادات ومهندسي الشركة لتمكينهم من تحويل بيانات الشبكات إلى لوحات قيادة تفاعلية تدعم اتخاذ القرارات السديدة.</li>
        <li><strong>ورش عمل تشغيل وصيانة MSAN & GPON:</strong> تقديم ورش عمل تطبيقية متقدمة لفرق العمل الفنية حول تركيب وتشغيل وصيانة كبائن MSAN وGPON واستكشاف وإصلاح الأعطال المعقدة.</li>
        <li><strong>التدريب على برمجيات إدارة الشبكات (NMS):</strong> تأهيل المهندسين على التعامل الاحترافي مع برمجيات إدارة الشبكات وتحليل الإنذارات لتسريع حل المشكلات التقنية في الميدان وغرف العمليات.</li>
      </ul>
      <div class="tech-used">
        <strong>أدوات التدريب:</strong> Power BI, لوحات المتابعة التفاعلية (Dashboards), Microsoft Teams, Zoom, المعامل الافتراضية.
      </div>
    </div>
  </section>

  <!-- KEY TECHNICAL PROJECTS -->
  <section class="section">
    <h2 class="section-title">المشاريع التقنية والرقمية الرائدة</h2>
    <div class="experience-block">
      <div class="role-header">
        <span class="role-title">منصة الذكاء الاصطناعي التجارية لبناء السير الذاتية والتحضير للمقابلات (Commercial AI Agent)</span>
        <span class="role-dates">مالك المشروع وقائد المنتج (Project Owner & Product Lead)</span>
      </div>
      <div class="company-sub">
        <span>مشروع ابتكاري تجاري متكامل</span>
        <span class="company-location">تطبيق ويب مباشر على خوادم الإنتاج</span>
      </div>
      <ul class="bullet-list">
        <li>قيادة وتطوير منصة رقمية متكاملة مدعومة بالذكاء الاصطناعي لفحص السير الذاتية ومطابقتها مع أنظمة ATS واقتراح التحسينات الاحترافية والمحاكاة التفاعلية للمقابلات الشخصية.</li>
        <li>بناء معمارية تقنية مرنة وقابلة للتوسع بالاعتماد على Next.js App Router و TypeScript و React وقاعدة بيانات Supabase، مع دمج واجهات OpenAI API لاستخلاص الحقائق المهنية بدقة.</li>
        <li>معالجة متقدمة لملفات PDF و Word للاستيراد والتصدير مع دعم كامل ثنائي اللغة والتوجيه (العربية RTL والإنجليزية LTR).</li>
      </ul>
    </div>
  </section>

  <!-- EDUCATION -->
  <section class="section">
    <h2 class="section-title">المؤهلات الأكاديمية</h2>
    <div class="edu-item">
      <div class="item-row">
        <span class="item-title">دكتوراه في إدارة الأعمال (DBA)</span>
        <span class="item-date">متوقع مايو 2025</span>
      </div>
      <div class="item-sub">جامعة كفر الشيخ، كلية التجارة — تخصص الإدارة الاستراتيجية والحوكمة المؤسسية</div>
    </div>
    <div class="edu-item">
      <div class="item-row">
        <span class="item-title">ماجستير إدارة الأعمال (MBA)</span>
        <span class="item-date">مايو 2022</span>
      </div>
      <div class="item-sub">جامعة كفر الشيخ، كلية التجارة — تخصص إدارة الأعمال والعمليات</div>
    </div>
    <div class="edu-item">
      <div class="item-row">
        <span class="item-title">بكالوريوس هندسة الإلكترونيات والاتصالات الكهربية</span>
        <span class="item-date">يوليو 2001</span>
      </div>
      <div class="item-sub">جامعة الإسكندرية، كلية الهندسة — التقدير العام: جيد جداً (مرتبة شرف)</div>
    </div>
  </section>

  <!-- CERTIFICATIONS & LICENSES -->
  <section class="section">
    <h2 class="section-title">الشهادات المهنية والدورات المعتمدة</h2>
    <div class="cert-grid">
      <div class="comp-item"><strong>شهادة سيسكو المعتمدة للشبكات (CCNA):</strong> Cisco Systems (2022، سارية)</div>
      <div class="comp-item"><strong>رخصة قيادة الأعمال الدولية (IBDL):</strong> جامعة ولاية ميسوري، الولايات المتحدة (2020، سارية)</div>
      <div class="comp-item"><strong>أخصائي معتمد لأنظمة GPON MA5600T & MA5800T:</strong> شركة هواوي العالمية (2018، سارية)</div>
      <div class="comp-item"><strong>مدرب مؤسسي معتمد (تحليل البيانات وهندسة الاتصالات):</strong> قطاع التدريب بالشركة المصرية للاتصالات (2023)</div>
    </div>
  </section>

  <!-- EXECUTIVE VALUE PROPOSITIONS -->
  <section class="section">
    <h2 class="section-title">القيم التنفيذية وأبرز الإنجازات الإدارية</h2>
    <div class="highlights-grid">
      <div class="highlight-box"><strong>إدارة الأزمات واستمرارية الأعمال:</strong> براعة استثنائية في ابتكار حلول غير تقليدية وخطط طوارئ تضمن استدامة العمليات التشغيلية دون انقطاع أثناء الطوارئ الكبرى.</div>
      <div class="highlight-box"><strong>الربط بين الريادة الهندسية ورؤية الأعمال:</strong> ميزة تنافسية نادرة تجمع بين 23 عاماً من التميز الهندسي الميداني وخلفية إدارة أعمال على مستوى الدكتوراه وترشيد نفقات OPEX.</div>
    </div>
  </section>

  <!-- LANGUAGES -->
  <section class="section">
    <h2 class="section-title">اللغات</h2>
    <div class="languages-bar">
      <span><strong>اللغة العربية:</strong> اللغة الأم (Native)</span>
      <span><strong>اللغة الإنجليزية:</strong> متقدم / كفاءة مهنية كاملة (Advanced Professional Proficiency)</span>
    </div>
  </section>

</body>
</html>
"""

def generate():
    with open('Mahmoud_Albarram_CV_EN.html', 'w', encoding='utf-8') as f:
        f.write(html_en)
    with open('Mahmoud_Albarram_CV_AR.html', 'w', encoding='utf-8') as f:
        f.write(html_ar)

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # Render English
        page_en = browser.new_page()
        page_en.goto('file:///' + os.path.abspath('Mahmoud_Albarram_CV_EN.html').replace('\\', '/'), wait_until='networkidle')
        pdf_en_path = os.path.abspath('Mahmoud_Albarram_CV_EN.pdf')
        page_en.pdf(path=pdf_en_path, format='A4', print_background=True, prefer_css_page_size=True)
        print("Generated EN PDF")

        # Render Arabic
        page_ar = browser.new_page()
        page_ar.goto('file:///' + os.path.abspath('Mahmoud_Albarram_CV_AR.html').replace('\\', '/'), wait_until='networkidle')
        pdf_ar_path = os.path.abspath('Mahmoud_Albarram_CV_AR.pdf')
        page_ar.pdf(path=pdf_ar_path, format='A4', print_background=True, prefer_css_page_size=True)
        print("Generated AR PDF")

        browser.close()

    # Check page count
    r_en = PdfReader('Mahmoud_Albarram_CV_EN.pdf')
    r_ar = PdfReader('Mahmoud_Albarram_CV_AR.pdf')
    print(f"EN pages: {len(r_en.pages)}, AR pages: {len(r_ar.pages)}")

    # Export PNG previews of both pages for visual audit
    for pdf_name in ['Mahmoud_Albarram_CV_EN.pdf', 'Mahmoud_Albarram_CV_AR.pdf']:
        doc = fitz.open(pdf_name)
        base = pdf_name.replace('.pdf', '')
        for i, page in enumerate(doc):
            pix = page.get_pixmap(dpi=150)
            img_name = f'{base}_page_{i+1}.png'
            pix.save(img_name)
            print(f'Saved {img_name}')

if __name__ == '__main__':
    generate()
