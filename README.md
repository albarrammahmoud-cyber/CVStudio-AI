# 🚀 ATS Executive CV Maker - AI Agent Engine

نظام متكامل ووكيل ذكاء اصطناعي (**AI Agent**) لتحويل ملفات السير الذاتية واستبيانات العملاء بصيغة وورد (`.docx`) إلى سير ذاتية احترافية متوافقة 100% مع أنظمة الـ **ATS** العالمية بصيغة **PDF** باللغتين **الإنجليزية** و**العربية**.

---

## 🏗️ المعمارية التقنية للوكيل (System Architecture)

يتكون الوكيل من 5 وحدات برمجية ذكية تعمل بالتتابع:

```
[ملف العميل .docx]
       │
       ▼
1. DocxExtractor (استخراج النصوص والجداول والأسئلة بدقة)
       │
       ▼
2. CareerIntelligenceAgent (تحليل الحقائق وصياغة الإنجازات والتعريب عبر LLM)
       │  └─> Structured Output (Pydantic CVData Schema)
       │  └─> دعم Google Gemini (gemini-2.5-flash) أو OpenAI (gpt-4o)
       ▼
3. ResumeRenderer (قوالب Jinja2 مضبوطة الطبوغرافيا والهوامش والتوجيه)
       │  ├─> template_en.html.j2 (Inter font, LTR, Executive Navy)
       │  └─> template_ar.html.j2 (Cairo font, RTL, اتجاه الأرقام والمصطلحات)
       ▼
4. PDFBuilder (Playwright Chromium + تدقيق صفحات PyMuPDF)
       │  └─> إنتاج True Searchable Vector PDF
       │  └─> التحقق من توزيع الصفحات (2-Page Balanced Layout)
       ▼
[ملفات PDF و JSON الجاهزة للعميل + صور المعاينة]
```

---

## 📂 هيكل المشروع (Project Structure)

```text
CV Maker/
├── cv_agent/
│   ├── __init__.py           # الحزمة الرئيسية
│   ├── models.py             # نماذج البيانات الصارمة (Pydantic Schema)
│   ├── extractor.py          # مستخرج ملفات Word
│   ├── prompt_templates.py   # هندسة الأوامر وقواعد الـ ATS وصياغة الإنجازات
│   ├── agent.py              # محرك الذكاء الاصطناعي (Gemini / OpenAI)
│   ├── renderer.py           # محرك حقن البيانات في القوالب
│   ├── pdf_builder.py        # محول ومراجع الـ PDF عبر Playwright
│   ├── pipeline.py           # المشغل المتكامل للخطوات من البداية للنهاية
│   └── templates/
│       ├── template_en.html.j2 # قالب السيرة الإنجليزية
│       └── template_ar.html.j2 # قالب السيرة العربية
├── run_agent.py              # واجهة سطر الأوامر (CLI Runner)
├── .env.example              # نموذج مفاتيح الربط
└── README.md                 # دليل الاستخدام
```

---

## ⚡ كيفية التشغيل السريع (Quickstart)

### 1. تثبيت المتطلبات (تم تثبيتها بالفعل في بيئتك):
```bash
pip install python-docx playwright pymupdf pypdf jinja2 python-dotenv google-genai
playwright install chromium
```

### 2. إعداد مفتاح الذكاء الاصطناعي (API Key):
قم بنسخ ملف `.env.example` إلى `.env` وضع مفتاحك:
```env
GEMINI_API_KEY=AIzaSy...
```
*(أو يمكنك استخدام `OPENAI_API_KEY`)*

### 3. تشغيل الوكيل على أي ملف وورد لعميل جديد:
```bash
python run_agent.py --input "client_cv.docx" --output "./output"
```

### 4. تجربة النظام واختبار دورة التحويل (Demo Test):
```bash
python run_agent.py --demo
```

---

## 🌐 التكامل مع تطبيقات الويب (Web App Integration - Next.js / FastAPI)

يمكنك بسهولة استدعاء هذا الوكيل من خادم **FastAPI** أو **Flask** كخدمة مصغرة (Microservice) للربط مع تطبيق الويب التجاري الخاص بك:

```python
from fastapi import FastAPI, UploadFile, File
from cv_agent.pipeline import CVAgentPipeline
import shutil

app = FastAPI()
pipeline = CVAgentPipeline()

@app.post("/api/generate-cv")
async def generate_cv(file: UploadFile = File(...)):
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # تشغيل الوكيل
    results = pipeline.process_docx(temp_path, output_dir="./client_outputs")
    return {"status": "success", "results": results}
```
