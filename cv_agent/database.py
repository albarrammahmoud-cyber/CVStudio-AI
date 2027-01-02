"""
Dual-Mode Database Layer for CVStudio AI™ Enterprise
Supports:
  1. External Cloud PostgreSQL (Supabase / Neon / Render) when DATABASE_URL is set in .env
  2. Internal Local SQLite (cv_platform.db) automatically as zero-config fallback
Manages Users, Subscribers, Role-Based Access Control (RBAC), Sessions, and Activity Logs.
"""

import os
import json
import sqlite3
import hashlib
import hmac
import secrets
import uuid
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Tuple

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "cv_platform.db")

ALL_PERMISSIONS = [
    {"key": "create_cv", "label_ar": "إنشاء وتوليد السير الذاتية", "label_en": "Create & Generate CVs"},
    {"key": "ats_audit", "label_ar": "محلل التوافق وسحابة الكلمات", "label_en": "ATS Analyzer & Keyword Cloud"},
    {"key": "cover_letter", "label_ar": "استوديو خطابات التقديم", "label_en": "Cover Letter Studio"},
    {"key": "export_pdf", "label_ar": "تصدير Word و PDF (صفحة/صفحتان)", "label_en": "Export Word & PDF (1-Page & 2-Page)"},
    {"key": "view_subscribers", "label_ar": "إدارة المشتركين والعملاء (CRM)", "label_en": "View & Manage Subscribers (CRM)"},
    {"key": "manage_roles", "label_ar": "إدارة الصلاحيات والأدوار", "label_en": "Manage Roles & Permissions"},
    {"key": "manage_settings", "label_ar": "إعدادات الذكاء الاصطناعي والنظام", "label_en": "AI Engine & System Settings"},
]


def get_database_url() -> str:
    return (os.environ.get("DATABASE_URL") or "").strip()


def is_postgres() -> bool:
    url = get_database_url().lower()
    return url.startswith("postgres://") or url.startswith("postgresql://")


def get_db_info() -> Dict[str, Any]:
    pg = is_postgres()
    return {
        "engine": "PostgreSQL (External)" if pg else "SQLite (Local)",
        "short_name": "PostgreSQL" if pg else "SQLite",
        "is_external": pg
    }


def _q(sql: str) -> str:
    """Translate SQLite '?' placeholders to PostgreSQL '%s' when using Postgres."""
    if is_postgres():
        return sql.replace("?", "%s")
    return sql


_PG_POOL = None


class _PooledConn:
    """Proxy around a psycopg2 connection that returns it to the pool on close()."""
    def __init__(self, pool, conn):
        self._pool = pool
        self._conn = conn
        self._returned = False

    def __getattr__(self, name):
        return getattr(self._conn, name)

    def close(self):
        if not self._returned:
            self._returned = True
            try:
                self._pool.putconn(self._conn, close=bool(getattr(self._conn, "closed", 0)))
            except Exception:
                pass


def get_conn():
    global _PG_POOL
    if is_postgres():
        import psycopg2
        from psycopg2.extras import RealDictCursor
        from psycopg2.pool import ThreadedConnectionPool
        if _PG_POOL is None:
            url = get_database_url()
            if url.startswith("postgres://"):
                url = "postgresql://" + url[len("postgres://"):]
            if "sslmode=" not in url:
                sep = "&" if "?" in url else "?"
                url = f"{url}{sep}sslmode=require"
            _PG_POOL = ThreadedConnectionPool(1, 10, dsn=url, cursor_factory=RealDictCursor)
        return _PooledConn(_PG_POOL, _PG_POOL.getconn())
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password: str) -> str:
    """Hash password using PBKDF2-HMAC-SHA256 with a unique 16-byte random salt."""
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000)
    return f"pbkdf2${salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify pbkdf2$, pbkdf2_sha256$ (Cloudflare/Vercel WebCrypto), or legacy SHA-256 hash in constant time."""
    if not stored_hash:
        return False
    # Cloudflare Workers & Vercel format: pbkdf2_sha256$<iterations>$<salt_hex>$<hash_hex>
    if stored_hash.startswith("pbkdf2_sha256$"):
        parts = stored_hash.split("$", 3)
        if len(parts) != 4:
            return False
        _, iter_str, salt_hex, expected_hex = parts
        try:
            iterations = int(iter_str)
            salt_bytes = bytes.fromhex(salt_hex)
        except ValueError:
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt_bytes, iterations)
        return hmac.compare_digest(dk.hex(), expected_hex)
    if stored_hash.startswith("pbkdf2$"):
        parts = stored_hash.split("$", 2)
        if len(parts) != 3:
            return False
        _, salt, expected_hex = parts
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000)
        return hmac.compare_digest(dk.hex(), expected_hex)
    legacy_salt = "cvstudio_ent_salt_v4"
    legacy_hex = hashlib.sha256(f"{legacy_salt}:{password}".encode("utf-8")).hexdigest()
    return hmac.compare_digest(legacy_hex, stored_hash)


def _row_val(row: Any, key_or_idx: Any):
    if isinstance(row, dict):
        if isinstance(key_or_idx, int):
            return list(row.values())[key_or_idx]
        return row[key_or_idx]
    return row[key_or_idx]


