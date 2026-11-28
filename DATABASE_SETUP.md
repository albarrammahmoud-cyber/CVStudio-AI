# 🗄️ إعداد قاعدة البيانات — CVStudio AI™

## الوضع الحالي (SQLite — محلي)

بدون أي إعداد، المشروع يعمل فوراً باستخدام **SQLite** محلياً:
- ملف قاعدة البيانات: `cv_platform.db` في مجلد المشروع
- لا يحتاج أي تثبيت إضافي
- مناسب للتطوير والاختبار والمشاريع الصغيرة

---

## الترقية إلى PostgreSQL خارجي (مجاني)

### 🌐 الخيار 1: Supabase (الأفضل للمبتدئين)

1. **إنشاء حساب** على [supabase.com](https://supabase.com) — مجاني بالكامل
2. **إنشاء مشروع** جديد → اختر اسم المشروع وكلمة المرور
3. **الحصول على رابط الاتصال:**
   - Settings → Database → Connection String → URI
   - انسخ الـ URL يبدو هكذا:
     ```
     postgresql://postgres:[YOUR-PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
     ```
4. **تحديث ملف `.env`:**
   ```
   DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres
   ```
5. **إعادة تشغيل السيرفر** — سيتم إنشاء الجداول وزرع البيانات تلقائياً

**الحدود المجانية (Supabase Free Tier):**
- 500 MB تخزين
- 50,000 طلب/شهر
- Backups يومية

---

### 🌐 الخيار 2: Neon (أسرع اتصال)

1. **إنشاء حساب** على [neon.tech](https://neon.tech) — مجاني
2. **إنشاء Database** جديدة
3. **نسخ Connection String:**
   ```
   postgresql://[user]:[password]@[host]/[dbname]?sslmode=require
   ```
4. **تحديث `.env`** بنفس الطريقة

**الحدود المجانية (Neon Free Tier):**
- 512 MB تخزين
- مشاريع غير محدودة
- Auto-suspend بعد عدم الاستخدام

---

### 🌐 الخيار 3: Railway (للنشر الكامل)

1. [railway.app](https://railway.app) → New Project → Add PostgreSQL
2. الحصول على DATABASE_URL من Variables
3. تحديث `.env`

---

## ملف `.env` الكامل

```env
# ==========================================
# CVStudio AI™ — Environment Configuration
# ==========================================

# --- قاعدة البيانات ---
# SQLite (محلي، الافتراضي — لا تعديل مطلوب):
# DATABASE_URL=  ← اتركه فارغاً أو احذفه

# PostgreSQL خارجي (Supabase):
# DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[REF].supabase.co:5432/postgres

# PostgreSQL خارجي (Neon):
# DATABASE_URL=postgresql://[user]:[password]@[host]/[dbname]?sslmode=require

# --- مفاتيح الذكاء الاصطناعي ---
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here

# --- إعدادات التطبيق ---
SECRET_KEY=cvstudio-secret-key-change-in-production
DEBUG=true
PORT=8000
```

---

## تشغيل المشروع

```bash
# تثبيت المتطلبات
pip install -r requirements.txt

# تشغيل السيرفر
python -m uvicorn server:app --host 127.0.0.1 --port 8000 --reload

# الوصول للتطبيق
http://127.0.0.1:8000
```

---

## بيانات الدخول الافتراضية

| المستخدم | كلمة المرور | الدور |
|-----------|-------------|-------|
| `admin` | `admin123` | مدير النظام (كامل الصلاحيات) |
| `user` | `user123` | مشترك PRO |
| `sara.mansour` | `sara123` | مشترك Enterprise |
| `nadia.hr` | `nadia123` | أخصائي توظيف |
| `omar.khalid` | `omar123` | مشترك PRO |
| `layla.farouk` | `layla123` | مشترك تجريبي |
| `tarek.ali` | `tarek123` | مشترك Basic |

> ⚠️ **تنبيه أمني:** غيّر كلمات المرور الافتراضية قبل النشر الإنتاجي!

---

## الهيكل التقني

```
cv_platform.db (SQLite) ←── DATABASE_URL غير موجود
     ↕
cv_agent/database.py ←── كشف تلقائي للنوع
     ↕
PostgreSQL/Supabase ←── DATABASE_URL موجود في .env
```

النظام يكتشف تلقائياً نوع قاعدة البيانات ويتكيف معها — لا حاجة لأي تعديل في الكود!
