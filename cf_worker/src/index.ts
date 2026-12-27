/**
 * HirePath AI™ — Cloudflare Workers Edition (Phase 1 Foundation)
 * Stack: Hono + Cloudflare D1 (SQLite) + Cloudflare R2 + Gemini REST API
 */

import { Hono } from "hono";
import { cors } from "hono/cors";
import { getCookie, setCookie, deleteCookie } from "hono/cookie";
import { generateToken, hashPassword, verifyPassword } from "./lib/crypto";
import { generateWithGemini, type GeminiEnv } from "./lib/gemini";

interface Env extends GeminiEnv {
  DB: D1Database;
  UPLOADS: R2Bucket;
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
  raw: Request;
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
      runtime: "cloudflare-workers",
      database: check?.ok === 1 ? "d1-connected" : "d1-error",
      timestamp: nowIso(),
    });
  } catch (err) {
    console.error("Health check failed:", err);
    return c.json({ status: "degraded", runtime: "cloudflare-workers", database: "error" }, 500);
  }
});

app.get("/api/db-status", async (c) => {
  try {
    await c.env.DB.prepare("SELECT 1").first();
    return c.json({
      engine: "Cloudflare D1 (SQLite)",
      short_name: "D1",
      is_external: true,
      connected: true,
    });
  } catch {
    return c.json({ engine: "Cloudflare D1", short_name: "D1", connected: false }, 500);
  }
});

app.get("/api/payments/config", (c) =>
  c.json({
    enabled: false,
    provider: "manual_transfer",
    message: "Payments config active (Cloudflare Phase 1).",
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

  const passwordHash = await hashPassword(password);
  const createdAt = nowIso();
  const insert = await c.env.DB.prepare(
    `INSERT INTO users (username, email, password_hash, full_name, phone, role_id, plan_name, subscription_status, created_at, last_login)
     VALUES (?1, ?2, ?3, ?4, ?5, 'basic', 'Basic', 'active', ?6, ?6)`
  )
    .bind(username, email, passwordHash, fullName, phone, createdAt)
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
      role_id: "basic",
      plan_name: "Basic",
      subscription_status: "active",
      permissions: ["create_cv", "export_pdf"],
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

  if (!row || !(await verifyPassword(password, String(row.password_hash)))) {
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
  const token = getCookie(c, SESSION_COOKIE) || c.req.header("X-Auth-Token") || "";
  if (token) {
    await c.env.DB.prepare("DELETE FROM sessions WHERE token = ?1").bind(token).run();
  }
  deleteCookie(c, SESSION_COOKIE, { path: "/" });
  return c.json({ status: "logged_out" });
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

app.delete("/api/user/outputs/:id", async (c) => {
  const user = await resolveSessionUser(c);
  if (!user) return c.json({ detail: "Unauthorized" }, 401);
  const id = Number(c.req.param("id"));
  await c.env.DB.prepare("DELETE FROM user_outputs WHERE id = ?1 AND user_id = ?2")
    .bind(id, user.id)
    .run();
  return c.json({ status: "deleted" });
});

// ---------- Gemini REST API Gateway (Phase 2 foundation) ----------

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

// ---------- Landing / Phase 1 Status ----------

app.get("/", (c) =>
  c.html(`<!doctype html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>HirePath AI™ — Cloudflare Workers (Phase 1)</title>
  <style>
    body{font-family:system-ui,Segoe UI,Arial,sans-serif;background:#0b1120;color:#e2e8f0;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;padding:20px}
    .card{max-width:620px;background:#111827;border:1px solid #1e293b;border-radius:20px;padding:32px;box-shadow:0 20px 60px rgba(0,0,0,.45)}
    h1{margin:0 0 8px;color:#38bdf8;font-size:24px}
    .ok{display:inline-block;background:#064e3b;color:#6ee7b7;padding:4px 12px;border-radius:999px;font-size:13px;font-weight:700;margin-bottom:16px}
    code{background:#0f172a;padding:2px 6px;border-radius:6px;color:#93c5fd;direction:ltr;display:inline-block}
    li{margin:8px 0;line-height:1.6}
  </style>
</head>
<body>
  <div class="card">
    <span class="ok">Phase 1 Active • Free Tier</span>
    <h1>HirePath AI™ على Cloudflare Workers</h1>
    <p>تم تشغيل الأساس السحابي المجاني بالكامل (بدون بطاقة وبدون Docker):</p>
    <ul>
      <li>قاعدة البيانات: <strong>Cloudflare D1 (SQLite)</strong></li>
      <li>تخزين الملفات: <strong>Cloudflare R2</strong></li>
      <li>الذكاء الاصطناعي: <strong>Gemini REST API</strong> مع تدوير مفاتيح تلقائي</li>
      <li>فحص الحالة: <code>GET /api/health</code> &amp; <code>GET /api/db-status</code></li>
    </ul>
  </div>
</body>
</html>`)
);

export default app;