def init_db():
    """Initialize schema and seed enterprise roles, subscribers, and activity logs if empty."""
    pg = is_postgres()
    conn = get_conn()
    cur = conn.cursor()

    id_col = "SERIAL PRIMARY KEY" if pg else "INTEGER PRIMARY KEY AUTOINCREMENT"
    float_type = "DOUBLE PRECISION" if pg else "REAL"

    cur.execute("""
    CREATE TABLE IF NOT EXISTS roles (
        role_id TEXT PRIMARY KEY,
        name_ar TEXT NOT NULL,
        name_en TEXT NOT NULL,
        description_ar TEXT,
        description_en TEXT,
        permissions TEXT NOT NULL
    )
    """)

    cur.execute(f"""
    CREATE TABLE IF NOT EXISTS users (
        id {id_col},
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
        total_paid {float_type} DEFAULT 0.0,
        cvs_generated INTEGER DEFAULT 0,
        ats_audits INTEGER DEFAULT 0,
        cover_letters_generated INTEGER DEFAULT 0,
        cv_quota INTEGER DEFAULT 0,
        ats_quota INTEGER DEFAULT 0,
        cl_quota INTEGER DEFAULT 0,
        custom_permissions TEXT DEFAULT NULL,
        created_at TEXT NOT NULL,
        last_login TEXT
    )
    """)

    cur.execute(f"""
    CREATE TABLE IF NOT EXISTS activity_logs (
        id {id_col},
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        action_type TEXT NOT NULL,
        title TEXT NOT NULL,
        details TEXT DEFAULT '',
        created_at TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS sessions (
        token TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        created_at TEXT NOT NULL,
        expires_at TEXT NOT NULL
    )
    """)

    cur.execute(f"""
    CREATE TABLE IF NOT EXISTS payments (
        id {id_col},
        user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
        order_ref TEXT UNIQUE NOT NULL,
        item_code TEXT NOT NULL,
        item_title TEXT NOT NULL,
        amount_egp {float_type} NOT NULL,
        vat_egp {float_type} NOT NULL,
        total_egp {float_type} NOT NULL,
        payment_method TEXT NOT NULL,
        provider TEXT NOT NULL,
        status TEXT NOT NULL,
        receipt_image TEXT DEFAULT '',
        reviewed_by TEXT DEFAULT '',
        reviewed_at TEXT DEFAULT '',
        review_notes TEXT DEFAULT '',
        created_at TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS user_drafts (
        user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
        draft_json TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """)

    cur.execute(f"""
    CREATE TABLE IF NOT EXISTS user_outputs (
        id {id_col},
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        service_type TEXT NOT NULL,
        title TEXT NOT NULL,
        summary TEXT DEFAULT '',
        payload_json TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    cur.execute(f"""
    CREATE TABLE IF NOT EXISTS stored_files (
        id {id_col},
        output_id INTEGER,
        user_id INTEGER,
        url_path TEXT UNIQUE NOT NULL,
        mime_type TEXT NOT NULL,
        content_b64 TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    cur.execute(f"""
    CREATE TABLE IF NOT EXISTS pending_orders (
        order_ref TEXT PRIMARY KEY,
        item_code TEXT NOT NULL,
        provider TEXT NOT NULL,
        user_id INTEGER NOT NULL,
        created_ts {float_type} NOT NULL
    )
    """)

    cur.execute(f"""
    CREATE TABLE IF NOT EXISTS contact_messages (
        id {id_col},
        name TEXT NOT NULL,
        email TEXT NOT NULL,
        subject TEXT NOT NULL,
        message TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    # Idempotent column migrations for existing databases (Postgres & SQLite)
    migrations = [
        ("users", "cv_quota", "INTEGER DEFAULT 0"),
        ("users", "ats_quota", "INTEGER DEFAULT 0"),
        ("users", "cl_quota", "INTEGER DEFAULT 0"),
        ("users", "linkedin_quota", "INTEGER DEFAULT 0"),
        ("users", "linkedin_audits", "INTEGER DEFAULT 0"),
        ("users", "jobs_free_used", "INTEGER DEFAULT 0"),
        ("users", "jobs_quota", "INTEGER DEFAULT 0"),
        ("users", "jobs_searches", "INTEGER DEFAULT 0"),
        ("users", "interview_quota", "INTEGER DEFAULT 0"),
        ("users", "interview_preps", "INTEGER DEFAULT 0"),
        ("users", "portfolio_quota", "INTEGER DEFAULT 0"),
        ("users", "portfolios_generated", "INTEGER DEFAULT 0"),
        ("users", "cv_preview_count", "INTEGER DEFAULT 0"),
        ("payments", "receipt_image", "TEXT DEFAULT ''"),
        ("payments", "reviewed_by", "TEXT DEFAULT ''"),
        ("payments", "reviewed_at", "TEXT DEFAULT ''"),
        ("payments", "review_notes", "TEXT DEFAULT ''"),
        ("contact_messages", "status", "TEXT DEFAULT 'new'"),
    ]
    if pg:
        for tbl, col, col_def in migrations:
            cur.execute(f"ALTER TABLE {tbl} ADD COLUMN IF NOT EXISTS {col} {col_def}")
    else:
        for tbl, col, col_def in migrations:
            cur.execute(f"PRAGMA table_info({tbl})")
            existing_cols = {r[1] for r in cur.fetchall()}
            if col not in existing_cols:
                cur.execute(f"ALTER TABLE {tbl} ADD COLUMN {col} {col_def}")

    cur.execute(f"""
    CREATE TABLE IF NOT EXISTS portfolios (
        id {id_col},
        user_id INTEGER,
        slug TEXT UNIQUE NOT NULL,
        title TEXT DEFAULT '',
        language TEXT DEFAULT 'ar',
        theme TEXT DEFAULT 'executive_dark',
        html_content TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    conn.commit()

    # Seed roles if empty
    cur.execute("SELECT COUNT(*) FROM roles")
    if _row_val(cur.fetchone(), 0) == 0:
        seed_roles = [
            (
                "admin",
                "مدير النظام (كامل الصلاحيات)",
                "System Administrator",
                "تحكم كامل في كافة وحدات المنصة والمشتركين والصلاحيات والإعدادات",
                "Full control over platform modules, subscribers, roles, and settings",
                json.dumps([p["key"] for p in ALL_PERMISSIONS])
            ),
            (
                "recruiter",
                "أخصائي توظيف / محرر تنفيذي",
                "Executive Recruiter / Editor",
                "إدارة السير الذاتية وفحص التوافق وخطابات التقديم وعرض بيانات المشتركين",
                "Manage CVs, ATS audits, cover letters, and view subscriber profiles",
                json.dumps(["create_cv", "ats_audit", "cover_letter", "export_pdf", "view_subscribers"])
            ),
            (
                "enterprise",
                "مشترك مؤسسات (Enterprise)",
                "Enterprise Subscriber",
                "صلاحيات كاملة لإنتاج السير الذاتية وفحص ATS وتقارير PDF وخطابات التقديم",
                "Full suite access for CV creation, ATS audits, PDF exports, and cover letters",
                json.dumps(["create_cv", "ats_audit", "cover_letter", "export_pdf"])
            ),
            (
                "pro",
                "مشترك احترافي (PRO)",
                "PRO Subscriber",
                "توليد سير ذاتية متقدم وفحص ATS وخطابات تقديم وتصدير PDF",
                "Advanced CV generation, ATS audits, cover letters, and PDF exports",
                json.dumps(["create_cv", "ats_audit", "cover_letter", "export_pdf"])
            ),
            (
                "basic",
                "مشترك أساسي (Basic)",
                "Basic Member",
                "إنشاء السير الذاتية وتصدير الملفات الأساسية فقط",
                "Basic CV creation and standard document export only",
                json.dumps(["create_cv", "export_pdf"])
            ),
        ]
        cur.executemany(
            _q("INSERT INTO roles (role_id, name_ar, name_en, description_ar, description_en, permissions) VALUES (?, ?, ?, ?, ?, ?)"),
            seed_roles
        )
        conn.commit()

    # Seed ONLY the primary admin user if database is completely empty (no demo/fake clients)
    cur.execute("SELECT COUNT(*) FROM users")
    if _row_val(cur.fetchone(), 0) == 0:
        now = datetime.utcnow()
        bootstrap_pw = (os.environ.get("ADMIN_PASSWORD") or "").strip()
        if not bootstrap_pw:
            bootstrap_pw = secrets.token_urlsafe(12)
            print(f"⚠️ [SECURITY] Generated one-time bootstrap admin password: {bootstrap_pw} (set ADMIN_PASSWORD env var or change immediately)")
        seed_users = [
            (
                "admin", "admin@cvstudio.ai", hash_password(bootstrap_pw),
                "المهندس المسؤول | Admin", "+20 100 000 0001", "CVStudio AI Enterprise",
                "admin", "Enterprise", "active",
                now.strftime("%Y-%m-%d"),
                (now + timedelta(days=365)).strftime("%Y-%m-%d"),
                0.0, 0, 0, 0, None,
                now.strftime("%Y-%m-%d %H:%M"),
                now.strftime("%Y-%m-%d %H:%M")
            ),
        ]
        cur.executemany(
            _q("""INSERT INTO users (
                username, email, password_hash, full_name, phone, company,
                role_id, plan_name, subscription_status, subscription_start, subscription_expiry,
                total_paid, cvs_generated, ats_audits, cover_letters_generated, custom_permissions,
                created_at, last_login
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""),
            seed_users
        )
        conn.commit()

    # Automatically purge legacy seeded demo accounts/logs so production starts clean for real clients
    _purge_legacy_demo_data_on_conn(conn)

    conn.close()


DEMO_USERNAMES = ("user", "sara.mansour", "nadia.hr", "omar.khalid", "layla.farouk", "tarek.ali")


def _purge_legacy_demo_data_on_conn(conn: Any) -> int:
    """Remove the 6 legacy seeded demo users, their logs/payments/drafts/outputs, and reset admin's seeded dummy counters."""
    cur = conn.cursor()
    placeholders = ", ".join(["?"] * len(DEMO_USERNAMES))
    cur.execute(_q(f"SELECT id FROM users WHERE username IN ({placeholders})"), DEMO_USERNAMES)
    demo_ids = [_row_val(r, 0) for r in cur.fetchall()]

    deleted_count = 0
    if demo_ids:
        id_ph = ", ".join(["?"] * len(demo_ids))
        for tbl in ("activity_logs", "payments", "user_drafts", "user_outputs"):
            try:
                cur.execute(_q(f"DELETE FROM {tbl} WHERE user_id IN ({id_ph})"), tuple(demo_ids))
            except Exception:
                pass
        cur.execute(_q(f"DELETE FROM users WHERE id IN ({id_ph})"), tuple(demo_ids))
        deleted_count = len(demo_ids)

    # Reset admin's initial seeded dummy stats if still carrying legacy seed values
    cur.execute(
        _q("""UPDATE users
              SET total_paid = 0.0, cvs_generated = 0, ats_audits = 0, cover_letters_generated = 0
              WHERE username = 'admin'
                AND total_paid >= 11700.0""")
    )
    # Also remove the legacy seeded admin login log if present
    cur.execute(
        _q("DELETE FROM activity_logs WHERE title = 'تسجيل دخول مسؤول النظام' AND details = 'تم الدخول من لوحة تحكم المؤسسات'")
    )
    conn.commit()
    return deleted_count


def _resolve_user_dict(row: Any, conn: Any) -> Dict[str, Any]:
    """Convert a user DB row + role row into a clean API user dict with effective permissions."""
    user = dict(row)
    user.pop("password_hash", None)

    cur = conn.cursor()
    cur.execute(_q("SELECT * FROM roles WHERE role_id = ?"), (user["role_id"],))
    role_row = cur.fetchone()
    role_perms = json.loads(role_row["permissions"]) if role_row else []
    custom_perms = json.loads(user["custom_permissions"]) if user.get("custom_permissions") else None

    effective_perms = custom_perms if custom_perms is not None else role_perms

    user["role_name_ar"] = role_row["name_ar"] if role_row else user["role_id"]
    user["role_name_en"] = role_row["name_en"] if role_row else user["role_id"]
    user["badge"] = user["role_name_ar"]
    user["badge_en"] = user["role_name_en"]
    user["name"] = user["full_name"]
    user["permissions"] = effective_perms
    user["has_custom_permissions"] = custom_perms is not None
    return user


def authenticate_user(identifier: str, password: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    ident = identifier.strip().lower()
    cur.execute(_q("SELECT * FROM users WHERE LOWER(username) = ? OR LOWER(email) = ?"), (ident, ident))
    row = cur.fetchone()
    if not row or not verify_password(password, row["password_hash"]):
        conn.close()
        return None

    if row["subscription_status"] == "suspended":
        conn.close()
        raise PermissionError("تم إيقاف هذا الحساب مؤقتاً من قبل الإدارة. يرجى التواصل مع الدعم الفني.")

    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    # Transparently upgrade legacy SHA-256 hashes only; preserve pbkdf2$ and pbkdf2_sha256$ (CF/Vercel compatible)
    if not str(row["password_hash"] or "").startswith(("pbkdf2$", "pbkdf2_sha256$")):
        cur.execute(_q("UPDATE users SET password_hash = ?, last_login = ? WHERE id = ?"), (hash_password(password), now_str, row["id"]))
    else:
        cur.execute(_q("UPDATE users SET last_login = ? WHERE id = ?"), (now_str, row["id"]))

    prefix = "tok_admin_" if row["role_id"] == "admin" else "tok_user_"
    token = f"{prefix}{secrets.token_urlsafe(32)}"
    expires = (datetime.utcnow() + timedelta(days=7)).strftime("%Y-%m-%d %H:%M")
    cur.execute(
        _q("INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)"),
        (token, row["id"], now_str, expires)
    )
    cur.execute(
        _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
        (row["id"], "login", "تسجيل دخول ناجح للمنصة", "تم توثيق الجلسة عبر بوابة الدخول الآمنة", now_str)
    )
    conn.commit()

    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (row["id"],))
    updated_row = cur.fetchone()
    user_dict = _resolve_user_dict(updated_row, conn)
    conn.close()
    return {"token": token, "user": user_dict}


def verify_session_token(token: str) -> Optional[Dict[str, Any]]:
    if not token:
        return None
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT user_id, expires_at FROM sessions WHERE token = ?"), (token,))
    sess = cur.fetchone()
    if not sess:
        conn.close()
        return None

    expires_at = sess["expires_at"]
    if expires_at:
        try:
            exp_dt = datetime.strptime(str(expires_at)[:16], "%Y-%m-%d %H:%M")
            if datetime.utcnow() > exp_dt:
                cur.execute(_q("DELETE FROM sessions WHERE token = ?"), (token,))
                conn.commit()
                conn.close()
                return None
        except Exception:
            pass

    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (sess["user_id"],))
    row = cur.fetchone()
    if not row or row["subscription_status"] == "suspended":
        conn.close()
        return None
    user_dict = _resolve_user_dict(row, conn)
    conn.close()
    return user_dict


def revoke_session_token(token: str):
    if not token:
        return
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("DELETE FROM sessions WHERE token = ?"), (token,))
    conn.commit()
    conn.close()


def change_user_password(user_id: int, current_password: str, new_password: str) -> bool:
    """Verify user's current password and update to a new PBKDF2-HMAC-SHA256 hash."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT password_hash FROM users WHERE id = ?"), (user_id,))
    row = cur.fetchone()
    if not row or not verify_password(current_password, row["password_hash"]):
        conn.close()
        return False

    new_hash = hash_password(new_password)
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    cur.execute(_q("UPDATE users SET password_hash = ? WHERE id = ?"), (new_hash, user_id))
    cur.execute(
        _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
        (user_id, "security", "تغيير كلمة المرور", "تم تحديث كلمة المرور بنجاح من داخل المنصة", now_str)
    )
    conn.commit()
    conn.close()
    return True


def get_all_roles() -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM roles")
    rows = cur.fetchall()
    roles = []
    for r in rows:
        d = dict(r)
        d["permissions"] = json.loads(d["permissions"])
        cur.execute(_q("SELECT COUNT(*) FROM users WHERE role_id = ?"), (d["role_id"],))
        d["user_count"] = _row_val(cur.fetchone(), 0)
        roles.append(d)
    conn.close()
    return roles


def update_role_permissions(role_id: str, permissions: List[str]) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT * FROM roles WHERE role_id = ?"), (role_id,))
    if not cur.fetchone():
        conn.close()
        return None
    cur.execute(_q("UPDATE roles SET permissions = ? WHERE role_id = ?"), (json.dumps(permissions), role_id))
    conn.commit()
    cur.execute(_q("SELECT * FROM roles WHERE role_id = ?"), (role_id,))
    updated = dict(cur.fetchone())
    updated["permissions"] = json.loads(updated["permissions"])
    conn.close()
    return updated


def get_subscribers_overview(search: str = "", plan_filter: str = "all", status_filter: str = "all") -> Dict[str, Any]:
    conn = get_conn()
    cur = conn.cursor()

    # Exclude platform administrator(s) from subscriber/client CRM counts & revenue KPIs
    client_filter = "role_id != 'admin' AND LOWER(username) != 'admin'"

    cur.execute(f"SELECT COUNT(*) FROM users WHERE {client_filter}")
    total_users = _row_val(cur.fetchone(), 0)
    cur.execute(f"SELECT COUNT(*) FROM users WHERE {client_filter} AND subscription_status = 'active'")
    active_subs = _row_val(cur.fetchone(), 0)
    cur.execute(f"SELECT COUNT(*) FROM users WHERE {client_filter} AND subscription_status IN ('expired', 'suspended')")
    inactive_subs = _row_val(cur.fetchone(), 0)
    cur.execute(f"SELECT COALESCE(SUM(total_paid), 0) AS total_rev, COALESCE(SUM(cvs_generated), 0) AS total_cvs, COALESCE(SUM(ats_audits), 0) AS total_ats, COALESCE(SUM(cover_letters_generated), 0) AS total_cl FROM users WHERE {client_filter}")
    sums = cur.fetchone()

    query = f"SELECT * FROM users WHERE {client_filter}"
    params: List[Any] = []
    if search:
        like = f"%{search.strip()}%"
        query += " AND (LOWER(full_name) LIKE LOWER(?) OR LOWER(email) LIKE LOWER(?) OR LOWER(username) LIKE LOWER(?) OR LOWER(company) LIKE LOWER(?))"
        params.extend([like, like, like, like])
    if plan_filter and plan_filter != "all":
        query += " AND LOWER(plan_name) = ?"
        params.append(plan_filter.lower())
    if status_filter and status_filter != "all":
        query += " AND LOWER(subscription_status) = ?"
        params.append(status_filter.lower())

    query += " ORDER BY id ASC"
    cur.execute(_q(query), tuple(params))
    rows = cur.fetchall()
    subscribers = [_resolve_user_dict(r, conn) for r in rows]
    conn.close()

    return {
        "db_info": get_db_info(),
        "kpis": {
            "total_subscribers": int(total_users or 0),
            "active_subscriptions": int(active_subs or 0),
            "inactive_subscriptions": int(inactive_subs or 0),
            "total_revenue_egp": float(_row_val(sums, "total_rev") or 0),
            "total_cvs": int(_row_val(sums, "total_cvs") or 0),
            "total_ats_audits": int(_row_val(sums, "total_ats") or 0),
            "total_cover_letters": int(_row_val(sums, "total_cl") or 0),
        },
        "subscribers": subscribers
    }


def get_subscriber_detail(user_id: int) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (user_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return None
    user_dict = _resolve_user_dict(row, conn)

    cur.execute(_q("SELECT * FROM activity_logs WHERE user_id = ? ORDER BY id DESC LIMIT 25"), (user_id,))
    logs = [dict(l) for l in cur.fetchall()]
    user_dict["activity_logs"] = logs
    conn.close()
    return user_dict


def create_subscriber(data: Dict[str, Any]) -> Dict[str, Any]:
    conn = get_conn()
    cur = conn.cursor()
    now = datetime.utcnow()
    username = (data.get("username") or data.get("email", "").split("@")[0]).strip().lower()
    email = data["email"].strip().lower()
    password = data.get("password") or "123456"
    full_name = data["full_name"].strip()
    phone = (data.get("phone") or "").strip()
    company = (data.get("company") or "").strip()
    role_id = data.get("role_id") or "pro"
    plan_name = data.get("plan_name") or "PRO"
    status = data.get("subscription_status") or "active"
    total_paid = float(data.get("total_paid") or 0)

    insert_sql = """INSERT INTO users (
        username, email, password_hash, full_name, phone, company,
        role_id, plan_name, subscription_status, subscription_start, subscription_expiry,
        total_paid, created_at, last_login
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
    if is_postgres():
        insert_sql += " RETURNING id"

    cur.execute(
        _q(insert_sql),
        (
            username, email, hash_password(password), full_name, phone, company,
            role_id, plan_name, status,
            now.strftime("%Y-%m-%d"),
            (now + timedelta(days=30)).strftime("%Y-%m-%d"),
            total_paid, now.strftime("%Y-%m-%d %H:%M"), None
        )
    )
    new_id = _row_val(cur.fetchone(), 0) if is_postgres() else cur.lastrowid

    cur.execute(
        _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
        (new_id, "subscription_renewed", f"إنشاء حساب جديد ({plan_name})", f"تم تسجيل المشترك وتعيين دور {role_id}", now.strftime("%Y-%m-%d %H:%M"))
    )
    conn.commit()
    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (new_id,))
    user_dict = _resolve_user_dict(cur.fetchone(), conn)
    conn.close()
    return user_dict


SELF_SIGNUP_ROLE_DEFAULTS = {
    "basic": {"plan_name": "Basic", "status": "active", "days": 30},
    "pro": {"plan_name": "PRO", "status": "trial", "days": 14},
    "enterprise": {"plan_name": "Enterprise", "status": "trial", "days": 14},
    "recruiter": {"plan_name": "Enterprise", "status": "trial", "days": 14},
}


def register_public_user(data: Dict[str, Any]) -> Dict[str, Any]:
    """Self-service registration for visitors (Basic, PRO, Enterprise, Recruiter only)."""
    role_id = (data.get("role_id") or "basic").strip().lower()
    if role_id not in SELF_SIGNUP_ROLE_DEFAULTS:
        raise ValueError("الدور المختار غير مسموح للتسجيل الذاتي. الأدوار المتاحة: Basic, PRO, Enterprise, Recruiter.")

    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = (data.get("password") or "").strip()
    username = (data.get("username") or (email.split("@")[0] if "@" in email else "")).strip().lower()
    phone = (data.get("phone") or "").strip()
    company = (data.get("company") or "").strip()

    if not full_name or not email or "@" not in email:
        raise ValueError("يرجى إدخال الاسم الكامل وبريد إلكتروني صحيح.")
    if len(password) < 8:
        raise ValueError("كلمة المرور يجب أن تكون 8 أحرف على الأقل.")
    if not username:
        raise ValueError("يرجى إدخال اسم مستخدم صحيح.")

    cfg = SELF_SIGNUP_ROLE_DEFAULTS[role_id]
    conn = get_conn()
    cur = conn.cursor()

    cur.execute(_q("SELECT id FROM users WHERE LOWER(email) = ? OR LOWER(username) = ?"), (email, username))
    if cur.fetchone():
        conn.close()
        raise ValueError("البريد الإلكتروني أو اسم المستخدم مسجل بالفعل. يمكنك تسجيل الدخول مباشرة.")

    now = datetime.utcnow()
    insert_sql = """INSERT INTO users (
        username, email, password_hash, full_name, phone, company,
        role_id, plan_name, subscription_status, subscription_start, subscription_expiry,
        total_paid, cv_quota, ats_quota, cl_quota, created_at, last_login
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
    if is_postgres():
        insert_sql += " RETURNING id"

    cur.execute(
        _q(insert_sql),
        (
            username, email, hash_password(password), full_name, phone, company,
            role_id, cfg["plan_name"], "pending",
            now.strftime("%Y-%m-%d"),
            (now + timedelta(days=cfg["days"])).strftime("%Y-%m-%d"),
            0.0, 0, 0, 0, now.strftime("%Y-%m-%d %H:%M"), now.strftime("%Y-%m-%d %H:%M")
        )
    )
    new_id = _row_val(cur.fetchone(), 0) if is_postgres() else cur.lastrowid

    token = f"tok_user_{secrets.token_urlsafe(32)}"
    cur.execute(
        _q("INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)"),
        (token, new_id, now.strftime("%Y-%m-%d %H:%M"), (now + timedelta(days=7)).strftime("%Y-%m-%d %H:%M"))
    )
    cur.execute(
        _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
        (new_id, "login", f"تسجيل حساب جديد ({cfg['plan_name']}) — بانتظار موافقة الإدارة", f"تم التسجيل بدور {role_id} مع تعطيل الخدمات لحين مراجعة الإدارة", now.strftime("%Y-%m-%d %H:%M"))
    )
    conn.commit()
    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (new_id,))
    user_dict = _resolve_user_dict(cur.fetchone(), conn)
    conn.close()
    return {"token": token, "user": user_dict}


def update_subscriber(user_id: int, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (user_id,))
    existing = cur.fetchone()
    if not existing:
        conn.close()
        return None

    fields = []
    params = []
    for key in ["full_name", "phone", "company", "role_id", "plan_name", "subscription_status", "subscription_expiry"]:
        if key in data and data[key] is not None:
            fields.append(f"{key} = ?")
            params.append(data[key])

    for q_key in ["cv_quota", "ats_quota", "cl_quota", "linkedin_quota", "jobs_quota", "interview_quota", "portfolio_quota"]:
        if q_key in data and data[q_key] is not None:
            fields.append(f"{q_key} = ?")
            params.append(max(0, int(data[q_key])))

    if "custom_permissions" in data:
        cp = data["custom_permissions"]
        fields.append("custom_permissions = ?")
        params.append(json.dumps(cp) if cp is not None else None)

    if fields:
        params.append(user_id)
        cur.execute(_q(f"UPDATE users SET {', '.join(fields)} WHERE id = ?"), tuple(params))
        now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
        cur.execute(
            _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
            (user_id, "permission_updated", "تحديث بيانات أو صلاحيات المشترك", "تم حفظ التعديلات الإدارية في قاعدة البيانات", now_str)
        )
        conn.commit()

    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (user_id,))
    updated = _resolve_user_dict(cur.fetchone(), conn)
    conn.close()
    return updated


def consume_cv_preview(user_id: int, max_previews: int = 3) -> Dict[str, Any]:
    """Check and increment the CV pre-generation preview counter (max 3 per CV session for clients)."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT role_id, COALESCE(cv_preview_count, 0) AS cnt FROM users WHERE id = ?"), (user_id,))
    r = cur.fetchone()
    if not r:
        conn.close()
        return {"allowed": False, "preview_count": 0, "max_previews": max_previews, "remaining": 0}

    role_id = _row_val(r, "role_id")
    current_cnt = int(_row_val(r, "cnt") or 0)

    if role_id != "admin" and current_cnt >= max_previews:
        conn.close()
        return {"allowed": False, "preview_count": current_cnt, "max_previews": max_previews, "remaining": 0}

    new_cnt = current_cnt + 1
    cur.execute(_q("UPDATE users SET cv_preview_count = ? WHERE id = ?"), (new_cnt, user_id))
    conn.commit()
    conn.close()
    return {
        "allowed": True,
        "preview_count": new_cnt,
        "max_previews": max_previews,
        "remaining": max(0, max_previews - new_cnt) if role_id != "admin" else max_previews,
    }


def grant_free_task(
    user_id: int,
    service_type: str,
    count: int = 1,
    admin_name: str = "admin",
    notes: str = "",
) -> Optional[Dict[str, Any]]:
    """Admin-only: grant free task quota (cv, ats, cover_letter, or bundle) and ensure account is active."""
    count = max(1, min(int(count or 1), 100))
    labels = {
        "cv": "سيرة ذاتية مجانية",
        "ats": "فحص ATS مجاني",
        "cover_letter": "خطاب تقديم مجاني",
        "linkedin": "تحسين ملف LinkedIn مجاني",
        "interview_prep": "تجهيز احترافي للانترفيو مجاني",
        "portfolio": "بورتفوليو احترافي مجاني",
        "jobs": "باقة فرص عمل مجانية (AI)",
        "bundle": "حزمة كاملة مجانية (CV + ATS + خطاب)",
        "career_complete": "باقة فرصتك الكاملة™ مجانية (كل الخدمات + البورتفوليو + الانترفيو + 10 فرص عمل)",
    }
    if service_type not in labels:
        raise ValueError("Invalid service_type. Allowed: cv, ats, cover_letter, linkedin, interview_prep, portfolio, jobs, bundle, career_complete.")

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT id FROM users WHERE id = ?"), (user_id,))
    if not cur.fetchone():
        conn.close()
        return None

    if service_type == "cv":
        cur.execute(
            _q("UPDATE users SET cv_quota = COALESCE(cv_quota, 0) + ?, cv_preview_count = 0, subscription_status = 'active' WHERE id = ?"),
            (count, user_id),
        )
    elif service_type == "ats":
        cur.execute(
            _q("UPDATE users SET ats_quota = COALESCE(ats_quota, 0) + ?, subscription_status = 'active' WHERE id = ?"),
            (count, user_id),
        )
    elif service_type == "cover_letter":
        cur.execute(
            _q("UPDATE users SET cl_quota = COALESCE(cl_quota, 0) + ?, subscription_status = 'active' WHERE id = ?"),
            (count, user_id),
        )
    elif service_type == "linkedin":
        cur.execute(
            _q("UPDATE users SET linkedin_quota = COALESCE(linkedin_quota, 0) + ?, subscription_status = 'active' WHERE id = ?"),
            (count, user_id),
        )
    elif service_type == "interview_prep":
        cur.execute(
            _q("UPDATE users SET interview_quota = COALESCE(interview_quota, 0) + ?, subscription_status = 'active' WHERE id = ?"),
            (count, user_id),
        )
    elif service_type == "portfolio":
        cur.execute(
            _q("UPDATE users SET portfolio_quota = COALESCE(portfolio_quota, 0) + ?, subscription_status = 'active' WHERE id = ?"),
            (count, user_id),
        )
    elif service_type == "jobs":
        jobs_to_add = 10 if count == 1 else count
        cur.execute(
            _q("UPDATE users SET jobs_quota = COALESCE(jobs_quota, 0) + ?, subscription_status = 'active' WHERE id = ?"),
            (jobs_to_add, user_id),
        )
        count = jobs_to_add
    elif service_type == "career_complete":
        cur.execute(
            _q("""UPDATE users
                  SET cv_quota = COALESCE(cv_quota, 0) + ?,
                      ats_quota = COALESCE(ats_quota, 0) + ?,
                      cl_quota = COALESCE(cl_quota, 0) + ?,
                      linkedin_quota = COALESCE(linkedin_quota, 0) + ?,
                      jobs_quota = COALESCE(jobs_quota, 0) + ?,
                      interview_quota = COALESCE(interview_quota, 0) + ?,
                      portfolio_quota = COALESCE(portfolio_quota, 0) + ?,
                      cv_preview_count = 0,
                      subscription_status = 'active'
                  WHERE id = ?"""),
            (count, count, count, count, count * 10, count, count, user_id),
        )
    else:  # bundle
        cur.execute(
            _q("""UPDATE users
                  SET cv_quota = COALESCE(cv_quota, 0) + ?,
                      ats_quota = COALESCE(ats_quota, 0) + ?,
                      cl_quota = COALESCE(cl_quota, 0) + ?,
                      cv_preview_count = 0,
                      subscription_status = 'active'
                  WHERE id = ?"""),
            (count, count, count, user_id),
        )

    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    detail_txt = f"تم المنح بواسطة {admin_name} (+{count})"
    if notes and notes.strip():
        detail_txt += f" — {notes.strip()}"
    cur.execute(
        _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
        (user_id, "admin_gift", f"🎁 منحة إدارية: {labels[service_type]}", detail_txt, now_str),
    )

    conn.commit()
    detail = get_subscriber_detail(user_id)
    conn.close()
    return detail


def renew_subscriber_plan(user_id: int, days: int = 30, amount_paid: float = 565.0, plan_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (user_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return None

    now = datetime.utcnow()
    base_dt = now
    existing_exp = (row["subscription_expiry"] or "").strip() if "subscription_expiry" in row.keys() else ""
    if existing_exp:
        try:
            parsed_exp = datetime.strptime(existing_exp[:10], "%Y-%m-%d")
            if parsed_exp > now:
                base_dt = parsed_exp
        except Exception:
            pass
    new_expiry = (base_dt + timedelta(days=days)).strftime("%Y-%m-%d")
    target_plan = plan_name or row["plan_name"]
    new_paid = float(row["total_paid"] or 0) + float(amount_paid)

    cur.execute(
        _q("UPDATE users SET subscription_status = 'active', subscription_expiry = ?, plan_name = ?, total_paid = ? WHERE id = ?"),
        (new_expiry, target_plan, new_paid, user_id)
    )
    cur.execute(
        _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
        (user_id, "subscription_renewed", f"تجديد الاشتراك ({target_plan})", f"تمديد لمدة {days} يوم بمبلغ {amount_paid:.2f} ج.م", now.strftime("%Y-%m-%d %H:%M"))
    )
    conn.commit()
    conn.close()
    return get_subscriber_detail(user_id)


def record_user_usage(user_id: int, metric: str, action_title: str, details: str = ""):
    """Increment usage counter (cvs_generated, ats_audits, cover_letters_generated) and log activity."""
    if metric not in ["cvs_generated", "ats_audits", "cover_letters_generated"]:
        return
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    cur.execute(_q(f"UPDATE users SET {metric} = {metric} + 1 WHERE id = ?"), (user_id,))
    cur.execute(
        _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
        (user_id, metric, action_title, details, now_str)
    )
    conn.commit()
    conn.close()


def get_payment_history(user_id: Optional[int] = None, limit: int = 15) -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    if user_id:
        cur.execute(_q("SELECT id, user_id, order_ref, item_code, item_title, amount_egp, vat_egp, total_egp, payment_method, provider, status, reviewed_by, reviewed_at, review_notes, created_at FROM payments WHERE user_id = ? ORDER BY id DESC LIMIT ?"), (user_id, limit))
    else:
        cur.execute(_q("SELECT id, user_id, order_ref, item_code, item_title, amount_egp, vat_egp, total_egp, payment_method, provider, status, reviewed_by, reviewed_at, review_notes, created_at FROM payments ORDER BY id DESC LIMIT ?"), (limit,))
    cols = ("id", "user_id", "order_ref", "item_code", "item_title", "amount_egp", "vat_egp", "total_egp", "payment_method", "provider", "status", "reviewed_by", "reviewed_at", "review_notes", "created_at")
    rows = [{c: _row_val(r, c) for c in cols} for r in cur.fetchall()]
    conn.close()
    return rows


def consume_user_quota(user_id: int, service_type: str, action_title: str = "", details: str = "") -> Optional[Dict[str, Any]]:
    """Decrement 1-task quota for non-admin user and increment completed usage counter."""
    col_map = {
        "cv": ("cv_quota", "cvs_generated"),
        "ats": ("ats_quota", "ats_audits"),
        "cover_letter": ("cl_quota", "cover_letters_generated"),
        "linkedin": ("linkedin_quota", "linkedin_audits"),
        "interview_prep": ("interview_quota", "interview_preps"),
        "portfolio": ("portfolio_quota", "portfolios_generated"),
    }
    if service_type not in col_map:
        return None
    quota_col, stat_col = col_map[service_type]

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT role_id FROM users WHERE id = ?"), (user_id,))
    r = cur.fetchone()
    if not r:
        conn.close()
        return None

    role_id = _row_val(r, "role_id")
    reset_preview = ", cv_preview_count = 0" if service_type == "cv" else ""
    if role_id == "admin":
        cur.execute(_q(f"UPDATE users SET {stat_col} = COALESCE({stat_col}, 0) + 1{reset_preview} WHERE id = ?"), (user_id,))
    else:
        cur.execute(
            _q(f"UPDATE users SET {quota_col} = CASE WHEN COALESCE({quota_col}, 0) > 0 THEN {quota_col} - 1 ELSE 0 END, {stat_col} = COALESCE({stat_col}, 0) + 1{reset_preview} WHERE id = ?"),
            (user_id,)
        )

    if action_title:
        now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
        cur.execute(
            _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
            (user_id, stat_col, action_title, details, now_str)
        )

    conn.commit()
    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (user_id,))
    updated = _resolve_user_dict(cur.fetchone(), conn)
    conn.close()
    return updated


def consume_jobs_search(
    user_id: int,
    jobs_count: int = 0,
    used_free_tier: bool = False,
    action_title: str = "",
    details: str = "",
) -> Optional[Dict[str, Any]]:
    """Decrement jobs_quota for paid searches (admin exempt) and increment jobs_searches counter."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT role_id FROM users WHERE id = ?"), (user_id,))
    r = cur.fetchone()
    if not r:
        conn.close()
        return None

    role_id = _row_val(r, "role_id")
    if role_id == "admin":
        # Admin: only increment counter, never decrement quota
        cur.execute(
            _q("UPDATE users SET jobs_searches = COALESCE(jobs_searches, 0) + 1 WHERE id = ?"),
            (user_id,)
        )
    elif used_free_tier:
        # Free tier: just log usage, quota not consumed
        cur.execute(
            _q("UPDATE users SET jobs_searches = COALESCE(jobs_searches, 0) + 1 WHERE id = ?"),
            (user_id,)
        )
    else:
        # Paid quota: decrement jobs_quota (floor at 0) and increment counter
        cur.execute(
            _q("UPDATE users SET jobs_quota = CASE WHEN COALESCE(jobs_quota, 0) > 0 THEN jobs_quota - 1 ELSE 0 END, jobs_searches = COALESCE(jobs_searches, 0) + 1 WHERE id = ?"),
            (user_id,)
        )

    if action_title:
        now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
        cur.execute(
            _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
            (user_id, "jobs_search", action_title, details, now_str)
        )

    conn.commit()
    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (user_id,))
    updated = _resolve_user_dict(cur.fetchone(), conn)
    conn.close()
    return updated


def submit_payment_for_review(
    user_id: int,
    order_ref: str,
    item_code: str,
    item_title: str,
    amount_egp: float,
    vat_egp: float,
    total_egp: float,
    payment_method: str,
    provider: str,
    receipt_image: str,
) -> Dict[str, Any]:
    """Save payment with uploaded receipt in 'pending' state until Admin approves."""
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")

    cur.execute(_q("SELECT * FROM payments WHERE order_ref = ?"), (order_ref,))
    if not cur.fetchone():
        cur.execute(
            _q("""INSERT INTO payments (
                user_id, order_ref, item_code, item_title,
                amount_egp, vat_egp, total_egp, payment_method, provider, status, receipt_image, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""),
            (user_id, order_ref, item_code, item_title, amount_egp, vat_egp, total_egp, payment_method, provider, "pending", receipt_image, now_str)
        )
        cur.execute(
            _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
            (user_id, "payment_pending", f"إرسال إيصال سداد للمراجعة: {item_title}", f"مرجع #{order_ref} • {total_egp:.2f} EGP ({payment_method}) — بانتظار موافقة الإدارة", now_str)
        )
        conn.commit()

    cur.execute(_q("SELECT * FROM payments WHERE order_ref = ?"), (order_ref,))
    pay_row = dict(cur.fetchone())
    cur.execute(_q("SELECT * FROM users WHERE id = ?"), (user_id,))
    user_row = cur.fetchone()
    user_dict = _resolve_user_dict(user_row, conn) if user_row else None
    conn.close()
    return {"payment": pay_row, "user": user_dict}


def get_pending_payments() -> List[Dict[str, Any]]:
    """Return all pending payment receipts with subscriber metadata for Admin review."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.*, u.full_name, u.email, u.username, u.phone, u.subscription_status,
               u.cv_quota, u.ats_quota, u.cl_quota, u.linkedin_quota, u.jobs_quota
        FROM payments p
        LEFT JOIN users u ON p.user_id = u.id
        WHERE p.status = 'pending'
        ORDER BY p.id DESC
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def approve_payment(payment_id: int, admin_name: str, quotas: Dict[str, int]) -> Optional[Dict[str, Any]]:
    """Admin approves a pending payment: marks paid, activates user, and grants 1-task quota for the service."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT * FROM payments WHERE id = ?"), (payment_id,))
    pay = cur.fetchone()
    if not pay:
        conn.close()
        return None

    pay_dict = dict(pay)
    if pay_dict["status"] == "paid":
        conn.close()
        return {"payment": pay_dict, "already_approved": True}

    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    today_str = datetime.utcnow().strftime("%Y-%m-%d")
    expiry_str = (datetime.utcnow() + timedelta(days=30)).strftime("%Y-%m-%d")

    cur.execute(
        _q("UPDATE payments SET status = 'paid', reviewed_by = ?, reviewed_at = ? WHERE id = ?"),
        (admin_name, now_str, payment_id)
    )

    uid = pay_dict.get("user_id")
    updated_user = None
    if uid:
        add_cv = int(quotas.get("cv_quota", 0))
        add_ats = int(quotas.get("ats_quota", 0))
        add_cl = int(quotas.get("cl_quota", 0))
        add_li = int(quotas.get("linkedin_quota", 0))
        add_jobs = int(quotas.get("jobs_quota", 0))
        add_iv = int(quotas.get("interview_quota", 0))
        add_port = int(quotas.get("portfolio_quota", 0))
        total_egp = float(pay_dict.get("total_egp") or 0.0)

        cur.execute(
            _q("""UPDATE users SET
                subscription_status = 'active',
                subscription_start = COALESCE(subscription_start, ?),
                subscription_expiry = ?,
                total_paid = COALESCE(total_paid, 0) + ?,
                cv_quota = COALESCE(cv_quota, 0) + ?,
                ats_quota = COALESCE(ats_quota, 0) + ?,
                cl_quota = COALESCE(cl_quota, 0) + ?,
                linkedin_quota = COALESCE(linkedin_quota, 0) + ?,
                jobs_quota = COALESCE(jobs_quota, 0) + ?,
                interview_quota = COALESCE(interview_quota, 0) + ?,
                portfolio_quota = COALESCE(portfolio_quota, 0) + ?
                WHERE id = ?"""),
            (today_str, expiry_str, total_egp, add_cv, add_ats, add_cl, add_li, add_jobs, add_iv, add_port, uid)
        )
        cur.execute(
            _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
            (uid, "subscription_renewed", f"اعتماد السداد وتفعيل الخدمة: {pay_dict['item_title']}", f"مرجع #{pay_dict['order_ref']} • الرصيد المضاف: CV+{add_cv}, ATS+{add_ats}, CL+{add_cl}, LI+{add_li}, Jobs+{add_jobs}, IV+{add_iv}", now_str)
        )
        conn.commit()
        cur.execute(_q("SELECT * FROM users WHERE id = ?"), (uid,))
        u_row = cur.fetchone()
        if u_row:
            updated_user = _resolve_user_dict(u_row, conn)
    else:
        conn.commit()

    cur.execute(_q("SELECT * FROM payments WHERE id = ?"), (payment_id,))
    new_pay = dict(cur.fetchone())
    conn.close()
    return {"payment": new_pay, "user": updated_user}


