/**
 * HirePath AI™ — Vercel Functions Backup Edition
 * Stack: Hono + Neon Postgres (Serverless) + Gemini REST API
 */

import { Hono } from "hono";
import { cors } from "hono/cors";
import { getCookie, setCookie, deleteCookie } from "hono/cookie";
import { getDb, type DbClient } from "./lib/db.js";
import { generateToken, hashPassword, verifyPassword } from "./lib/crypto.js";
import { generateWithGemini, generateWithGeminiVision, getGeminiApiKeys, type GeminiEnv } from "./lib/gemini.js";
import {
  buildCVPrompt,
  CV_SYSTEM_INSTRUCTION,
  extractJsonObject,
  sanitizeGeneratedCV,
} from "./lib/cv_prompt.js";
import {
  ATS_SYSTEM_INSTRUCTION,
  cleanHtmlResponse,
  COVER_LETTER_SYSTEM_INSTRUCTION,
  generatePortfolioSlug,
  INTERVIEW_SYSTEM_INSTRUCTION,
  JOBS_SYSTEM_INSTRUCTION,
  langInstruction,
  LINKEDIN_SYSTEM_INSTRUCTION,
  PORTFOLIO_SYSTEM_INSTRUCTION,
} from "./lib/studios.js";
import { APP_HTML } from "./ui.js";
import { LANDING_HTML } from "./landing.js";
import { LOGIN_HTML } from "./login.js";

interface Env extends GeminiEnv {
  DB: DbClient;
  ALLOWED_ORIGINS?: string;
}

interface SessionUser {
  id: number;
  username: string;
  email: string;
  full_name: string;
  phone: string;
  company: string;
  role_id: string;
  plan_name: string;
  subscription_status: string;
  subscription_expiry: string | null;
  cv_quota: number;
  ats_quota: number;
  cl_quota: number;
  permissions: string[];
}

const SESSION_COOKIE = "cvstudio_session";
const SESSION_DAYS = 14;

const app = new Hono<{ Bindings: Env; Variables: { user: SessionUser | null } }>();

// Populate Node.js env + lazy Neon Postgres adapter for every request on Vercel
app.use("*", async (c, next) => {
  const envObj = ((c as unknown as { env?: Env }).env ??= {} as Env);
  envObj.GEMINI_API_KEY = envObj.GEMINI_API_KEY || process.env.GEMINI_API_KEY;
  envObj.GOOGLE_API_KEY = envObj.GOOGLE_API_KEY || process.env.GOOGLE_API_KEY;
  envObj.GEMINI_API_KEY_2 = envObj.GEMINI_API_KEY_2 || process.env.GEMINI_API_KEY_2;
  envObj.GEMINI_API_KEY_3 = envObj.GEMINI_API_KEY_3 || process.env.GEMINI_API_KEY_3;
  envObj.GEMINI_API_KEYS = envObj.GEMINI_API_KEYS || process.env.GEMINI_API_KEYS;
  envObj.ALLOWED_ORIGINS = envObj.ALLOWED_ORIGINS || process.env.ALLOWED_ORIGINS;
  envObj.DB = getDb();
  await next();
});

app.use("/api/*", cors({ origin: (o) => o || "*", credentials: true }));

function nowIso(): string {
  return new Date().toISOString();
}

function addDaysIso(days: number): string {
  return new Date(Date.now() + days * 86400_000).toISOString();
}

async function resolveSessionUser(c: {
  env: Env;
  req: { header: (k: string) => string | undefined };
}): Promise<SessionUser | null> {
  const authHeader = c.req.header("Authorization") || "";
  const token = authHeader.startsWith("Bearer ")
    ? authHeader.slice(7).trim()
    : c.req.header("X-Auth-Token")?.trim() ||
      getCookie(c as never, SESSION_COOKIE) ||
      "";
  if (!token) return null;

  const row = await c.env.DB.prepare(
    `SELECT u.id, u.username, u.email, u.full_name, u.phone, u.company,
            u.role_id, u.plan_name, u.subscription_status, u.subscription_expiry,
            u.cv_quota, u.ats_quota, u.cl_quota, u.custom_permissions,
            r.permissions AS role_permissions, s.expires_at
     FROM sessions s
     JOIN users u ON u.id = s.user_id
     LEFT JOIN roles r ON r.role_id = u.role_id
     WHERE s.token = ?1`
  )
    .bind(token)
    .first<Record<string, unknown>>();

  if (!row) return null;
  if (typeof row.expires_at === "string" && row.expires_at < nowIso()) {
    await c.env.DB.prepare("DELETE FROM sessions WHERE token = ?1").bind(token).run();
    return null;
  }

  let permissions: string[] = [];
  const rawPerms = (row.custom_permissions || row.role_permissions || "[]") as string;
  try {
    permissions = JSON.parse(rawPerms);
  } catch {
    permissions = [];
  }

  return {
    id: Number(row.id),
    username: String(row.username),
    email: String(row.email),
    full_name: String(row.full_name),
    phone: String(row.phone || ""),
    company: String(row.company || ""),
    role_id: String(row.role_id),
    plan_name: String(row.plan_name || "Basic"),
    subscription_status: String(row.subscription_status || "active"),
    subscription_expiry: row.subscription_expiry ? String(row.subscription_expiry) : null,
    cv_quota: Number(row.cv_quota || 0),
    ats_quota: Number(row.ats_quota || 0),
    cl_quota: Number(row.cl_quota || 0),
    permissions,
  };
}

// ---------- Health & Status ----------

app.get("/api/health", async (c) => {
  try {
    const check = await c.env.DB.prepare("SELECT 1 AS ok").first<{ ok: number }>();
    return c.json({
      status: "ok",
      runtime: "vercel-functions",
      database: check?.ok === 1 ? "neon-postgres-connected" : "neon-error",
      timestamp: nowIso(),
    });
  } catch (err) {
    console.error("Health check failed:", err);
    return c.json(
      {
        status: "degraded",
        runtime: "vercel-functions",
        database: "error",
        hint: err instanceof Error ? err.message : "Database unavailable",
      },
      500
    );
  }
});

app.get("/api/db-status", async (c) => {
  try {
    await c.env.DB.prepare("SELECT 1").first();
    return c.json({
      engine: "Neon Postgres (Vercel)",
      short_name: "Neon PG",
      is_external: true,
      connected: true,
    });
  } catch {
    return c.json({ engine: "Neon Postgres", short_name: "Neon PG", connected: false }, 500);
  }
});

app.get("/api/payments/config", (c) =>
  c.json({
    enabled: false,
    provider: "manual_transfer",
    message: "Payments config active (Vercel Backup Edition).",
  })
);

// ---------- Authentication ----------

