# HirePath AI™ — Vercel Backup Edition

نسخة احتياطية مستقلة بالكامل تعمل على **Vercel Functions (Hono)** + قاعدة بيانات **Neon Postgres** المجانية، بنفس التصميم والواجهة وجميع الاستوديوهات الموجودة في `cf_worker/`.

## خطوات التفعيل لمرة واحدة
1. اربط مشروع Vercel (`hirepath-ai-backup`) بهذا الـ Repository على GitHub مع ضبط **Root Directory** = `vercel_app`.
2. من لوحة Vercel → **Storage** → **Connect Store** → اختر **Neon (Free — 1GB بدون بطاقة ائتمان)** واربطه بالمشروع (سيضيف `DATABASE_URL` تلقائياً).
3. من **Settings → Environment Variables** أضف `GEMINI_API_KEY` (ويمكنك إضافة `GEMINI_API_KEY_2` كاحتياطي).
4. شغّل إنشاء الجداول لمرة واحدة من جهازك:
   ```bash
   set DATABASE_URL=<رابط_Neon_Postgres>
   npm run migrate
   ```
5. اضغط **Redeploy** على Vercel.

## التحقق
- الصفحة الرئيسية: `/`
- تسجيل الدخول: `/login`
- المنصة الكاملة: `/app`
- فحص الصحة: `/api/health`