def reject_payment(payment_id: int, admin_name: str, notes: str = "") -> Optional[Dict[str, Any]]:
    """Admin rejects a pending payment receipt."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT * FROM payments WHERE id = ?"), (payment_id,))
    pay = cur.fetchone()
    if not pay:
        conn.close()
        return None
    pay_dict = dict(pay)
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")

    cur.execute(
        _q("UPDATE payments SET status = 'rejected', reviewed_by = ?, reviewed_at = ?, review_notes = ? WHERE id = ?"),
        (admin_name, now_str, notes, payment_id)
    )
    if pay_dict.get("user_id"):
        cur.execute(
            _q("INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?, ?, ?, ?, ?)"),
            (pay_dict["user_id"], "payment_rejected", f"رفض إيصال السداد: {pay_dict['item_title']}", notes or f"مرجع #{pay_dict['order_ref']}", now_str)
        )
    conn.commit()
    cur.execute(_q("SELECT * FROM payments WHERE id = ?"), (payment_id,))
    new_pay = dict(cur.fetchone())
    conn.close()
    return {"payment": new_pay}


def save_user_draft(user_id: int, draft_data: Dict[str, Any]) -> Dict[str, Any]:
    """Upsert user's multi-session draft data in PostgreSQL/SQLite."""
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    draft_json = json.dumps(draft_data, ensure_ascii=False)

    cur.execute(_q("SELECT user_id FROM user_drafts WHERE user_id = ?"), (user_id,))
    if cur.fetchone():
        cur.execute(
            _q("UPDATE user_drafts SET draft_json = ?, updated_at = ? WHERE user_id = ?"),
            (draft_json, now_str, user_id)
        )
    else:
        cur.execute(
            _q("INSERT INTO user_drafts (user_id, draft_json, updated_at) VALUES (?, ?, ?)"),
            (user_id, draft_json, now_str)
        )
    conn.commit()
    conn.close()
    return {"updated_at": now_str}