app.post("/api/auth/register", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as Record<string, string>;
  const email = (body.email || "").trim().toLowerCase();
  const password = body.password || "";
  const fullName = (body.full_name || body.name || "").trim();
  const phone = (body.phone || "").trim();
  const username = (body.username || email.split("@")[0] || "").trim().toLowerCase();

  if (!email || !password || !fullName) {
    return c.json({ detail: "الاسم والبريد الإلكتروني وكلمة المرور مطلوبة." }, 400);
  }
  if (password.length < 6) {
    return c.json({ detail: "كلمة المرور يجب أن تكون 6 أحرف على الأقل." }, 400);
  }

  const existing = await c.env.DB.prepare(
    "SELECT id FROM users WHERE email = ?1 OR username = ?2"
  )
    .bind(email, username)
    .first();
  if (existing) {
    return c.json({ detail: "هذا البريد الإلكتروني أو اسم المستخدم مسجّل بالفعل." }, 409);
  }

  // Auto-promote the very first registered account to platform admin if no admin exists yet.
  const adminCheck = await c.env.DB.prepare(
    "SELECT COUNT(*) AS cnt FROM users WHERE role_id = 'admin'"
  ).first<{ cnt: number }>();
  const isFirstAdmin = Number(adminCheck?.cnt || 0) === 0;
  const assignedRole = isFirstAdmin ? "admin" : "basic";
  const assignedPlan = isFirstAdmin ? "Enterprise" : "Basic";
  const assignedPerms = isFirstAdmin
    ? [
        "create_cv",
        "ats_audit",
        "cover_letter",
        "export_pdf",
        "view_subscribers",
        "manage_roles",
        "manage_settings",
      ]
    : ["create_cv", "export_pdf"];

  const passwordHash = await hashPassword(password);
  const createdAt = nowIso();
  const insert = await c.env.DB.prepare(
    `INSERT INTO users (username, email, password_hash, full_name, phone, role_id, plan_name, subscription_status, created_at, last_login)
     VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, 'active', ?8, ?8)`
  )
    .bind(username, email, passwordHash, fullName, phone, assignedRole, assignedPlan, createdAt)
    .run();

  const userId = Number(insert.meta.last_row_id);
  const token = generateToken();
  await c.env.DB.prepare(
    "INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?1, ?2, ?3, ?4)"
  )
    .bind(token, userId, createdAt, addDaysIso(SESSION_DAYS))
    .run();

  setCookie(c, SESSION_COOKIE, token, {
    httpOnly: true,
    secure: true,
    sameSite: "Lax",
    maxAge: SESSION_DAYS * 86400,
    path: "/",
  });

  return c.json({
    token,
    user: {
      id: userId,
      username,
      email,
      full_name: fullName,
      role_id: assignedRole,
      plan_name: assignedPlan,
      subscription_status: "active",
      permissions: assignedPerms,
    },
  });
});

app.post("/api/auth/login", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as Record<string, string>;
  const identifier = (body.email || body.username || "").trim().toLowerCase();
  const password = body.password || "";

  if (!identifier || !password) {
    return c.json({ detail: "أدخل البريد الإلكتروني وكلمة المرور." }, 400);
  }

  const row = await c.env.DB.prepare(
    `SELECT u.id, u.username, u.email, u.password_hash, u.full_name, u.phone, u.company,
            u.role_id, u.plan_name, u.subscription_status, u.subscription_expiry,
            u.cv_quota, u.ats_quota, u.cl_quota, u.custom_permissions,
            r.permissions AS role_permissions
     FROM users u
     LEFT JOIN roles r ON r.role_id = u.role_id
     WHERE lower(u.email) = ?1 OR lower(u.username) = ?1`
  )
    .bind(identifier)
    .first<Record<string, unknown>>();

  if (!row) {
    return c.json({ detail: "بيانات الدخول غير صحيحة." }, 401);
  }
  if (!(await verifyPassword(password, String(row.password_hash)))) {
    return c.json({ detail: "بيانات الدخول غير صحيحة." }, 401);
  }

  const token = generateToken();
  const now = nowIso();
  await c.env.DB.batch([
    c.env.DB.prepare(
      "INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?1, ?2, ?3, ?4)"
    ).bind(token, Number(row.id), now, addDaysIso(SESSION_DAYS)),
    c.env.DB.prepare("UPDATE users SET last_login = ?1 WHERE id = ?2").bind(now, Number(row.id)),
  ]);

  setCookie(c, SESSION_COOKIE, token, {
    httpOnly: true,
    secure: true,
    sameSite: "Lax",
    maxAge: SESSION_DAYS * 86400,
    path: "/",
  });

  let permissions: string[] = [];
  try {
    permissions = JSON.parse(String(row.custom_permissions || row.role_permissions || "[]"));
  } catch {
    permissions = [];
  }

  return c.json({
    token,
    user: {
      id: Number(row.id),
      username: String(row.username),
      email: String(row.email),
      full_name: String(row.full_name),
      phone: String(row.phone || ""),
      company: String(row.company || ""),
      role_id: String(row.role_id),
      plan_name: String(row.plan_name || "Basic"),
      subscription_status: String(row.subscription_status || "active"),
      subscription_expiry: row.subscription_expiry ? String(row.subscription_expiry) : null,
      cv_quota: Number(row.cv_quota || 0),
      ats_quota: Number(row.ats_quota || 0),
      cl_quota: Number(row.cl_quota || 0),
      permissions,
    },
  });
});

app.post("/api/auth/verify", async (c) => {
  const user = await resolveSessionUser(c);
  if (!user) return c.json({ valid: false }, 401);
  return c.json({ valid: true, user });
});

app.post("/api/auth/logout", async (c) => {
  const authHeader = c.req.header("Authorization") || "";
  const token = authHeader.startsWith("Bearer ")
    ? authHeader.slice(7).trim()
    : getCookie(c, SESSION_COOKIE) || c.req.header("X-Auth-Token") || "";
  if (token) {
    await c.env.DB.prepare("DELETE FROM sessions WHERE token = ?1").bind(token).run();
  }
  deleteCookie(c, SESSION_COOKIE, { path: "/" });
  return c.json({ status: "logged_out" });
});

