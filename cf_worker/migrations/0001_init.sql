-- =====================================================================
-- HirePath AI™ — Cloudflare D1 Initial Schema (mirrors cv_agent/database.py)
-- =====================================================================

CREATE TABLE IF NOT EXISTS roles (
    role_id TEXT PRIMARY KEY,
    name_ar TEXT NOT NULL,
    name_en TEXT NOT NULL,
    description_ar TEXT DEFAULT '',
    description_en TEXT DEFAULT '',
    permissions TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT NOT NULL,
    phone TEXT DEFAULT '',
    company TEXT DEFAULT '',
    role_id TEXT NOT NULL REFERENCES roles(role_id),
    plan_name TEXT DEFAULT 'Basic',
    subscription_status TEXT DEFAULT 'active',
    subscription_start TEXT,
    subscription_expiry TEXT,
    total_paid REAL DEFAULT 0.0,
    cvs_generated INTEGER DEFAULT 0,
    ats_audits INTEGER DEFAULT 0,
    cover_letters_generated INTEGER DEFAULT 0,
    cv_quota INTEGER DEFAULT 0,
    ats_quota INTEGER DEFAULT 0,
    cl_quota INTEGER DEFAULT 0,
    linkedin_quota INTEGER DEFAULT 0,
    linkedin_audits INTEGER DEFAULT 0,
    jobs_free_used INTEGER DEFAULT 0,
    jobs_quota INTEGER DEFAULT 0,
    jobs_searches INTEGER DEFAULT 0,
    interview_quota INTEGER DEFAULT 0,
    interview_preps INTEGER DEFAULT 0,
    portfolio_quota INTEGER DEFAULT 0,
    portfolios_generated INTEGER DEFAULT 0,
    cv_preview_count INTEGER DEFAULT 0,
    custom_permissions TEXT DEFAULT NULL,
    created_at TEXT NOT NULL,
    last_login TEXT
);

CREATE TABLE IF NOT EXISTS activity_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    action_type TEXT NOT NULL,
    title TEXT NOT NULL,
    details TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    token TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    order_ref TEXT UNIQUE NOT NULL,
    item_code TEXT NOT NULL,
    item_title TEXT NOT NULL,
    amount_egp REAL NOT NULL,
    vat_egp REAL NOT NULL,
    total_egp REAL NOT NULL,
    payment_method TEXT NOT NULL,
    provider TEXT NOT NULL,
    status TEXT NOT NULL,
    receipt_image TEXT DEFAULT '',
    reviewed_by TEXT DEFAULT '',
    reviewed_at TEXT DEFAULT '',
    review_notes TEXT DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_drafts (
    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    draft_json TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_outputs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    service_type TEXT NOT NULL,
    title TEXT NOT NULL,
    summary TEXT DEFAULT '',
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS stored_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    output_id INTEGER,
    user_id INTEGER,
    url_path TEXT UNIQUE NOT NULL,
    mime_type TEXT NOT NULL,
    content_b64 TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS pending_orders (
    order_ref TEXT PRIMARY KEY,
    item_code TEXT NOT NULL,
    provider TEXT NOT NULL,
    user_id INTEGER NOT NULL,
    created_ts REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS contact_messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    subject TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT DEFAULT 'new',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS portfolios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    slug TEXT UNIQUE NOT NULL,
    title TEXT DEFAULT '',
    language TEXT DEFAULT 'ar',
    theme TEXT DEFAULT 'executive_dark',
    html_content TEXT NOT NULL,
    created_at TEXT NOT NULL
);

-- Seed default RBAC roles
INSERT OR IGNORE INTO roles (role_id, name_ar, name_en, description_ar, description_en, permissions) VALUES
  ('admin', 'مدير النظام', 'Administrator', 'صلاحيات كاملة لإدارة المنصة والمشتركين', 'Full administrative access', '["create_cv","ats_audit","cover_letter","export_pdf","view_subscribers","manage_roles","manage_settings"]'),
  ('pro', 'مشترك احترافي (PRO)', 'Pro Subscriber', 'وصول كامل لأدوات الذكاء الاصطناعي والتصدير', 'Full access to AI career tools', '["create_cv","ats_audit","cover_letter","export_pdf"]'),
  ('basic', 'مستخدم أساسي', 'Basic User', 'إنشاء وتجربة السيرة الذاتية الأساسية', 'Standard starter access', '["create_cv","export_pdf"]');