def get_user_draft(user_id: int) -> Optional[Dict[str, Any]]:
    """Retrieve user's saved multi-session draft."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT draft_json, updated_at FROM user_drafts WHERE user_id = ?"), (user_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    try:
        data = json.loads(_row_val(row, "draft_json") or "{}")
    except Exception:
        data = {}
    return {"draft": data, "updated_at": _row_val(row, "updated_at")}


def save_user_output(user_id: int, service_type: str, title: str, summary: str, payload: Dict[str, Any]) -> int:
    """Persist generated CV, ATS report, or Cover Letter in user's DB record."""
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    payload_json = json.dumps(payload, ensure_ascii=False)
    sql = "INSERT INTO user_outputs (user_id, service_type, title, summary, payload_json, created_at) VALUES (?, ?, ?, ?, ?, ?)"
    if is_postgres():
        sql += " RETURNING id"
    cur.execute(_q(sql), (user_id, service_type, title, summary, payload_json, now_str))
    new_id = _row_val(cur.fetchone(), 0) if is_postgres() else cur.lastrowid
    conn.commit()
    conn.close()
    return int(new_id)


def get_user_outputs(user_id: int, limit: int = 30) -> List[Dict[str, Any]]:
    """List all saved outputs created by the user."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        _q("SELECT id, service_type, title, summary, payload_json, created_at FROM user_outputs WHERE user_id = ? ORDER BY id DESC LIMIT ?"),
        (user_id, limit)
    )
    items = []
    for r in cur.fetchall():
        d = dict(r)
        try:
            d["payload"] = json.loads(d.pop("payload_json", "{}") or "{}")
        except Exception:
            d["payload"] = {}
        items.append(d)
    conn.close()
    return items


def delete_user_output(user_id: int, output_id: int) -> bool:
    """Delete a single saved output belonging to user_id (and any stored binary files)."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        _q("DELETE FROM user_outputs WHERE id = ? AND user_id = ?"),
        (output_id, user_id),
    )
    deleted = (cur.rowcount or 0) > 0
    if deleted:
        try:
            cur.execute(_q("DELETE FROM stored_files WHERE output_id = ? AND user_id = ?"), (output_id, user_id))
        except Exception:
            pass
    conn.commit()
    conn.close()
    return deleted