app.post("/api/auth/change-password", async (c) => {
  const user = await resolveSessionUser(c);
  if (!user) return c.json({ detail: "يجب تسجيل الدخول أولاً." }, 401);

  const body = (await c.req.json().catch(() => ({}))) as {
    current_password?: string;
    new_password?: string;
  };
  const currentPassword = body.current_password || "";
  const newPassword = body.new_password || "";

  if (!currentPassword || !newPassword) {
    return c.json({ detail: "أدخل كلمة المرور الحالية والجديدة." }, 400);
  }
  if (newPassword.length < 6) {
    return c.json({ detail: "كلمة المرور الجديدة يجب أن تكون 6 أحرف على الأقل." }, 400);
  }

  const row = await c.env.DB.prepare("SELECT password_hash FROM users WHERE id = ?1")
    .bind(user.id)
    .first<{ password_hash: string }>();
  if (!row || !(await verifyPassword(currentPassword, row.password_hash))) {
    return c.json({ detail: "كلمة المرور الحالية غير صحيحة." }, 400);
  }

  const newHash = await hashPassword(newPassword);
  await c.env.DB.prepare("UPDATE users SET password_hash = ?1 WHERE id = ?2")
    .bind(newHash, user.id)
    .run();

  return c.json({ status: "success", message: "تم تحديث كلمة المرور بنجاح." });
});

app.get("/api/plans", (c) =>
  c.json({
    promo: {
      active: false,
      discount_percent: 0,
      label_ar: "",
      label_en: "",
    },
    plans: [],
    bundles: [
      {
        code: "career_complete",
        name_ar: "باقة «فرصتك الكاملة™»",
        regular_price_egp: 350,
        price_egp: 350,
        desc_ar: "جميع خدمات المنصة + البورتفوليو + الانترفيو + 10 فرص عمل",
        popular: true,
      },
      {
        code: "vip_bundle",
        name_ar: "باقة التقديم المهني الشاملة VIP",
        regular_price_egp: 200,
        price_egp: 200,
        desc_ar: "CV + فحص ATS + خطاب تقديم + تحسين LinkedIn",
      },
      {
        code: "bundle",
        name_ar: "الحزمة الكاملة للتقديم الوظيفي",
        regular_price_egp: 125,
        price_egp: 125,
        desc_ar: "سيرة ذاتية + فحص ATS + خطاب تقديم تنفيذي",
      },
    ],
    services: [
      { code: "tailor", name_ar: "إنشاء سيرة ذاتية احترافية بالذكاء الاصطناعي", regular_price_egp: 100, price_egp: 100 },
      { code: "ats", name_ar: "فحص ATS عميق + تقرير شامل", regular_price_egp: 45, price_egp: 45 },
      { code: "cover_letter", name_ar: "خطاب تقديم تنفيذي مخصص", regular_price_egp: 35, price_egp: 35 },
      { code: "linkedin", name_ar: "تحسين ملف LinkedIn الشامل (SEO + About)", regular_price_egp: 100, price_egp: 100 },
      { code: "interview_prep", name_ar: "التجهيز الاحترافي للانترفيو لوظيفة محددة", regular_price_egp: 75, price_egp: 75 },
      { code: "portfolio", name_ar: "استوديو البورتفوليو الاحترافي (رابط حي)", regular_price_egp: 100, price_egp: 100 },
      { code: "jobs_pack", name_ar: "باقة 10 فرص عمل مخصصة بالذكاء الاصطناعي", regular_price_egp: 45, price_egp: 45 },
      { code: "egypt_jobs_pack", name_ar: "بحث وظائف مصر (5 مرات / 25 وظيفة)", regular_price_egp: 25, price_egp: 25 },
    ],
  })
);

// ---------- Admin CRM, RBAC & Contact Inbox (Cloudflare D1) ----------

async function requireAdmin(c: {
  env: Env;
  req: { header: (k: string) => string | undefined };
}): Promise<SessionUser | null> {
  const user = await resolveSessionUser(c);
  if (!user || user.role_id !== "admin") return null;
  return user;
}

app.get("/api/admin/stats", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const [usersRow, proRow, outputsRow, pfRow, msgRow] = await Promise.all([
    c.env.DB.prepare("SELECT COUNT(*) AS cnt FROM users").first<{ cnt: number }>(),
    c.env.DB.prepare("SELECT COUNT(*) AS cnt FROM users WHERE role_id = 'pro'").first<{ cnt: number }>(),
    c.env.DB.prepare("SELECT COUNT(*) AS cnt FROM user_outputs").first<{ cnt: number }>(),
    c.env.DB.prepare("SELECT COUNT(*) AS cnt FROM portfolios").first<{ cnt: number }>(),
    c.env.DB.prepare("SELECT COUNT(*) AS cnt FROM contact_messages").first<{ cnt: number }>(),
  ]);
  return c.json({
    total_users: Number(usersRow?.cnt || 0),
    pro_users: Number(proRow?.cnt || 0),
    total_outputs: Number(outputsRow?.cnt || 0),
    total_portfolios: Number(pfRow?.cnt || 0),
    total_messages: Number(msgRow?.cnt || 0),
  });
});

app.get("/api/subscribers", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const { results } = await c.env.DB.prepare(
    `SELECT id, username, email, full_name, phone, company, role_id, plan_name,
            subscription_status, subscription_expiry, total_paid,
            cvs_generated, ats_audits, cover_letters_generated, linkedin_audits,
            jobs_searches, interview_preps, portfolios_generated,
            cv_quota, ats_quota, cl_quota, linkedin_quota, interview_quota, jobs_quota,
            created_at, last_login
     FROM users ORDER BY id DESC`
  ).all();
  return c.json({ subscribers: results || [] });
});

app.post("/api/subscribers", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const body = (await c.req.json().catch(() => ({}))) as Record<string, string>;
  const email = (body.email || "").trim().toLowerCase();
  const fullName = (body.full_name || "").trim();
  const password = body.password || "HirePath@2027";
  const username = (body.username || email.split("@")[0] || "").trim().toLowerCase();
  const roleId = ["admin", "pro", "basic"].includes(body.role_id) ? body.role_id : "basic";
  const planName = (body.plan_name || (roleId === "admin" ? "Enterprise" : roleId === "pro" ? "PRO" : "Basic")).trim();
  const phone = (body.phone || "").trim();

  if (!email || !fullName || !username) {
    return c.json({ detail: "الاسم والبريد الإلكتروني واسم المستخدم مطلوبة." }, 400);
  }
  const exists = await c.env.DB.prepare("SELECT id FROM users WHERE lower(email)=?1 OR lower(username)=?2")
    .bind(email, username)
    .first();
  if (exists) {
    return c.json({ detail: "هذا الحساب مسجّل بالفعل." }, 409);
  }
  const hash = await hashPassword(password);
  const now = nowIso();
  const expiry = roleId === "pro" || roleId === "admin" ? addDaysIso(30).slice(0, 10) : null;
  const ins = await c.env.DB.prepare(
    `INSERT INTO users (username, email, password_hash, full_name, phone, role_id, plan_name, subscription_status, subscription_start, subscription_expiry, created_at)
     VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, 'active', ?8, ?9, ?10)`
  )
    .bind(username, email, hash, fullName, phone, roleId, planName, now.slice(0, 10), expiry, now)
    .run();
  return c.json({ status: "created", id: Number(ins.meta.last_row_id) });
});

