# 🚀 HirePath AI™ — Cloudflare Workers (المرحلة 1 — مجاني 100%)

هذا المجلد **`cf_worker/`** مستقل تماماً عن نسخة **Railway** (`server.py` و`Dockerfile`) حتى لا تتأثر المنصة الحالية أبداً.

## ما تم بناؤه في المرحلة 1
- [cloudflare.config.ts](cloudflare.config.ts): إعدادات **Cloudflare Workers** + **D1** + **R2** + تفعيل Logs & Traces.
- [migrations/0001_init.sql](migrations/0001_init.sql): كامل جداول قاعدة البيانات (نفس هيكل `cv_agent/database.py` بالضبط) + صلاحيات الأدوار (`admin`, `pro`, `basic`).
- [src/lib/crypto.ts](src/lib/crypto.ts): تشفير كلمات المرور بـ **PBKDF2-SHA256** (Web Crypto API) وإنشاء الجلسات.
- [src/lib/gemini.ts](src/lib/gemini.ts): عميل **Gemini REST API** مع تدوير تلقائي للمفاتيح (`GEMINI_API_KEY`, `GEMINI_API_KEY_2`, `GEMINI_API_KEY_3`, `GEMINI_API_KEYS`) وقائمة fallback تتضمن `gemini-2.5-pro`.
- [src/index.ts](src/index.ts): خادم **Hono** يغطي:
  - `GET /api/health` و `GET /api/db-status` و `GET /api/payments/config`
  - `POST /api/auth/register` و `POST /api/auth/login` و `POST /api/auth/verify` و `POST /api/auth/logout`
  - `GET/PUT /api/user/draft`
  - `GET/DELETE /api/user/outputs`
  - `POST /api/ai/generate` (أساس المرحلة 2)

---

## خطوات التشغيل والنشر على Cloudflare (مرة واحدة)

> **متطلب قبل البدء:** ثبّت **Node.js 22.18+** من [nodejs.org](https://nodejs.org) (لأنه غير مثبّت حالياً على هذا الجهاز).

```powershell
# 1. تثبيت أداة Cloudflare الرسمية (cf CLI)
npm install --global cf

# 2. تسجيل الدخول بحساب Cloudflare
cf auth login

# 3. الدخول إلى مجلد المشروع وتثبيت الاعتماديات
cd "c:\Users\mahmoud.albarram\Desktop\CV Maker\cf_worker"
npm install

# 4. إنشاء قاعدة بيانات D1 مجانية
cf d1 create hirepath-ai-db
# انسخ database_id وضعه داخل cloudflare.config.ts

# 5. تطبيق هيكل الجداول على D1
cf d1 migrations apply hirepath-ai-db

# 6. إنشاء حاوية ملفات R2 مجانية (اختياري الآن)
cf r2 bucket create hirepath-ai-uploads

# 7. رفع مفاتيح Gemini كأسرار مشفّرة (لا تكتبها في الكود)
npx wrangler secret put GEMINI_API_KEY --name hirepath-ai
npx wrangler secret put GEMINI_API_KEY_2 --name hirepath-ai

# 8. النشر المباشر
cf deploy
```

بعد النشر ستحصل فوراً على دومين مجاني يعمل 24/7 على:
`https://hirepath-ai.<your-subdomain>.workers.dev`