def delete_all_user_outputs(user_id: int, service_type: Optional[str] = None) -> int:
    """Delete all saved outputs for user_id (optionally filtered by service_type)."""
    conn = get_conn()
    cur = conn.cursor()
    if service_type and service_type.strip():
        svc = service_type.strip()
        try:
            cur.execute(
                _q("DELETE FROM stored_files WHERE user_id = ? AND output_id IN (SELECT id FROM user_outputs WHERE user_id = ? AND service_type = ?)"),
                (user_id, user_id, svc),
            )
        except Exception:
            pass
        cur.execute(
            _q("DELETE FROM user_outputs WHERE user_id = ? AND service_type = ?"),
            (user_id, svc),
        )
    else:
        try:
            cur.execute(_q("DELETE FROM stored_files WHERE user_id = ?"), (user_id,))
        except Exception:
            pass
        cur.execute(
            _q("DELETE FROM user_outputs WHERE user_id = ?"),
            (user_id,),
        )
    deleted_count = int(cur.rowcount or 0)
    conn.commit()
    conn.close()
    return deleted_count


def save_stored_file(
    url_path: str,
    file_bytes: bytes,
    mime_type: str,
    output_id: Optional[int] = None,
    user_id: Optional[int] = None,
) -> None:
    """Persist a generated file (PDF, DOCX, HTML, JSON, PNG) in DB so it survives container restarts."""
    import base64
    if not url_path or not file_bytes:
        return
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    b64 = base64.b64encode(file_bytes).decode("ascii")
    if is_postgres():
        cur.execute(
            _q("""INSERT INTO stored_files (output_id, user_id, url_path, mime_type, content_b64, created_at)
                  VALUES (?, ?, ?, ?, ?, ?)
                  ON CONFLICT (url_path) DO UPDATE
                  SET content_b64 = EXCLUDED.content_b64,
                      mime_type = EXCLUDED.mime_type,
                      output_id = COALESCE(EXCLUDED.output_id, stored_files.output_id),
                      user_id = COALESCE(EXCLUDED.user_id, stored_files.user_id)"""),
            (output_id, user_id, url_path, mime_type, b64, now_str),
        )
    else:
        cur.execute(
            _q("""INSERT OR REPLACE INTO stored_files (output_id, user_id, url_path, mime_type, content_b64, created_at)
                  VALUES (?, ?, ?, ?, ?, ?)"""),
            (output_id, user_id, url_path, mime_type, b64, now_str),
        )
    conn.commit()
    conn.close()