app.get("/api/subscribers/:id", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const id = Number(c.req.param("id"));
  const user = await c.env.DB.prepare(
    `SELECT u.id, u.username, u.email, u.full_name, u.phone, u.company, u.role_id, u.plan_name,
            u.subscription_status, u.subscription_start, u.subscription_expiry, u.total_paid,
            u.cvs_generated, u.ats_audits, u.cover_letters_generated, u.linkedin_audits,
            u.jobs_searches, u.interview_preps, u.portfolios_generated,
            u.cv_quota, u.ats_quota, u.cl_quota, u.linkedin_quota, u.interview_quota, u.jobs_quota, u.portfolio_quota,
            u.custom_permissions, u.created_at, u.last_login,
            r.permissions AS role_permissions
     FROM users u LEFT JOIN roles r ON r.role_id = u.role_id WHERE u.id = ?1`
  )
    .bind(id)
    .first<Record<string, unknown>>();
  if (!user) return c.json({ detail: "Subscriber not found" }, 404);

  const [logsRes, outsRes] = await Promise.all([
    c.env.DB.prepare(
      "SELECT id, action_type, title, details, created_at FROM activity_logs WHERE user_id = ?1 ORDER BY id DESC LIMIT 30"
    )
      .bind(id)
      .all(),
    c.env.DB.prepare(
      "SELECT id, service_type, title, summary, created_at FROM user_outputs WHERE user_id = ?1 ORDER BY id DESC LIMIT 30"
    )
      .bind(id)
      .all(),
  ]);

  let effPerms: string[] = [];
  try {
    effPerms = JSON.parse(String(user.custom_permissions || user.role_permissions || "[]"));
  } catch {
    effPerms = [];
  }

  return c.json({
    subscriber: { ...user, permissions: effPerms },
    activity_logs: logsRes.results || [],
    outputs: outsRes.results || [],
  });
});

app.put("/api/subscribers/:id", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const id = Number(c.req.param("id"));
  const body = (await c.req.json().catch(() => ({}))) as {
    role_id?: string;
    plan_name?: string;
    subscription_status?: string;
    custom_permissions?: string[] | null;
  };
  const roleId = ["admin", "pro", "basic", "enterprise"].includes(String(body.role_id))
    ? String(body.role_id)
    : "basic";
  const status = ["active", "suspended", "pending"].includes(String(body.subscription_status))
    ? String(body.subscription_status)
    : "active";
  const planName = (
    body.plan_name ||
    (roleId === "admin" ? "Enterprise" : roleId === "pro" ? "PRO" : "Basic")
  ).trim();

  if (body.custom_permissions === null) {
    await c.env.DB.prepare(
      "UPDATE users SET role_id=?1, plan_name=?2, subscription_status=?3, custom_permissions=NULL WHERE id=?4"
    )
      .bind(roleId, planName, status, id)
      .run();
  } else if (Array.isArray(body.custom_permissions)) {
    await c.env.DB.prepare(
      "UPDATE users SET role_id=?1, plan_name=?2, subscription_status=?3, custom_permissions=?4 WHERE id=?5"
    )
      .bind(roleId, planName, status, JSON.stringify(body.custom_permissions), id)
      .run();
  } else {
    await c.env.DB.prepare(
      "UPDATE users SET role_id=?1, plan_name=?2, subscription_status=?3 WHERE id=?4"
    )
      .bind(roleId, planName, status, id)
      .run();
  }

  await c.env.DB.prepare(
    "INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?1, 'admin_update', ?2, ?3, ?4)"
  )
    .bind(
      id,
      "تحديث بيانات أو صلاحيات المشترك",
      "تم حفظ التعديلات الإدارية في قاعدة البيانات",
      nowIso()
    )
    .run();

  return c.json({ status: "updated" });
});

app.post("/api/subscribers/:id/renew", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const id = Number(c.req.param("id"));
  const row = await c.env.DB.prepare("SELECT subscription_expiry FROM users WHERE id = ?1")
    .bind(id)
    .first<{ subscription_expiry: string | null }>();
  if (!row) return c.json({ detail: "Subscriber not found" }, 404);

  const todayMs = Date.now();
  const existingMs = row.subscription_expiry ? Date.parse(row.subscription_expiry) : 0;
  const baseMs = Number.isFinite(existingMs) && existingMs > todayMs ? existingMs : todayMs;
  const newExpiry = new Date(baseMs + 30 * 86400_000).toISOString().slice(0, 10);

  await c.env.DB.prepare(
    "UPDATE users SET subscription_expiry = ?1, subscription_status = 'active' WHERE id = ?2"
  )
    .bind(newExpiry, id)
    .run();
  await c.env.DB.prepare(
    "INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?1, 'renew', ?2, ?3, ?4)"
  )
    .bind(id, "تجديد الاشتراك (+30 يوم)", `تم التمديد حتى ${newExpiry}`, nowIso())
    .run();
  return c.json({ status: "renewed", subscription_expiry: newExpiry });
});

app.post("/api/subscribers/:id/grant-task", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const id = Number(c.req.param("id"));
  const body = (await c.req.json().catch(() => ({}))) as {
    task_type?: string;
    amount?: number;
    note?: string;
  };
  const taskType = body.task_type || "cv";
  const amount = Math.max(1, Math.min(100, Number(body.amount || 1)));
  const note = (body.note || "منحة مجانية من مدير المنصة").trim();

  if (taskType === "career_complete") {
    await c.env.DB.prepare(
      `UPDATE users SET
        cv_quota = COALESCE(cv_quota,0) + 1,
        ats_quota = COALESCE(ats_quota,0) + 1,
        cl_quota = COALESCE(cl_quota,0) + 1,
        linkedin_quota = COALESCE(linkedin_quota,0) + 1,
        interview_quota = COALESCE(interview_quota,0) + 1,
        portfolio_quota = COALESCE(portfolio_quota,0) + 1,
        jobs_quota = COALESCE(jobs_quota,0) + 10
       WHERE id = ?1`
    )
      .bind(id)
      .run();
  } else {
    const colMap: Record<string, string> = {
      cv: "cv_quota",
      ats: "ats_quota",
      cl: "cl_quota",
      linkedin: "linkedin_quota",
      interview: "interview_quota",
      jobs: "jobs_quota",
      portfolio: "portfolio_quota",
    };
    const col = colMap[taskType];
    if (!col) return c.json({ detail: "Invalid task_type" }, 400);
    await c.env.DB.prepare(`UPDATE users SET ${col} = COALESCE(${col}, 0) + ?1 WHERE id = ?2`)
      .bind(amount, id)
      .run();
  }

  await c.env.DB.prepare(
    "INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?1, 'grant', ?2, ?3, ?4)"
  )
    .bind(id, `منحة مجانية: +${amount} ${taskType}`, note, nowIso())
    .run();

  return c.json({ status: "granted", task_type: taskType, amount });
});

