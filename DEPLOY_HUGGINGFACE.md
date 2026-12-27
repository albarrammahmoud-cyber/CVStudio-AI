# 🚀 دليل تشغيل الدومين الاحتياطي على Hugging Face Spaces (مجاني — 16 GB RAM)

هذا الدليل يجهّز نسخة احتياطية كاملة ومستقلة تماماً عن **Railway** لتشغيل **HirePath AI™** (FastAPI + Playwright Chromium + WeasyPrint + الخطوط العربية) بذاكرة **16 GB RAM مجاناً**.

---

## 1. إنشاء الـ Space على Hugging Face
1. افتح [huggingface.co/new-space](https://huggingface.co/new-space) وسجّل الدخول (أو أنشئ حساباً مجانياً).
2. املأ الإعدادات:
   - **Space name:** `hirepath-ai` (أو أي اسم متاح).
   - **License:** `mit` أو `apache-2.0`.
   - **Select the Space SDK:** **Docker** → **Blank**.
   - **Space hardware:** **CPU basic · 2 vCPU · 16 GB · FREE**.
   - **Visibility:** **Public** (مطلوب ليتمكن المستخدمون والزوار من فتح المنصة بدون تسجيل دخول على Hugging Face).
3. اضغط **Create Space**.

---

## 2. ربط الكود (من GitHub أو رفع مباشر)

### الأسهل: تعديل `README.md` داخل الـ Space
افتح تبويب **Files** في الـ Space → افتح ملف `README.md` وتأكد أن أعلاه يحتوي على:

```yaml
---
title: HirePath AI
emoji: 🚀
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---
```

ثم ارفع ملفات المشروع الأساسية (`Dockerfile`, `requirements.txt`, `server.py`, `run_agent.py`, `cv_agent/`, `web/`) — **بدون** ملف `.env` وبدون أي ملفات `.db` أو مجلدات التسويق والفيديوهات.

---

## 3. إضافة المتغيرات والأسرار (Secrets)
من داخل الـ Space افتح **Settings → Variables and secrets**:

- **Variables (متغيرات عادية):**
  - `PORT` = `7860`
- **Secrets (أسرار مشفّرة — لا تكتبها في أي ملف):**
  - `DATABASE_URL` = رابط قاعدة بيانات **PostgreSQL خارجية** (نفس رابط **Neon** أو **Supabase** المستخدم على Railway لتكون الحسابات والاشتراكات متزامنة 100%).
  - `GEMINI_API_KEY` = مفتاح Gemini الأساسي.
  - `GEMINI_API_KEY_2` = مفتاح Gemini الإضافي (للتدوير التلقائي).
  - (اختياري) `PAYMOB_API_KEY`, `PAYMOB_INTEGRATION_ID`, `PAYMOB_IFRAME_ID`, `STRIPE_SECRET_KEY`.

---

## 4. رابط الدومين الاحتياطي النهائي
بعد اكتمال البناء (حوالي 4–6 دقائق أول مرة بسبب تثبيت Chromium والخطوط العربية)، سيعمل الدومين الاحتياطي على:

```
https://<username>-hirepath-ai.hf.space
```

---

## ملاحظات مهمة للأمان والتشغيل
1. **لا ترفع ملف `.env` أو `cv_platform.db` أبداً** إلى Hugging Face Space لأن الـ Space عام (Public).
2. **لضمان عدم ضياع أي بيانات عند توقف Railway:** يجب أن تكون قاعدة البيانات خارج Railway (على **Neon** أو **Supabase** مجاناً)، ويعمل الدومينان على نفس `DATABASE_URL`.
3. **Sleep:** إذا لم يزُر أحد رابط الـ Space لمدة 48 ساعة، قد يدخل في وضع السكون ويعود للعمل خلال ~30 ثانية عند أول زيارة.