def get_stored_file(url_path: str) -> Optional[Dict[str, Any]]:
    """Retrieve a persisted file's bytes and mime_type from DB by its /output/... URL path."""
    import base64
    if not url_path:
        return None
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        _q("SELECT mime_type, content_b64, user_id FROM stored_files WHERE url_path = ?"),
        (url_path,),
    )
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    try:
        raw_bytes = base64.b64decode(_row_val(row, "content_b64"))
        return {
            "mime_type": _row_val(row, "mime_type"),
            "content": raw_bytes,
            "user_id": _row_val(row, "user_id"),
        }
    except Exception:
        return None


def save_pending_order(order_ref: str, item_code: str, provider: str, user_id: int, now_ts: float) -> None:
    """Persist a pending checkout order in DB and prune expired (>1h) entries."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("DELETE FROM pending_orders WHERE created_ts < ?"), (now_ts - 3600,))
    cur.execute(_q("DELETE FROM pending_orders WHERE order_ref = ?"), (order_ref,))
    cur.execute(
        _q("INSERT INTO pending_orders (order_ref, item_code, provider, user_id, created_ts) VALUES (?, ?, ?, ?, ?)"),
        (order_ref, item_code, provider, user_id, now_ts),
    )
    conn.commit()
    conn.close()


def get_and_delete_pending_order(order_ref: str, now_ts: float) -> Optional[Dict[str, Any]]:
    """Retrieve a non-expired pending checkout order and consume it atomically."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT order_ref, item_code, provider, user_id, created_ts FROM pending_orders WHERE order_ref = ?"), (order_ref,))
    row = cur.fetchone()
    if not row:
        conn.close()
        return None
    item = {
        "order_ref": _row_val(row, "order_ref"),
        "item_code": _row_val(row, "item_code"),
        "provider": _row_val(row, "provider"),
        "user_id": _row_val(row, "user_id"),
        "created_ts": float(_row_val(row, "created_ts") or 0),
    }
    cur.execute(_q("DELETE FROM pending_orders WHERE order_ref = ?"), (order_ref,))
    conn.commit()
    conn.close()
    if now_ts - item["created_ts"] > 3600:
        return None
    return item