app.post("/api/subscribers/:id/reset-password", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const id = Number(c.req.param("id"));
  const body = (await c.req.json().catch(() => ({}))) as { new_password?: string };
  const newPassword = (body.new_password || "").trim();
  if (newPassword.length < 6) {
    return c.json({ detail: "كلمة المرور الجديدة يجب أن تكون 6 أحرف على الأقل." }, 400);
  }
  const newHash = await hashPassword(newPassword);
  await c.env.DB.prepare("UPDATE users SET password_hash = ?1 WHERE id = ?2")
    .bind(newHash, id)
    .run();
  await c.env.DB.prepare(
    "INSERT INTO activity_logs (user_id, action_type, title, details, created_at) VALUES (?1, 'password_reset', ?2, ?3, ?4)"
  )
    .bind(id, "تعيين كلمة مرور جديدة", "تم التحديث من لوحة مدير المنصة (Web Crypto)", nowIso())
    .run();
  return c.json({ status: "success" });
});

app.delete("/api/subscribers/:id", async (c) => {
  const admin = await requireAdmin(c);
  if (!admin) return c.json({ detail: "Admin access required." }, 403);
  const id = Number(c.req.param("id"));
  if (id === admin.id) {
    return c.json({ detail: "لا يمكنك حذف حساب مدير المنصة الحالي." }, 400);
  }
  await c.env.DB.prepare("DELETE FROM users WHERE id = ?1").bind(id).run();
  return c.json({ status: "deleted" });
});

app.get("/api/roles-permissions", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const { results } = await c.env.DB.prepare("SELECT * FROM roles ORDER BY role_id").all();
  return c.json({
    roles: (results || []).map((r) => ({
      ...r,
      permissions: JSON.parse(String((r as Record<string, unknown>).permissions || "[]")),
    })),
    all_permissions: [
      { key: "create_cv", label_ar: "إنشاء وتوليد السير الذاتية" },
      { key: "ats_audit", label_ar: "محلل التوافق وسحابة الكلمات" },
      { key: "cover_letter", label_ar: "استوديو خطابات التقديم" },
      { key: "export_pdf", label_ar: "تصدير Word و PDF" },
      { key: "view_subscribers", label_ar: "إدارة المشتركين والعملاء (CRM)" },
      { key: "manage_roles", label_ar: "إدارة الصلاحيات والأدوار" },
      { key: "manage_settings", label_ar: "إعدادات الذكاء الاصطناعي والنظام" },
    ],
  });
});

app.put("/api/roles/:role_id/permissions", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const roleId = c.req.param("role_id");
  const body = (await c.req.json().catch(() => ({}))) as { permissions?: string[] };
  const perms = Array.isArray(body.permissions) ? body.permissions : [];
  await c.env.DB.prepare("UPDATE roles SET permissions = ?1 WHERE role_id = ?2")
    .bind(JSON.stringify(perms), roleId)
    .run();
  return c.json({ status: "updated", role_id: roleId, permissions: perms });
});

app.get("/api/admin/messages", async (c) => {
  if (!(await requireAdmin(c))) return c.json({ detail: "Admin access required." }, 403);
  const { results } = await c.env.DB.prepare(
    "SELECT id, name, email, subject, message, status, created_at FROM contact_messages ORDER BY id DESC LIMIT 100"
  ).all();
  return c.json({ messages: results || [] });
});

// ---------- Drafts & Outputs ----------

app.get("/api/user/draft", async (c) => {
  const user = await resolveSessionUser(c);
  if (!user) return c.json({ detail: "Unauthorized" }, 401);
  const row = await c.env.DB.prepare(
    "SELECT draft_json, updated_at FROM user_drafts WHERE user_id = ?1"
  )
    .bind(user.id)
    .first<{ draft_json: string; updated_at: string }>();
  return c.json({
    draft: row ? JSON.parse(row.draft_json) : null,
    updated_at: row?.updated_at ?? null,
  });
});

app.put("/api/user/draft", async (c) => {
  const user = await resolveSessionUser(c);
  if (!user) return c.json({ detail: "Unauthorized" }, 401);
  const body = await c.req.json().catch(() => ({}));
  const now = nowIso();
  await c.env.DB.prepare(
    `INSERT INTO user_drafts (user_id, draft_json, updated_at)
     VALUES (?1, ?2, ?3)
     ON CONFLICT(user_id) DO UPDATE SET draft_json = excluded.draft_json, updated_at = excluded.updated_at`
  )
    .bind(user.id, JSON.stringify(body), now)
    .run();
  return c.json({ status: "saved", updated_at: now });
});

app.get("/api/user/outputs", async (c) => {
  const user = await resolveSessionUser(c);
  if (!user) return c.json({ detail: "Unauthorized" }, 401);
  const { results } = await c.env.DB.prepare(
    `SELECT id, service_type, title, summary, created_at
     FROM user_outputs WHERE user_id = ?1 ORDER BY id DESC LIMIT 50`
  )
    .bind(user.id)
    .all();
  return c.json({ outputs: results || [] });
});

app.get("/api/user/outputs/:id", async (c) => {
  const user = await resolveSessionUser(c);
  if (!user) return c.json({ detail: "Unauthorized" }, 401);
  const id = Number(c.req.param("id"));
  const row = await c.env.DB.prepare(
    `SELECT id, service_type, title, summary, payload_json, created_at
     FROM user_outputs WHERE id = ?1 AND user_id = ?2`
  )
    .bind(id, user.id)
    .first<Record<string, unknown>>();
  if (!row) return c.json({ detail: "Not found" }, 404);
  let payload: unknown = null;
  try {
    payload = JSON.parse(String(row.payload_json || "null"));
  } catch {
    payload = null;
  }
  return c.json({
    id: Number(row.id),
    service_type: String(row.service_type),
    title: String(row.title),
    summary: String(row.summary || ""),
    payload,
    created_at: String(row.created_at),
  });
});

app.delete("/api/user/outputs/:id", async (c) => {
  const user = await resolveSessionUser(c);
  if (!user) return c.json({ detail: "Unauthorized" }, 401);
  const id = Number(c.req.param("id"));
  await c.env.DB.prepare("DELETE FROM user_outputs WHERE id = ?1 AND user_id = ?2")
    .bind(id, user.id)
    .run();
  return c.json({ status: "deleted" });
});

