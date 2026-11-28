# دليل نشر مشروع CVStudio AI™ أونلاين (Live) مجاناً

المشروع جاهز الآن للنشر السحابي المباشر لأن قاعدة البيانات (**Supabase PostgreSQL**) سحابية بالفعل، وتم تجهيز ملفات `Dockerfile` و`render.yaml` و`.gitignore`.

---

## الخطوة 1: رفع المشروع على GitHub
1. أنشئ مستودعاً جديداً (**Repository**) على حسابك في [GitHub](https://github.com/new) (مثلاً باسم `cvstudio-ai`).
2. من داخل مجلد المشروع نفّذ الأوامر التالية في PowerShell:
   ```powershell
   git init
   git add .
   git commit -m "Initial production release of CVStudio AI"
   git branch -M main
   git remote add origin https://github.com/YOUR_USERNAME/cvstudio-ai.git
   git push -u origin main
   ```
   > **ملاحظة أمان:** ملف `.gitignore` يمنع رفع ملف `.env` أو قاعدة البيانات المحلية تلقائياً للحفاظ على سرية مفاتيحك.

---

## الخطوة 2: النشر المجاني على Render.com (خلال دقائق)
1. سجّل الدخول إلى [Render.com](https://render.com) بحساب GitHub.
2. اختر **New +** ← **Web Service** (أو **Blueprint** إذا أردت استخدام `render.yaml` تلقائياً).
3. اختر مستودع `cvstudio-ai`.
4. في الإعدادات:
   - **Runtime / Environment:** `Docker`
   - **Instance Type:** `Free`
5. أضف متغيرات البيئة (**Environment Variables**) من ملف `.env` لديك:
   - `DATABASE_URL` = رابط Supabase PostgreSQL الخاص بك
   - `GEMINI_API_KEY` = مفتاح Google Gemini API الخاص بك
   - *(اختياري للدفع الحقيقي لاحقاً)*: مفاتيح `Paymob` أو `Stripe`
6. اضغط **Create Web Service**.

بعد انتهاء البناء، سيعطيك Render رابطاً عاماً دائماً مثل:
`https://cvstudio-ai.onrender.com`

ويمكنك استخدام هذا الرابط مباشرة في **مسابقة غرفة دبي (Create AI Agents Championship)** أو مع العملاء!