def update_user_output_payload(user_id: int, output_id: int, payload: Dict[str, Any]) -> bool:
    """Update payload_json on an existing user_outputs row."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        _q("UPDATE user_outputs SET payload_json = ? WHERE id = ? AND user_id = ?"),
        (json.dumps(payload, ensure_ascii=False), output_id, user_id),
    )
    changed = (cur.rowcount or 0) > 0
    conn.commit()
    conn.close()
    return changed


def save_contact_message(name: str, email: str, subject: str, message: str) -> Dict[str, Any]:
    """Persist a public or in-app contact inquiry."""
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    sql = "INSERT INTO contact_messages (name, email, subject, message, created_at) VALUES (?, ?, ?, ?, ?)"
    if is_postgres():
        sql += " RETURNING id"
    cur.execute(_q(sql), (name, email, subject, message, now_str))
    new_id = _row_val(cur.fetchone(), 0) if is_postgres() else cur.lastrowid
    conn.commit()
    conn.close()
    return {"id": new_id, "created_at": now_str}


def list_contact_messages(limit: int = 100) -> List[Dict[str, Any]]:
    """List contact inquiries newest first (Admin Inbox)."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        _q("SELECT id, name, email, subject, message, created_at, COALESCE(status, 'new') AS status FROM contact_messages ORDER BY id DESC LIMIT ?"),
        (limit,),
    )
    rows = [
        {
            "id": _row_val(r, "id"),
            "name": _row_val(r, "name"),
            "email": _row_val(r, "email"),
            "subject": _row_val(r, "subject"),
            "message": _row_val(r, "message"),
            "created_at": _row_val(r, "created_at"),
            "status": _row_val(r, "status") or "new",
        }
        for r in cur.fetchall()
    ]
    conn.close()
    return rows