// ---------- Gemini REST API Gateway & Phase 2 CV Builder ----------

app.get("/api/ai/status", (c) => {
  const keys = getGeminiApiKeys(c.env);
  return c.json({
    configured: keys.length > 0,
    keys_count: keys.length,
    default_model: "gemini-3.5-flash",
  });
});

app.post("/api/cv/generate", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as {
    raw_text?: string;
    target_role?: string;
    language?: "ar" | "en" | "both";
    tone?: string;
    model?: string;
  };
  const rawText = (body.raw_text || "").trim();
  if (rawText.length < 20) {
    return c.json({ detail: "يرجى إدخال نص السيرة الذاتية (20 حرفاً على الأقل)." }, 400);
  }

  try {
    const prompt = buildCVPrompt({
      raw_text: rawText,
      target_role: body.target_role,
      language: body.language || "ar",
      tone: body.tone,
    });
    const result = await generateWithGemini(c.env, {
      prompt,
      systemInstruction: CV_SYSTEM_INSTRUCTION,
      model: body.model || "gemini-3.5-flash",
      jsonMode: true,
    });

    const cv = sanitizeGeneratedCV(extractJsonObject(result.text));
    const user = await resolveSessionUser(c);
    let savedOutputId: number | null = null;

    if (user) {
      const title =
        String(cv.full_name || body.target_role || "Executive CV").trim() ||
        "Executive CV";
      const summary = `ATS ${String(cv.ats_score ?? 85)}% — ${String(
        cv.headline || body.target_role || ""
      )}`.trim();
      const now = nowIso();
      const ins = await c.env.DB.prepare(
        `INSERT INTO user_outputs (user_id, service_type, title, summary, payload_json, created_at)
         VALUES (?1, 'cv', ?2, ?3, ?4, ?5)`
      )
        .bind(user.id, title, summary, JSON.stringify(cv), now)
        .run();
      savedOutputId = Number(ins.meta.last_row_id);
      await c.env.DB.prepare(
        "UPDATE users SET cvs_generated = COALESCE(cvs_generated, 0) + 1 WHERE id = ?1"
      )
        .bind(user.id)
        .run();
    }

    return c.json({
      status: "success",
      modelUsed: result.modelUsed,
      saved_output_id: savedOutputId,
      cv,
    });
  } catch (err) {
    console.error("CV generation error:", err);
    return c.json(
      { detail: String(err instanceof Error ? err.message : err) },
      502
    );
  }
});

// ---------- Phase 3 Studios: ATS, Cover Letter, LinkedIn, Portfolio ----------

app.post("/api/ats/analyze", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as {
    cv_text?: string;
    jd_text?: string;
    language?: string;
    model?: string;
  };
  const cvText = (body.cv_text || "").trim().slice(0, 20_000);
  const jdText = (body.jd_text || "").trim().slice(0, 15_000);
  if (cvText.length < 20 || jdText.length < 20) {
    return c.json({ detail: "يرجى إدخال نص السيرة الذاتية والوصف الوظيفي معاً." }, 400);
  }
  try {
    const prompt = `Output Language: ${langInstruction(body.language)}\n\nCandidate CV:\n---\n${cvText}\n---\n\nJob Description:\n---\n${jdText}\n---\n\nReturn the ATS Match JSON now.`;
    const result = await generateWithGemini(c.env, {
      prompt,
      systemInstruction: ATS_SYSTEM_INSTRUCTION,
      model: body.model || "gemini-3.5-flash",
      jsonMode: true,
    });
    const ats = extractJsonObject(result.text);
    const user = await resolveSessionUser(c);
    let savedOutputId: number | null = null;
    if (user) {
      const ins = await c.env.DB.prepare(
        `INSERT INTO user_outputs (user_id, service_type, title, summary, payload_json, created_at)
         VALUES (?1, 'ats', ?2, ?3, ?4, ?5)`
      )
        .bind(
          user.id,
          `ATS Audit — ${String(ats.match_score ?? 0)}%`,
          String(ats.verdict || "Match Analysis"),
          JSON.stringify(ats),
          nowIso()
        )
        .run();
      savedOutputId = Number(ins.meta.last_row_id);
      await c.env.DB.prepare(
        "UPDATE users SET ats_audits = COALESCE(ats_audits, 0) + 1 WHERE id = ?1"
      )
        .bind(user.id)
        .run();
    }
    return c.json({ status: "success", modelUsed: result.modelUsed, saved_output_id: savedOutputId, ats });
  } catch (err) {
    console.error("ATS error:", err);
    return c.json({ detail: String(err instanceof Error ? err.message : err) }, 502);
  }
});

app.post("/api/cover-letter/generate", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as {
    cv_text?: string;
    target_role?: string;
    company?: string;
    jd_text?: string;
    tone?: string;
    language?: string;
    model?: string;
  };
  const cvText = (body.cv_text || "").trim().slice(0, 20_000);
  if (cvText.length < 20) {
    return c.json({ detail: "يرجى إدخال نص السيرة الذاتية أولاً." }, 400);
  }
  try {
    const prompt = `Output Language: ${langInstruction(body.language)}
Target Role: ${body.target_role || "Not specified"}
Company: ${body.company || "Not specified"}
Tone: ${body.tone || "Executive"}
${body.jd_text ? `Job Description:\n${body.jd_text.slice(0, 10_000)}\n` : ""}
Candidate CV:\n---\n${cvText}\n---\n\nReturn the tailored cover letter JSON now.`;
    const result = await generateWithGemini(c.env, {
      prompt,
      systemInstruction: COVER_LETTER_SYSTEM_INSTRUCTION,
      model: body.model || "gemini-3.5-flash",
      jsonMode: true,
    });
    const cover_letter = extractJsonObject(result.text);
    const user = await resolveSessionUser(c);
    let savedOutputId: number | null = null;
    if (user) {
      const ins = await c.env.DB.prepare(
        `INSERT INTO user_outputs (user_id, service_type, title, summary, payload_json, created_at)
         VALUES (?1, 'cover_letter', ?2, ?3, ?4, ?5)`
      )
        .bind(
          user.id,
          `Cover Letter — ${body.target_role || body.company || "Application"}`,
          String(cover_letter.subject || ""),
          JSON.stringify(cover_letter),
          nowIso()
        )
        .run();
      savedOutputId = Number(ins.meta.last_row_id);
      await c.env.DB.prepare(
        "UPDATE users SET cover_letters_generated = COALESCE(cover_letters_generated, 0) + 1 WHERE id = ?1"
      )
        .bind(user.id)
        .run();
    }
    return c.json({ status: "success", modelUsed: result.modelUsed, saved_output_id: savedOutputId, cover_letter });
  } catch (err) {
    console.error("Cover letter error:", err);
    return c.json({ detail: String(err instanceof Error ? err.message : err) }, 502);
  }
});

app.post("/api/linkedin/optimize", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as {
    cv_text?: string;
    target_role?: string;
    language?: string;
    model?: string;
  };
  const cvText = (body.cv_text || "").trim().slice(0, 20_000);
  if (cvText.length < 20) {
    return c.json({ detail: "يرجى إدخال نص السيرة الذاتية أو ملخص LinkedIn أولاً." }, 400);
  }
  try {
    const prompt = `Output Language: ${langInstruction(body.language)}
Target Role: ${body.target_role || "Not specified"}
Candidate Profile / CV:\n---\n${cvText}\n---\n\nReturn the LinkedIn optimization JSON now.`;
    const result = await generateWithGemini(c.env, {
      prompt,
      systemInstruction: LINKEDIN_SYSTEM_INSTRUCTION,
      model: body.model || "gemini-3.5-flash",
      jsonMode: true,
    });
    const linkedin = extractJsonObject(result.text);
    const user = await resolveSessionUser(c);
    let savedOutputId: number | null = null;
    if (user) {
      const ins = await c.env.DB.prepare(
        `INSERT INTO user_outputs (user_id, service_type, title, summary, payload_json, created_at)
         VALUES (?1, 'linkedin', ?2, ?3, ?4, ?5)`
      )
        .bind(
          user.id,
          `LinkedIn SEO — ${String(linkedin.seo_score ?? 85)}%`,
          String(body.target_role || "Profile Optimization"),
          JSON.stringify(linkedin),
          nowIso()
        )
        .run();
      savedOutputId = Number(ins.meta.last_row_id);
      await c.env.DB.prepare(
        "UPDATE users SET linkedin_audits = COALESCE(linkedin_audits, 0) + 1 WHERE id = ?1"
      )
        .bind(user.id)
        .run();
    }
    return c.json({ status: "success", modelUsed: result.modelUsed, saved_output_id: savedOutputId, linkedin });
  } catch (err) {
    console.error("LinkedIn error:", err);
    return c.json({ detail: String(err instanceof Error ? err.message : err) }, 502);
  }
});

app.post("/api/portfolio/generate", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as {
    cv_text?: string;
    full_name?: string;
    language?: string;
    model?: string;
  };
  const cvText = (body.cv_text || "").trim().slice(0, 20_000);
  if (cvText.length < 20) {
    return c.json({ detail: "يرجى إدخال نص السيرة الذاتية أولاً." }, 400);
  }
  try {
    const lang = body.language === "en" ? "en" : "ar";
    const prompt = `Language: ${langInstruction(lang)} (dir="${lang === "ar" ? "rtl" : "ltr"}")
Candidate Name Hint: ${body.full_name || "Use name from CV"}
Candidate CV:\n---\n${cvText}\n---\n\nGenerate the complete standalone HTML5 portfolio website now.`;
    const result = await generateWithGemini(c.env, {
      prompt,
      systemInstruction: PORTFOLIO_SYSTEM_INSTRUCTION,
      model: body.model || "gemini-3.5-flash",
      jsonMode: false,
    });
    const html = cleanHtmlResponse(result.text);
    const slug = generatePortfolioSlug(body.full_name);
    const user = await resolveSessionUser(c);
    const now = nowIso();
    await c.env.DB.prepare(
      `INSERT INTO portfolios (user_id, slug, title, language, theme, html_content, created_at)
       VALUES (?1, ?2, ?3, ?4, 'executive_dark', ?5, ?6)`
    )
      .bind(user?.id ?? null, slug, body.full_name || "Executive Portfolio", lang, html, now)
      .run();

    if (user) {
      await c.env.DB.prepare(
        "UPDATE users SET portfolios_generated = COALESCE(portfolios_generated, 0) + 1 WHERE id = ?1"
      )
        .bind(user.id)
        .run();
    }

    const origin = new URL(c.req.url).origin;
    return c.json({
      status: "success",
      modelUsed: result.modelUsed,
      slug,
      url: `${origin}/p/${slug}`,
    });
  } catch (err) {
    console.error("Portfolio error:", err);
    return c.json({ detail: String(err instanceof Error ? err.message : err) }, 502);
  }
});

app.get("/p/:slug", async (c) => {
  const slug = c.req.param("slug");
  const row = await c.env.DB.prepare(
    "SELECT html_content FROM portfolios WHERE slug = ?1"
  )
    .bind(slug)
    .first<{ html_content: string }>();
  if (!row) {
    return c.html(
      `<!doctype html><html lang="ar" dir="rtl"><body style="font-family:sans-serif;background:#0b1120;color:#fff;text-align:center;padding:80px"><h1>البورتفوليو غير موجود</h1><p><a href="/" style="color:#38bdf8">العودة إلى HirePath AI™</a></p></body></html>`,
      404
    );
  }
  return c.html(row.html_content);
});

app.post("/api/jobs/match", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as {
    cv_text?: string;
    location?: string;
    work_mode?: string;
    target_role?: string;
    language?: string;
    model?: string;
  };
  const cvText = (body.cv_text || "").trim().slice(0, 20_000);
  if (cvText.length < 20) {
    return c.json({ detail: "يرجى إدخال نص السيرة الذاتية أولاً." }, 400);
  }
  try {
    const prompt = `Output Language: ${langInstruction(body.language)}
Preferred Location: ${body.location || "Egypt / Gulf / Remote"}
Work Mode: ${body.work_mode || "Any"}
Target Role Hint: ${body.target_role || "Auto-detect"}
Candidate CV:\n---\n${cvText}\n---\n\nRecommend the top 5 matching job roles as JSON now.`;
    const result = await generateWithGemini(c.env, {
      prompt,
      systemInstruction: JOBS_SYSTEM_INSTRUCTION,
      model: body.model || "gemini-3.5-flash",
      jsonMode: true,
    });
    const jobs = extractJsonObject(result.text);
    const user = await resolveSessionUser(c);
    let savedOutputId: number | null = null;
    if (user) {
      const ins = await c.env.DB.prepare(
        `INSERT INTO user_outputs (user_id, service_type, title, summary, payload_json, created_at)
         VALUES (?1, 'jobs', ?2, ?3, ?4, ?5)`
      )
        .bind(
          user.id,
          `Job Matches — ${String(jobs.candidate_level || "Career")}`,
          String(body.location || "Global / Remote"),
          JSON.stringify(jobs),
          nowIso()
        )
        .run();
      savedOutputId = Number(ins.meta.last_row_id);
      await c.env.DB.prepare(
        "UPDATE users SET jobs_searches = COALESCE(jobs_searches, 0) + 1 WHERE id = ?1"
      )
        .bind(user.id)
        .run();
    }
    return c.json({ status: "success", modelUsed: result.modelUsed, saved_output_id: savedOutputId, jobs });
  } catch (err) {
    console.error("Jobs match error:", err);
    return c.json({ detail: String(err instanceof Error ? err.message : err) }, 502);
  }
});