def update_contact_message_status(msg_id: int, status: str) -> bool:
    """Update status ('new' | 'read' | 'replied') of a contact inquiry."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("UPDATE contact_messages SET status = ? WHERE id = ?"), (status, msg_id))
    changed = (cur.rowcount or 0) > 0
    conn.commit()
    conn.close()
    return changed


def delete_contact_message(msg_id: int) -> bool:
    """Delete a contact inquiry by ID."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("DELETE FROM contact_messages WHERE id = ?"), (msg_id,))
    changed = (cur.rowcount or 0) > 0
    conn.commit()
    conn.close()
    return changed


def save_portfolio(
    user_id: int,
    slug: str,
    title: str,
    language: str,
    theme: str,
    html_content: str,
) -> str:
    """Persist or update a live public portfolio by slug."""
    conn = get_conn()
    cur = conn.cursor()
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
    cur.execute(_q("SELECT id FROM portfolios WHERE slug = ?"), (slug,))
    if cur.fetchone():
        cur.execute(
            _q("UPDATE portfolios SET user_id = ?, title = ?, language = ?, theme = ?, html_content = ?, created_at = ? WHERE slug = ?"),
            (user_id, title, language, theme, html_content, now_str, slug),
        )
    else:
        cur.execute(
            _q("INSERT INTO portfolios (user_id, slug, title, language, theme, html_content, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)"),
            (user_id, slug, title, language, theme, html_content, now_str),
        )
    conn.commit()
    conn.close()
    return slug


def get_portfolio_by_slug(slug: str) -> Optional[Dict[str, Any]]:
    """Retrieve a live public portfolio by its URL slug."""
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(_q("SELECT id, user_id, slug, title, language, theme, html_content, created_at FROM portfolios WHERE slug = ?"), (slug,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    cols = ("id", "user_id", "slug", "title", "language", "theme", "html_content", "created_at")
    return {c: _row_val(row, c) for c in cols}