app.post("/api/interview/prep", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as {
    cv_text?: string;
    target_role?: string;
    jd_text?: string;
    language?: string;
    model?: string;
  };
  const cvText = (body.cv_text || "").trim().slice(0, 20_000);
  if (cvText.length < 20) {
    return c.json({ detail: "يرجى إدخال نص السيرة الذاتية أولاً." }, 400);
  }
  try {
    const prompt = `Output Language: ${langInstruction(body.language)}
Target Role: ${body.target_role || "Auto-detect from CV"}
${body.jd_text ? `Job Description:\n${body.jd_text.slice(0, 8_000)}\n` : ""}
Candidate CV:\n---\n${cvText}\n---\n\nProvide 4 HR questions, 4 technical questions with STAR model answers, an elevator pitch, and 3 smart questions to ask the interviewer.`;
    const result = await generateWithGemini(c.env, {
      prompt,
      systemInstruction: INTERVIEW_SYSTEM_INSTRUCTION,
      model: body.model || "gemini-3.5-flash",
      jsonMode: true,
    });
    const interview = extractJsonObject(result.text);
    const user = await resolveSessionUser(c);
    let savedOutputId: number | null = null;
    if (user) {
      const ins = await c.env.DB.prepare(
        `INSERT INTO user_outputs (user_id, service_type, title, summary, payload_json, created_at)
         VALUES (?1, 'interview', ?2, ?3, ?4, ?5)`
      )
        .bind(
          user.id,
          `Interview Prep — ${body.target_role || "HR & Technical"}`,
          "STAR Questions & Model Answers",
          JSON.stringify(interview),
          nowIso()
        )
        .run();
      savedOutputId = Number(ins.meta.last_row_id);
      await c.env.DB.prepare(
        "UPDATE users SET interview_preps = COALESCE(interview_preps, 0) + 1 WHERE id = ?1"
      )
        .bind(user.id)
        .run();
    }
    return c.json({ status: "success", modelUsed: result.modelUsed, saved_output_id: savedOutputId, interview });
  } catch (err) {
    console.error("Interview prep error:", err);
    return c.json({ detail: String(err instanceof Error ? err.message : err) }, 502);
  }
});

app.post("/api/ai/generate", async (c) => {
  const user = await resolveSessionUser(c);
  if (!user) return c.json({ detail: "Unauthorized" }, 401);

  const body = (await c.req.json().catch(() => ({}))) as {
    prompt?: string;
    system_instruction?: string;
    model?: string;
    json_mode?: boolean;
  };
  if (!body.prompt?.trim()) {
    return c.json({ detail: "prompt is required." }, 400);
  }

  try {
    const result = await generateWithGemini(c.env, {
      prompt: body.prompt,
      systemInstruction: body.system_instruction,
      model: body.model,
      jsonMode: body.json_mode,
    });
    return c.json({ status: "success", ...result });
  } catch (err) {
    console.error("Gemini error:", err);
    return c.json({ detail: String(err instanceof Error ? err.message : err) }, 502);
  }
});

// ---------- Contact Form (saved to Cloudflare D1) ----------

app.post("/api/contact", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as {
    name?: string;
    email?: string;
    subject?: string;
    message?: string;
  };
  const name = (body.name || "").trim();
  const email = (body.email || "").trim();
  const subject = (body.subject || "General Inquiry").trim();
  const message = (body.message || "").trim();
  if (!name || !email || !message) {
    return c.json({ detail: "الاسم والبريد والرسالة مطلوبة." }, 400);
  }
  await c.env.DB.prepare(
    `INSERT INTO contact_messages (name, email, subject, message, status, created_at)
     VALUES (?1, ?2, ?3, ?4, 'new', ?5)`
  )
    .bind(name, email, subject, message, nowIso())
    .run();
  return c.json({ status: "success" });
});

// ---------- Per-Page Scanned PDF OCR (Gemini Vision) ----------

app.post("/api/ocr-pdf-pages", async (c) => {
  const body = (await c.req.json().catch(() => ({}))) as {
    pages?: Array<{ pageNumber?: number; imageBase64?: string; mimeType?: string }>;
  };
  const pages = Array.isArray(body.pages) ? body.pages.slice(0, 10) : [];
  if (pages.length === 0) {
    return c.json({ detail: "لا توجد صفحات مصوّرة للمعالجة." }, 400);
  }

  const results: Array<{ pageNumber: number; text: string; modelUsed?: string }> = [];
  for (const p of pages) {
    const pageNumber = Number(p.pageNumber || 1);
    const rawB64 = String(p.imageBase64 || "").replace(/^data:[^;]+;base64,/, "").trim();
    if (!rawB64) continue;
    const prompt =
      `Extract ALL readable text from this CV/certificate page image (Page ${pageNumber}) verbatim.\n` +
      "Pay special attention to: full names, degree titles, exact majors/specializations, " +
      "graduation/approval dates (YYYY/MM/DD or month/year), universities/faculties, " +
      "grades/GPAs/percentages/fractions (e.g., 622/800, 77.75%), language test names & scores " +
      "(e.g., TOEFL / IELTS / score), certificate numbers, contact info, job titles, and dates.\n" +
      "Preserve both Arabic and English text accurately. " +
      "Return ONLY the extracted text without commentary or markdown fences.";
    try {
      const { text, modelUsed } = await generateWithGeminiVision(c.env, {
        prompt,
        imageBase64: rawB64,
        mimeType: p.mimeType || "image/jpeg",
      });
      if (text.trim()) {
        results.push({ pageNumber, text: text.trim(), modelUsed });
      }
    } catch (err) {
      console.error(`OCR page ${pageNumber} failed:`, err);
      return c.json(
        {
          detail: `تعذر قراءة الصفحة المصوّرة ${pageNumber} عبر Gemini Vision OCR.`,
          error: err instanceof Error ? err.message : String(err),
        },
        502
      );
    }
  }
  return c.json({ results });
});

// ---------- Landing Page (/) & Studio Dashboard (/app) ----------

app.get("/", (c) => c.html(LANDING_HTML));
app.get("/app", (c) => c.html(APP_HTML));
app.get("/login", (c) => c.html(LOGIN_HTML));

export default app;
