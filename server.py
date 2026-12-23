# -*- coding: utf-8 -*-
"""
FastAPI Server for CVStudio AI - Enterprise ATS Career Intelligence Platform
Supports:
1. Full Standardized ATS Survey / Questionnaire Intake
2. Multi-Format File Upload (.docx & .pdf)
3. Intelligent Gap-Fill Mini-Survey Engine
4. Dual-Language (Arabic RTL & English) 2-Page Balanced Vector Resumes
"""

import os
import re
import time
import json
import shutil
import uuid
import asyncio
from collections import defaultdict
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Body, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from cv_agent.pipeline import CVAgentPipeline
from cv_agent.survey import SURVEY_SCHEMA, GOLDEN_SURVEY_DATA, detect_cv_gaps, merge_gap_answers

app = FastAPI(title="HirePath AI™ Engine", version="4.0.0")

# Strict CORS configuration (same-origin by default; configure ALLOWED_ORIGINS env for cross-origin)
_raw_origins = os.environ.get("ALLOWED_ORIGINS", "").strip()
_allowed_origins = [o.strip() for o in _raw_origins.split(",") if o.strip() and o.strip() != "*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins,
    allow_credentials=bool(_allowed_origins),
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Auth-Token"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
    if request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


# ── Global exception handlers — always return JSON, never plain text ──────────
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "detail": exc.detail or "HTTP error", "code": exc.status_code},
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={"success": False, "detail": "بيانات الطلب غير صحيحة", "errors": exc.errors()},
    )

def _server_error_500(exc: Exception, public_msg: str = "حدث خطأ داخلي في الخادم") -> HTTPException:
    err_id = uuid.uuid4().hex[:8]
    print(f"❌ Server error [{err_id}]: {type(exc).__name__}: {exc}")
    msg = str(exc)
    msg_low = msg.lower()
    if "خوادم الذكاء الاصطناعي" in msg or "temporarily unavailable" in msg_low:
        return HTTPException(status_code=503, detail=msg)
    if (
        "صور غير قابلة للقراءة" in msg
        or "could not extract any readable text" in msg_low
        or "unsupported file format" in msg_low
        or "scanned pdf" in msg_low
    ):
        return HTTPException(
            status_code=400,
            detail=(
                "تعذر استخراج نص قابل للقراءة من ملف الـ PDF (غالباً ملف صور ممسوح ضوئياً أو تالف). "
                "يرجى رفع ملف PDF نصي أو ملف Word (.docx)."
            ),
        )
    if (
        "failed to parse and validate cvdata" in msg_low
        or "تعذر قراءة استجابة الذكاء الاصطناعي" in msg
        or "jsondecodeerror" in msg_low
    ):
        return HTTPException(
            status_code=502,
            detail=(
                "تعذر تنظيم بيانات الملف عبر الذكاء الاصطناعي هذه المرة (قد يكون الملف طويلاً جداً أو منسقاً بشكل غير معتاد). "
                "يرجى إعادة المحاولة أو رفع نسخة Word/PDF أصغر حجماً (لم يتم خصم أي رصيد)."
            ),
        )
    return HTTPException(status_code=500, detail=f"{public_msg} (Ref: {err_id})")


@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    err_id = uuid.uuid4().hex[:8]
    print(f"❌ Unhandled exception [{err_id}] on {request.url.path}: {type(exc).__name__}: {exc}")
    return JSONResponse(
        status_code=500,
        content={"success": False, "detail": f"خطأ داخلي في الخادم (Ref: {err_id})", "code": 500},
    )

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
WEB_DIR = os.path.join(BASE_DIR, "web")
UPLOADS_DIR = os.path.join(BASE_DIR, "client_uploads")
CACHE_DIR = os.path.join(BASE_DIR, "job_cache")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)

# Serve generated outputs from disk or PostgreSQL stored_files — strictly authenticated & owner-scoped
@app.get("/output/{subpath:path}")
def serve_output_file(subpath: str, request: Request, dl: Optional[str] = None):
    from urllib.parse import quote
    _user = _require_user(request)
    clean_rel = subpath.lstrip("/\\")
    target_path = os.path.abspath(os.path.join(OUTPUT_DIR, clean_rel))
    output_root = os.path.abspath(OUTPUT_DIR)
    if not target_path.startswith(output_root):
        raise HTTPException(status_code=403, detail="Access denied")

    url_key = f"/output/{clean_rel.replace(os.sep, '/')}"
    stored = db.get_stored_file(url_key)
    is_demo = clean_rel.startswith("job_demo_albarram/") or clean_rel.startswith("Agent_Verified_CV")

    if _user.get("role_id") != "admin" and not is_demo:
        if stored and stored.get("user_id") is not None:
            if int(stored["user_id"]) != int(_user["id"]):
                raise HTTPException(status_code=403, detail="Access denied")
        else:
            # Verify this file URL is referenced in the authenticated user's own saved outputs
            user_outs = db.get_user_outputs(_user["id"], limit=200)
            owns_file = any(url_key in json.dumps(o.get("payload") or {}, ensure_ascii=False) for o in user_outs)
            if not owns_file:
                raise HTTPException(status_code=403, detail="Access denied")

    fname = os.path.basename(url_key) or "hirepath-output"
    force_download = (dl == "1") or url_key.lower().endswith(".docx")
    disp_type = "attachment" if force_download else "inline"
    ascii_fname = re.sub(r"[^A-Za-z0-9._-]", "_", fname) or "hirepath-output"
    disp_header = f'{disp_type}; filename="{ascii_fname}"; filename*=UTF-8\'\'{quote(fname)}'
    base_headers = {"Cache-Control": "private, no-store"}
    if force_download or url_key.lower().endswith((".pdf", ".docx", ".json")):
        base_headers["Content-Disposition"] = disp_header

    if os.path.isfile(target_path):
        return FileResponse(target_path, headers=base_headers)

    if stored:
        return Response(content=stored["content"], media_type=stored["mime_type"], headers=base_headers)
    raise HTTPException(status_code=404, detail="Output file not found")


if os.path.exists(os.path.join(WEB_DIR, "static")):
    app.mount("/static", StaticFiles(directory=os.path.join(WEB_DIR, "static")), name="static")


def _guess_output_mime(url_path: str) -> str:
    low = url_path.lower()
    if low.endswith(".pdf"):
        return "application/pdf"
    if low.endswith(".docx"):
        return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    if low.endswith(".html"):
        return "text/html; charset=utf-8"
    if low.endswith(".json"):
        return "application/json; charset=utf-8"
    if low.endswith(".png"):
        return "image/png"
    if low.endswith((".jpg", ".jpeg")):
        return "image/jpeg"
    return "application/octet-stream"


def _persist_output_files_to_db(user_id: int, output_id: int, resp_payload: Dict[str, Any]) -> None:
    """Persist all generated /output/... files referenced by resp_payload into DB."""
    urls = []
    for top_k in ("pdf_url", "pdf_ar_url", "pdf_en_url", "html_url"):
        if isinstance(resp_payload.get(top_k), str) and resp_payload[top_k].startswith("/output/"):
            urls.append(resp_payload[top_k])
    results = resp_payload.get("results")
    if isinstance(results, dict):
        for lang_data in results.values():
            if not isinstance(lang_data, dict):
                continue
            for k in ("pdf_url", "pdf_1page_url", "docx_url", "html_url", "html_1page_url", "json_url"):
                u = lang_data.get(k)
                if isinstance(u, str) and u.startswith("/output/"):
                    urls.append(u)
            for p_url in (lang_data.get("previews") or []):
                if isinstance(p_url, str) and p_url.startswith("/output/"):
                    urls.append(p_url)

    output_root = os.path.abspath(OUTPUT_DIR)
    for url_path in set(urls):
        try:
            rel = url_path[len("/output/"):].lstrip("/\\")
            full_path = os.path.abspath(os.path.join(OUTPUT_DIR, rel))
            if not full_path.startswith(output_root) or not os.path.isfile(full_path):
                continue
            with open(full_path, "rb") as f:
                raw = f.read()
            db.save_stored_file(
                url_path=url_path,
                file_bytes=raw,
                mime_type=_guess_output_mime(url_path),
                output_id=output_id,
                user_id=user_id,
            )
        except Exception as e:
            print(f"⚠️ _persist_output_files_to_db warning ({url_path}): {e}")


def resolve_api_key(api_key: Optional[str]) -> Optional[str]:
    clean = (api_key or "").strip()
    if not clean or clean.lower() in ["null", "undefined"]:
        return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or os.environ.get("OPENAI_API_KEY")
    return clean


# ==================== DATABASE & AUTH CONFIGURATION ====================
from cv_agent import database as db
from cv_agent import payments as pay_gw
db.init_db()

ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@cvstudio.ai")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
ADMIN_NAME = os.environ.get("ADMIN_NAME", "المهندس المسؤول | Admin")


# ==================== SECURITY & ACCESS CONTROL HELPERS ====================
_RATE_BUCKETS: Dict[str, List[float]] = defaultdict(list)
MAX_UPLOAD_BYTES = 15 * 1024 * 1024  # 15 MB


def _check_rate_limit(request: Request, bucket: str, max_req: int = 15, window_sec: int = 60):
    ip = (request.headers.get("x-forwarded-for") or "").split(",")[0].strip() or (request.client.host if request.client else "unknown")
    key = f"{bucket}:{ip}"
    now = time.time()
    recent = [t for t in _RATE_BUCKETS[key] if now - t < window_sec]
    if len(recent) >= max_req:
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a minute and try again.")
    recent.append(now)
    _RATE_BUCKETS[key] = recent
    # Periodic cleanup of stale buckets to prevent unbounded memory growth
    if len(_RATE_BUCKETS) > 2000:
        stale = [k for k, v in _RATE_BUCKETS.items() if not v or now - v[-1] >= window_sec]
        for k in stale:
            _RATE_BUCKETS.pop(k, None)


def _extract_token(request: Request) -> str:
    auth = (request.headers.get("Authorization") or "").strip()
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    hdr = (request.headers.get("X-Auth-Token") or "").strip()
    if hdr:
        return hdr
    return (request.cookies.get("cvstudio_session") or "").strip()


def _require_user(request: Request) -> Dict[str, Any]:
    token = _extract_token(request)
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required.")
    user = db.verify_session_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid or expired session.")
    return user


def _require_admin(request: Request) -> Dict[str, Any]:
    user = _require_user(request)
    if user.get("role_id") != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required.")
    return user


def _require_service_quota(user: Dict[str, Any], service_type: str) -> None:
    """Enforce admin approval + 1-task-per-service quota for non-admin users."""
    if user.get("role_id") == "admin":
        return
    status = (user.get("subscription_status") or "").lower()
    if status in ("pending", "suspended", "expired"):
        raise HTTPException(
            status_code=403,
            detail="حسابك معطّل حالياً وبانتظار مراجعة وموافقة الإدارة. يرجى إتمام السداد عبر إنستاباي أو فودافون كاش (01064226523) ورفع صورة الإيصال، ثم انتظار تفعيل الصلاحيات."
        )
    quota_map = {
        "cv": ("cv_quota", "إنشاء السيرة الذاتية"),
        "ats": ("ats_quota", "فحص ATS العميق"),
        "cover_letter": ("cl_quota", "خطاب التقديم التنفيذي"),
        "linkedin": ("linkedin_quota", "تحسين ملف LinkedIn الشامل"),
        "interview_prep": ("interview_quota", "التجهيز الاحترافي للانترفيو"),
        "portfolio": ("portfolio_quota", "استوديو البورتفوليو الاحترافي"),
    }
    q_key, label_ar = quota_map.get(service_type, ("cv_quota", "الخدمة"))
    if int(user.get(q_key) or 0) < 1:
        raise HTTPException(
            status_code=403,
            detail=f"تم استهلاك الرصيد المتاح لخدمة ({label_ar}) — الحد المسموح مهمة واحدة لكل طلب. يرجى طلب الخدمة ورفع إيصال السداد لتفعيل مهمة جديدة."
        )


def _safe_save_upload(upload: UploadFile, dest_dir: str, prefix: str = "", max_bytes: int = MAX_UPLOAD_BYTES) -> str:
    raw_name = os.path.basename(upload.filename or "upload.bin")
    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", raw_name) or "upload.bin"
    dest_path = os.path.join(dest_dir, f"{prefix}{safe_name}")
    total = 0
    with open(dest_path, "wb") as buffer:
        while True:
            chunk = upload.file.read(1024 * 256)
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                buffer.close()
                if os.path.exists(dest_path):
                    os.remove(dest_path)
                raise HTTPException(status_code=413, detail="Uploaded file exceeds the 15 MB limit.")
            buffer.write(chunk)
    return dest_path


def _validate_job_id(job_id: str) -> str:
    clean = (job_id or "").strip()
    if not re.match(r"^[A-Za-z0-9_-]{1,32}$", clean):
        raise HTTPException(status_code=400, detail="Invalid job_id format.")
    return clean


def _load_owned_job_cache(
    job_id: str,
    user: Dict[str, Any],
    not_found_detail: Optional[str] = None,
) -> Dict[str, Any]:
    """Load job_cache/{job_id}.json and enforce owner/admin access."""
    clean_jid = _validate_job_id(job_id)
    cache_path = os.path.join(CACHE_DIR, f"{clean_jid}.json")
    if not os.path.exists(cache_path):
        raise HTTPException(status_code=404, detail=not_found_detail or f"Job session {clean_jid} not found or expired.")
    with open(cache_path, "r", encoding="utf-8") as f:
        job_data = json.load(f)
    owner_id = job_data.get("user_id")
    if owner_id is not None and owner_id != user.get("id") and user.get("role_id") != "admin":
        raise HTTPException(status_code=403, detail="Access denied: you do not own this CV session.")
    return job_data


@app.post("/api/auth/login")
def auth_login(request: Request, payload: Dict[str, Any] = Body(...)):
    """
    Enterprise Database-Backed Authentication Endpoint.
    Validates user credentials against DB and returns session token + resolved RBAC permissions.
    """
    _check_rate_limit(request, "login", max_req=15, window_sec=60)
    user_input = (payload.get("username") or payload.get("email") or "").strip().lower()
    password = (payload.get("password") or "").strip()

    if not user_input or not password:
        raise HTTPException(status_code=400, detail="الرجاء إدخال البريد الإلكتروني أو اسم المستخدم وكلمة المرور.")

    try:
        auth_res = db.authenticate_user(user_input, password)
    except PermissionError as pe:
        raise HTTPException(status_code=403, detail=str(pe))

    if not auth_res:
        raise HTTPException(status_code=401, detail="بيانات الدخول غير صحيحة. يرجى التأكد من اسم المستخدم وكلمة المرور.")

    resp = JSONResponse(content={
        "success": True,
        "token": auth_res["token"],
        "user": auth_res["user"]
    })
    is_https = (request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https")
    resp.set_cookie(
        key="cvstudio_session",
        value=auth_res["token"],
        httponly=True,
        samesite="lax",
        secure=is_https,
        max_age=7 * 24 * 3600,
        path="/",
    )
    return resp


@app.post("/api/auth/register")
def auth_register(request: Request, payload: Dict[str, Any] = Body(...)):
    """
    Self-service public registration endpoint.
    Allows visitors to sign up as basic, pro, enterprise, or recruiter.
    """
    _check_rate_limit(request, "register", max_req=10, window_sec=60)
    try:
        reg_res = db.register_public_user(payload)
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception:
        raise HTTPException(status_code=500, detail="تعذر إنشاء الحساب. يرجى المحاولة مرة أخرى.")

    resp = JSONResponse(content={
        "success": True,
        "token": reg_res["token"],
        "user": reg_res["user"]
    })
    is_https = (request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https")
    resp.set_cookie(
        key="cvstudio_session",
        value=reg_res["token"],
        httponly=True,
        samesite="lax",
        secure=is_https,
        max_age=7 * 24 * 3600,
        path="/",
    )
    return resp


@app.post("/api/auth/verify")
def auth_verify(request: Request, payload: Dict[str, Any] = Body(default={})):
    """
    Verifies if an existing session token (header, body, or HttpOnly cookie) is active.
    """
    token = (payload.get("token") or "").strip() or _extract_token(request)
    user = db.verify_session_token(token)
    if user:
        return {"valid": True, "user": user}
    return {"valid": False}


@app.post("/api/auth/logout")
def auth_logout(request: Request, payload: Dict[str, Any] = Body(default={})):
    """
    Terminates active session token in database and clears HttpOnly session cookie.
    """
    token = (payload.get("token") or "").strip() or _extract_token(request)
    if token:
        db.revoke_session_token(token)
    resp = JSONResponse(content={"success": True})
    resp.delete_cookie(key="cvstudio_session", path="/")
    return resp


@app.post("/api/auth/change-password")
def auth_change_password(
    payload: Dict[str, Any] = Body(...),
    current_user: Dict[str, Any] = Depends(_require_user)
):
    """
    Allows an authenticated user (admin or subscriber) to change their own password.
    Requires current_password and new_password (min 8 chars).
    """
    current_password = (payload.get("current_password") or "").strip()
    new_password     = (payload.get("new_password") or "").strip()

    if not current_password or not new_password:
        raise HTTPException(status_code=400, detail="current_password and new_password are required")
    if len(new_password) < 8:
        raise HTTPException(status_code=400, detail="new_password must be at least 8 characters")

    user_id = current_user.get("id")
    if not user_id or not db.change_user_password(int(user_id), current_password, new_password):
        raise HTTPException(status_code=401, detail="Current password is incorrect")

    return {"success": True, "message": "Password changed successfully"}


# ==================== SUBSCRIBERS CRM & RBAC ENDPOINTS ====================

@app.get("/api/subscribers")
def list_subscribers(search: str = "", plan: str = "all", status: str = "all", _admin: Dict[str, Any] = Depends(_require_admin)):
    """
    Returns overall KPIs and filtered subscribers list (Admin only).
    """
    return db.get_subscribers_overview(search=search, plan_filter=plan, status_filter=status)


@app.get("/api/subscribers/{user_id}")
def get_subscriber_details(user_id: int, _admin: Dict[str, Any] = Depends(_require_admin)):
    """
    Returns complete individual subscriber dossier (Admin only).
    """
    detail = db.get_subscriber_detail(user_id)
    if not detail:
        raise HTTPException(status_code=404, detail="المشترك غير موجود.")
    return {"status": "success", "subscriber": detail}


@app.post("/api/subscribers")
def create_new_subscriber(payload: Dict[str, Any] = Body(...), _admin: Dict[str, Any] = Depends(_require_admin)):
    """
    Creates a new subscriber/user in the database (Admin only).
    """
    if not payload.get("email") or not payload.get("full_name"):
        raise HTTPException(status_code=400, detail="الاسم الكامل والبريد الإلكتروني مطلوبان.")
    try:
        created = db.create_subscriber(payload)
        return {"status": "success", "subscriber": created}
    except Exception:
        raise HTTPException(status_code=400, detail="تعذر إنشاء المشترك (ربما البريد أو اسم المستخدم مستخدم مسبقاً).")


@app.put("/api/subscribers/{user_id}")
def update_subscriber_info(user_id: int, payload: Dict[str, Any] = Body(...), _admin: Dict[str, Any] = Depends(_require_admin)):
    """
    Updates subscriber role, plan, subscription status, or custom permission overrides (Admin only).
    """
    updated = db.update_subscriber(user_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="المشترك غير موجود.")
    return {"status": "success", "subscriber": updated}


@app.post("/api/subscribers/{user_id}/renew")
def renew_subscriber_subscription(user_id: int, payload: Dict[str, Any] = Body(...), _admin: Dict[str, Any] = Depends(_require_admin)):
    """
    Renews or extends a subscriber's plan and logs the payment (Admin only).
    """
    days = int(payload.get("days", 30))
    amount = float(payload.get("amount_paid", 565.0))
    plan_name = payload.get("plan_name")
    updated = db.renew_subscriber_plan(user_id, days=days, amount_paid=amount, plan_name=plan_name)
    if not updated:
        raise HTTPException(status_code=404, detail="المشترك غير موجود.")
    return {"status": "success", "subscriber": updated}


@app.post("/api/subscribers/{user_id}/grant-task")
def grant_free_task_to_subscriber(
    user_id: int,
    payload: Dict[str, Any] = Body(...),
    _admin: Dict[str, Any] = Depends(_require_admin),
):
    """Admin only: grant a free task quota (cv, ats, cover_letter, or bundle) to any subscriber."""
    service_type = str(payload.get("service_type", "")).strip()
    count = int(payload.get("count", 1) or 1)
    notes = str(payload.get("notes", "") or "")
    try:
        updated = db.grant_free_task(
            user_id=user_id,
            service_type=service_type,
            count=count,
            admin_name=_admin.get("full_name") or _admin.get("username") or "admin",
            notes=notes,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not updated:
        raise HTTPException(status_code=404, detail="المشترك غير موجود.")
    return {"status": "success", "subscriber": updated}


@app.get("/api/roles-permissions")
def get_roles_and_permissions(_admin: Dict[str, Any] = Depends(_require_admin)):
    """
    Returns all system roles and canonical permission definitions (Admin only).
    """
    return {
        "permissions_catalog": db.ALL_PERMISSIONS,
        "roles": db.get_all_roles()
    }


@app.put("/api/roles/{role_id}/permissions")
def save_role_permissions(role_id: str, payload: Dict[str, Any] = Body(...), _admin: Dict[str, Any] = Depends(_require_admin)):
    """
    Updates permissions for a specific role in the database (Admin only).
    """
    perms = payload.get("permissions")
    if not isinstance(perms, list):
        raise HTTPException(status_code=400, detail="permissions list is required.")
    updated = db.update_role_permissions(role_id, perms)
    if not updated:
        raise HTTPException(status_code=404, detail="الدور الوظيفي غير موجود.")
    return {"status": "success", "role": updated}


# ==================== PREPAID ONLINE PAYMENT GATEWAY ====================
@app.get("/api/payments/config")
def get_payments_config():
    """Returns active payment gateway provider status and catalog."""
    return {
        "gateway": pay_gw.get_gateway_status(),
        "catalog": pay_gw.PRICING_CATALOG,
    }


@app.post("/api/payments/create-checkout")
def create_payment_checkout(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    current_user: Dict[str, Any] = Depends(_require_user),
):
    """Creates a prepaid checkout session (Paymob / Stripe / Built-in Sandbox)."""
    _check_rate_limit(request, "pay", max_req=15, window_sec=60)
    item_code = (payload.get("item_code") or "").strip()
    payment_method = (payload.get("payment_method") or "card").strip()
    origin_url = (payload.get("origin_url") or "http://127.0.0.1:8000").strip().rstrip("/")
    if not re.match(r"^https?://[A-Za-z0-9.:_-]+$", origin_url):
        origin_url = "http://127.0.0.1:8000"

    try:
        session_info = pay_gw.create_checkout_session(
            item_code=item_code,
            payment_method=payment_method,
            user=current_user,
            origin_url=origin_url,
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception:
        raise HTTPException(status_code=502, detail="تعذر الاتصال ببوابة الدفع حالياً.")

    db.save_pending_order(
        order_ref=session_info["order_ref"],
        item_code=item_code,
        provider=session_info["provider"],
        user_id=current_user["id"],
        now_ts=time.time(),
    )
    return {"success": True, **session_info}


@app.post("/api/payments/confirm")
def confirm_payment_checkout(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    current_user: Dict[str, Any] = Depends(_require_user),
):
    """Submits payment receipt for Admin review (stays pending until Admin approves)."""
    _check_rate_limit(request, "pay", max_req=15, window_sec=60)
    item_code = (payload.get("item_code") or "").strip()
    order_ref = (payload.get("order_ref") or "").strip()
    payment_method = (payload.get("payment_method") or "instapay").strip()
    receipt_image = (payload.get("receipt_image") or "").strip()

    if item_code not in pay_gw.PRICING_CATALOG or not order_ref:
        raise HTTPException(status_code=400, detail="بيانات المعاملة غير مكتملة.")

    if payment_method not in ("instapay", "wallet"):
        raise HTTPException(status_code=400, detail="وسيلة الدفع المتاحة حالياً هي إنستاباي أو فودافون كاش ومحافظ (01064226523) فقط.")

    if not receipt_image or not receipt_image.startswith("data:image/"):
        raise HTTPException(status_code=400, detail="يرجى رفع صورة إيصال السداد أولاً قبل إرسال الطلب.")
    if len(receipt_image) > 3_000_000:
        raise HTTPException(status_code=413, detail="حجم صورة الإيصال كبير جداً. يرجى اختيار صورة أصغر.")

    pending = db.get_and_delete_pending_order(order_ref, time.time())
    if not pending or pending["item_code"] != item_code or pending.get("user_id") != current_user["id"]:
        raise HTTPException(status_code=400, detail="مرجع الطلب غير صالح أو منتهي الصلاحية.")

    item = pay_gw.PRICING_CATALOG[item_code]
    amount_egp = float(item["amount_egp"])
    vat_egp = 0.0
    total_egp = round(amount_egp, 2)

    res = db.submit_payment_for_review(
        user_id=current_user["id"],
        order_ref=order_ref,
        item_code=item_code,
        item_title=item["title_ar"],
        amount_egp=amount_egp,
        vat_egp=vat_egp,
        total_egp=total_egp,
        payment_method=payment_method,
        provider="manual_transfer",
        receipt_image=receipt_image,
    )
    return {"success": True, "pending_approval": True, **res}


@app.get("/api/payments/pending")
def get_pending_payments_api(_admin: Dict[str, Any] = Depends(_require_admin)):
    """Admin only: list all pending payment receipts waiting for review."""
    return {"pending_payments": db.get_pending_payments()}


@app.post("/api/payments/{payment_id}/approve")
def approve_payment_api(
    payment_id: int,
    _admin: Dict[str, Any] = Depends(_require_admin),
):
    """Admin only: approve receipt, activate user, and grant 1-task quota for the requested service."""
    conn = db.get_conn()
    cur = conn.cursor()
    cur.execute(db._q("SELECT item_code FROM payments WHERE id = ?"), (payment_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="طلب الدفع غير موجود.")
    item_code = db._row_val(row, "item_code")
    item = pay_gw.PRICING_CATALOG.get(item_code, {})
    quotas = item.get("quotas", {"cv_quota": 1, "ats_quota": 0, "cl_quota": 0})

    res = db.approve_payment(payment_id, _admin.get("full_name") or _admin.get("username") or "Admin", quotas)
    if not res:
        raise HTTPException(status_code=404, detail="طلب الدفع غير موجود.")
    return {"success": True, **res}


@app.post("/api/payments/{payment_id}/reject")
def reject_payment_api(
    payment_id: int,
    payload: Dict[str, Any] = Body(default={}),
    _admin: Dict[str, Any] = Depends(_require_admin),
):
    """Admin only: reject a pending payment receipt."""
    notes = (payload.get("notes") or "").strip()
    res = db.reject_payment(payment_id, _admin.get("full_name") or _admin.get("username") or "Admin", notes)
    if not res:
        raise HTTPException(status_code=404, detail="طلب الدفع غير موجود.")
    return {"success": True, **res}


@app.get("/api/user/draft")
def get_user_draft_api(current_user: Dict[str, Any] = Depends(_require_user)):
    """Load saved multi-session draft for the logged-in user."""
    res = db.get_user_draft(current_user["id"])
    return {"success": True, "data": res}


@app.put("/api/user/draft")
def save_user_draft_api(
    payload: Dict[str, Any] = Body(...),
    current_user: Dict[str, Any] = Depends(_require_user),
):
    """Persist user's in-progress form/gap-fill draft across logins."""
    draft_data = payload.get("draft") if isinstance(payload.get("draft"), dict) else payload
    res = db.save_user_draft(current_user["id"], draft_data)
    return {"success": True, **res}


@app.get("/api/user/outputs")
def get_user_outputs_api(current_user: Dict[str, Any] = Depends(_require_user)):
    """Return all saved CVs, ATS reports, and Cover Letters for the logged-in user."""
    return {"success": True, "outputs": db.get_user_outputs(current_user["id"])}


@app.get("/api/user/outputs/{output_id}")
def get_user_output_detail_api(output_id: int, current_user: Dict[str, Any] = Depends(_require_user)):
    """Return full payload for a single saved output (for resume/restore to studio)."""
    outputs = db.get_user_outputs(current_user["id"], limit=200)
    for o in outputs:
        if o.get("id") == output_id:
            return {"success": True, "output": o}
    raise HTTPException(status_code=404, detail="الجلسة غير موجودة أو لا تخصك.")


@app.delete("/api/user/outputs/{output_id}")
def delete_user_output_api(output_id: int, current_user: Dict[str, Any] = Depends(_require_user)):
    """Delete a single saved output belonging to the logged-in user."""
    deleted = db.delete_user_output(current_user["id"], output_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="المخرج غير موجود أو تم حذفه بالفعل.")
    return {"success": True, "deleted_id": output_id}


@app.delete("/api/user/outputs")
def delete_all_user_outputs_api(
    service_type: Optional[str] = None,
    current_user: Dict[str, Any] = Depends(_require_user),
):
    """Delete all saved outputs for the logged-in user (optionally filtered by service_type)."""
    count = db.delete_all_user_outputs(current_user["id"], service_type=service_type)
    return {"success": True, "deleted_count": count}


@app.get("/api/subscribers/{user_id}/outputs")
def get_subscriber_outputs_admin_api(
    user_id: int,
    _admin: Dict[str, Any] = Depends(_require_admin),
):
    """Admin only: list all saved outputs belonging to a specific subscriber."""
    return {"success": True, "outputs": db.get_user_outputs(user_id, limit=100)}


@app.get("/api/subscribers/{user_id}/outputs/{output_id}")
def get_subscriber_output_detail_admin_api(
    user_id: int,
    output_id: int,
    _admin: Dict[str, Any] = Depends(_require_admin),
):
    """Admin only: return full payload for a specific subscriber's saved output."""
    outputs = db.get_user_outputs(user_id, limit=200)
    for o in outputs:
        if o.get("id") == output_id:
            return {"success": True, "output": o}
    raise HTTPException(status_code=404, detail="المخرج غير موجود لهذا المشترك.")


@app.delete("/api/subscribers/{user_id}/outputs/{output_id}")
def delete_subscriber_output_admin_api(
    user_id: int,
    output_id: int,
    _admin: Dict[str, Any] = Depends(_require_admin),
):
    """Admin only: delete a specific saved output belonging to a subscriber."""
    deleted = db.delete_user_output(user_id, output_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="المخرج غير موجود لهذا المشترك.")
    return {"success": True, "deleted_id": output_id}


@app.get("/api/payments/history")
def get_payments_history_api(current_user: Dict[str, Any] = Depends(_require_user)):
    uid = None if current_user.get("role_id") == "admin" else current_user["id"]
    return {"payments": db.get_payment_history(user_id=uid)}


@app.post("/api/usage/record")
def record_usage_event(
    payload: Dict[str, Any] = Body(...),
    _admin: Dict[str, Any] = Depends(_require_admin),
):
    """
    Admin-only usage recording endpoint.
    """
    target_user_id = int(payload.get("user_id") or _admin["id"])
    metric = str(payload.get("metric", "") or "")
    title = str(payload.get("title", "نشاط في المنصة") or "نشاط في المنصة")
    details = str(payload.get("details", "") or "")
    db.record_user_usage(target_user_id, metric, title, details)
    return {"status": "ok"}


@app.get("/api/db-status")
def get_database_status(_user: Dict[str, Any] = Depends(_require_user)):
    """Returns active database engine info (PostgreSQL External vs SQLite Local)."""
    return db.get_db_info()


@app.get("/login", response_class=HTMLResponse)
async def serve_login():
    """Direct route for login view."""
    index_path = os.path.join(WEB_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="Index HTML not found")
    with open(index_path, "r", encoding="utf-8-sig") as f:
        content = f.read()
    return HTMLResponse(content=content, media_type="text/html; charset=utf-8")


@app.get("/", response_class=HTMLResponse)
async def serve_home():
    index_path = os.path.join(WEB_DIR, "index.html")
    if not os.path.exists(index_path):
        raise HTTPException(status_code=404, detail="Index HTML not found")
    with open(index_path, "r", encoding="utf-8-sig") as f:
        content = f.read()
    return HTMLResponse(content=content, media_type="text/html; charset=utf-8")


@app.get("/api/health")
async def health_check():
    return {
        "status": "online",
        "version": "4.0.0",
    }


@app.get("/api/survey-schema")
async def get_survey_schema():
    """
    Returns the standardized international ATS intake questions schema
    along with golden sample profile data for instant pre-fill.
    """
    return {
        "schema": SURVEY_SCHEMA,
        "golden_sample": GOLDEN_SURVEY_DATA
    }


@app.post("/api/process")
def process_file_direct(
    request: Request,
    file: UploadFile = File(...),
    provider: str = Form("gemini"),
    api_key: Optional[str] = Form(None),
    model: Optional[str] = Form(None),
    languages: str = Form("both"),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    Direct document processing (.docx, .doc, .pdf) -> Generates resumes immediately.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "cv")
    filename_lower = file.filename.lower()
    if not filename_lower.endswith((".docx", ".doc", ".pdf")):
        raise HTTPException(status_code=400, detail="Only .docx, .doc, and .pdf files are supported.")

    job_id = str(uuid.uuid4())[:8]
    client_folder = os.path.join(OUTPUT_DIR, f"job_{job_id}")
    os.makedirs(client_folder, exist_ok=True)

    # Save uploaded file safely
    saved_file_path = _safe_save_upload(file, client_folder)

    lang_list = ["en", "ar"] if languages == "both" else [languages]

    pipeline = CVAgentPipeline(
        provider=provider,
        api_key=resolve_api_key(api_key),
        model=model
    )

    try:
        raw_results = pipeline.process_file(
            file_path=saved_file_path,
            output_dir=client_folder,
            languages=lang_list,
            generate_previews=True
        )

        resp = _format_response(job_id, raw_results)
        updated_user = db.consume_user_quota(_user["id"], "cv", "إنشاء سيرة ذاتية من ملف", f"ملف: {file.filename} (Job #{job_id})")
        cand = next(iter(resp["results"].values()), {}).get("candidate_name") or file.filename
        out_id = db.save_user_output(_user["id"], "cv", f"سيرة ذاتية — {cand}", f"Job #{job_id} ({languages})", resp)
        _persist_output_files_to_db(_user["id"], out_id, resp)
        resp["user"] = updated_user
        return resp
    except Exception as e:
        raise _server_error_500(e)


@app.post("/api/extract-and-detect-gaps")
async def extract_and_detect_gaps(
    request: Request,
    file: UploadFile = File(...),
    provider: str = Form("gemini"),
    api_key: Optional[str] = Form(None),
    model: Optional[str] = Form(None),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    Stage 1 of the Intelligent Gap-Fill workflow:
    Extracts text from Word or PDF, runs AI parsing, and computes the ATS Gap Report.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "cv")
    filename_lower = file.filename.lower()
    if not filename_lower.endswith((".docx", ".doc", ".pdf")):
        raise HTTPException(status_code=400, detail="Only .docx, .doc, and .pdf files are supported.")

    job_id = str(uuid.uuid4())[:8]
    client_folder = os.path.join(OUTPUT_DIR, f"job_{job_id}")
    os.makedirs(client_folder, exist_ok=True)

    saved_file_path = _safe_save_upload(file, client_folder)

    pipeline = CVAgentPipeline(
        provider=provider,
        api_key=resolve_api_key(api_key),
        model=model
    )

    try:
        audit_result = await asyncio.to_thread(pipeline.extract_and_audit, saved_file_path)

        # Cache job data for stage 2 (never persist API keys on disk)
        cache_path = os.path.join(CACHE_DIR, f"{job_id}.json")
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump({
                "job_id": job_id,
                "user_id": _user["id"],
                "file_path": saved_file_path,
                "cv_data": audit_result["cv_data"],
                "provider": provider,
                "model": model
            }, f, ensure_ascii=False, indent=2)

        return {
            "status": "success",
            "job_id": job_id,
            "filename": file.filename,
            "completeness_score": audit_result["gap_report"]["completeness_score"],
            "gaps_count": audit_result["gap_report"]["gaps_count"],
            "has_critical_gaps": audit_result["gap_report"]["has_critical_gaps"],
            "gaps": audit_result["gap_report"]["gaps"],
            "cv_preview": {
                "name": audit_result["cv_data"].get("personal_info", {}).get("full_name"),
                "title": audit_result["cv_data"].get("personal_info", {}).get("target_title"),
                "email": audit_result["cv_data"].get("personal_info", {}).get("email"),
                "phone": audit_result["cv_data"].get("personal_info", {}).get("phone_numbers"),
                "summary": audit_result["cv_data"].get("summary")
            }
        }
    except Exception as e:
        raise _server_error_500(e)


@app.post("/api/fill-gaps-and-generate")
def fill_gaps_and_generate(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    Stage 2 of the Intelligent Gap-Fill workflow:
    Accepts user answers to the mini-survey, merges with extracted data, and builds final resumes.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "cv")
    job_id = payload.get("job_id")
    gap_answers = payload.get("gap_answers", {})
    languages = payload.get("languages", "both")

    if not job_id:
        raise HTTPException(status_code=400, detail="job_id is required.")
    job_id = _validate_job_id(job_id)
    job_data = _load_owned_job_cache(job_id, _user, f"Job session {job_id} not found or expired.")

    client_folder = os.path.join(OUTPUT_DIR, f"job_{job_id}")
    os.makedirs(client_folder, exist_ok=True)

    lang_list = ["en", "ar"] if languages == "both" else [languages]

    pipeline = CVAgentPipeline(
        provider=job_data.get("provider", "gemini"),
        api_key=resolve_api_key(payload.get("api_key") or job_data.get("api_key")),
        model=job_data.get("model")
    )

    try:
        raw_results = pipeline.finalize_with_gaps(
            base_cv_data_dict=job_data["cv_data"],
            gap_answers=gap_answers,
            output_dir=client_folder,
            languages=lang_list,
            generate_previews=True
        )

        resp = _format_response(job_id, raw_results)
        updated_user = db.consume_user_quota(_user["id"], "cv", "إنشاء سيرة ذاتية (استكمال الفجوات)", f"Job #{job_id}")
        cand = next(iter(resp["results"].values()), {}).get("candidate_name") or f"CV #{job_id}"
        out_id = db.save_user_output(_user["id"], "cv", f"سيرة ذاتية — {cand}", f"Job #{job_id} ({languages})", resp)
        _persist_output_files_to_db(_user["id"], out_id, resp)
        resp["user"] = updated_user
        return resp
    except Exception as e:
        raise _server_error_500(e)


@app.post("/api/preview-cv")
def preview_cv_before_generate(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    Generate an interactive HTML CV preview before final PDF/DOCX generation.
    Limited to 3 previews per CV creation cycle (does not consume final cv_quota).
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "cv")

    mode = payload.get("mode", "survey")
    languages = payload.get("languages", "both")
    provider = payload.get("provider", "gemini")
    model = payload.get("model")
    api_key = payload.get("api_key")

    survey_data = None
    base_cv_data_dict = None
    gap_answers = None

    if mode == "gap_fill":
        job_id = payload.get("job_id")
        if not job_id:
            raise HTTPException(status_code=400, detail="job_id is required.")
        job_id = _validate_job_id(job_id)
        job_data = _load_owned_job_cache(job_id, _user, "انتهت صلاحية جلسة الملف. يرجى رفع الملف مجدداً.")
        base_cv_data_dict = job_data["cv_data"]
        gap_answers = payload.get("gap_answers", {})
        provider = job_data.get("provider", provider)
        model = job_data.get("model", model)
        api_key = api_key or job_data.get("api_key")
    else:
        survey_data = payload.get("survey_data", {})
        if not survey_data.get("full_name"):
            raise HTTPException(status_code=400, detail="يرجى إدخال الاسم الكامل أولاً للمعاينة.")

    preview_status = db.consume_cv_preview(_user["id"], max_previews=3)
    if not preview_status.get("allowed"):
        raise HTTPException(
            status_code=429,
            detail="تم استنفاد الحد الأقصى للمعاينة (3 مرات). يمكنك تعديل البيانات ثم الضغط على إنشاء النسخ النهائية."
        )

    pipeline = CVAgentPipeline(
        provider=provider,
        api_key=resolve_api_key(api_key),
        model=model,
    )
    try:
        res = pipeline.preview_cv(
            survey_data=survey_data,
            base_cv_data_dict=base_cv_data_dict,
            gap_answers=gap_answers,
            languages=languages,
        )
        return {
            "success": True,
            "preview_html": res["preview_html"],
            "language": res["language"],
            "preview_count": preview_status["preview_count"],
            "max_previews": preview_status["max_previews"],
            "remaining_previews": preview_status["remaining"],
        }
    except Exception as e:
        raise _server_error_500(e)


@app.post("/api/survey-submit")
def submit_survey(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    Submits a full standardized ATS career survey and creates pixel-perfect resumes.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "cv")
    survey_data = payload.get("survey_data", {})
    languages = payload.get("languages", "both")
    provider = payload.get("provider", "gemini")
    model = payload.get("model")
    api_key = payload.get("api_key")

    if not survey_data.get("full_name"):
        raise HTTPException(status_code=400, detail="Full name is required in survey submission.")

    job_id = str(uuid.uuid4())[:8]
    client_folder = os.path.join(OUTPUT_DIR, f"job_{job_id}")
    os.makedirs(client_folder, exist_ok=True)

    lang_list = ["en", "ar"] if languages == "both" else [languages]

    pipeline = CVAgentPipeline(
        provider=provider,
        api_key=resolve_api_key(api_key),
        model=model
    )

    try:
        raw_results = pipeline.process_survey(
            survey_data=survey_data,
            output_dir=client_folder,
            languages=lang_list,
            generate_previews=True
        )

        resp = _format_response(job_id, raw_results)
        updated_user = db.consume_user_quota(_user["id"], "cv", "إنشاء سيرة ذاتية (استمارة)", f"المرشح: {survey_data.get('full_name')} (Job #{job_id})")
        out_id = db.save_user_output(_user["id"], "cv", f"سيرة ذاتية — {survey_data.get('full_name')}", f"Job #{job_id} ({languages})", resp)
        _persist_output_files_to_db(_user["id"], out_id, resp)
        resp["user"] = updated_user
        return resp
    except Exception as e:
        raise _server_error_500(e)


@app.post("/api/demo")
async def process_demo(
    request: Request,
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    Run instant verification demo with golden Mahmoud Albarram data.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "cv")
    job_id = "demo_albarram"
    client_folder = os.path.join(OUTPUT_DIR, f"job_{job_id}")
    os.makedirs(client_folder, exist_ok=True)

    from run_agent import run_demo_pipeline
    demo_en_src = os.path.join(OUTPUT_DIR, "Agent_Verified_CV_en.pdf")
    if not os.path.exists(demo_en_src):
        run_demo_pipeline()

    for fname in os.listdir(OUTPUT_DIR):
        if fname.startswith("Agent_Verified_CV"):
            src = os.path.join(OUTPUT_DIR, fname)
            dst = os.path.join(client_folder, fname)
            if not os.path.exists(dst):
                shutil.copy(src, dst)

    en_previews = [
        f"/output/job_{job_id}/Agent_Verified_CV_en_page_1.png",
        f"/output/job_{job_id}/Agent_Verified_CV_en_page_2.png"
    ]
    ar_previews = [
        f"/output/job_{job_id}/Agent_Verified_CV_ar_page_1.png",
        f"/output/job_{job_id}/Agent_Verified_CV_ar_page_2.png"
    ]

    return {
        "status": "success",
        "job_id": job_id,
        "results": {
            "en": {
                "pdf_url": f"/output/job_{job_id}/Agent_Verified_CV_en.pdf",
                "pdf_1page_url": f"/output/job_{job_id}/Agent_Verified_CV_en_1page.pdf",
                "docx_url": f"/output/job_{job_id}/Agent_Verified_CV_en.docx",
                "html_url": f"/output/job_{job_id}/Agent_Verified_CV_en.html",
                "json_url": f"/output/job_{job_id}/Agent_Verified_CV_en.json" if os.path.exists(os.path.join(client_folder, "Agent_Verified_CV_en.json")) else f"/output/job_{job_id}/Agent_Verified_CV_en.html",
                "page_count": 2,
                "is_balanced_2_page": True,
                "candidate_name": "Mahmoud Mohammed Albarram",
                "target_title": "Senior Access Network O&M Engineer | Regional Project Manager",
                "previews": en_previews
            },
            "ar": {
                "pdf_url": f"/output/job_{job_id}/Agent_Verified_CV_ar.pdf",
                "pdf_1page_url": f"/output/job_{job_id}/Agent_Verified_CV_ar_1page.pdf",
                "docx_url": f"/output/job_{job_id}/Agent_Verified_CV_ar.docx",
                "html_url": f"/output/job_{job_id}/Agent_Verified_CV_ar.html",
                "json_url": f"/output/job_{job_id}/Agent_Verified_CV_ar.json" if os.path.exists(os.path.join(client_folder, "Agent_Verified_CV_ar.json")) else f"/output/job_{job_id}/Agent_Verified_CV_ar.html",
                "page_count": 2,
                "is_balanced_2_page": True,
                "candidate_name": "محمود محمد البرام",
                "target_title": "مهندس أول تشغيل وصيانة شبكات النفاذ | مدير مشروعات إقليمي",
                "previews": ar_previews
            }
        }
    }


def _format_response(job_id: str, raw_results: Dict[str, Any]) -> Dict[str, Any]:
    formatted_results = {}
    for lang_code, data in raw_results.items():
        preview_urls = [
            f"/output/job_{job_id}/{os.path.basename(p)}" for p in data["previews"]
        ]
        docx_url = f"/output/job_{job_id}/{os.path.basename(data['docx_path'])}" if data.get("docx_path") else None
        pdf_1page_url = (
            f"/output/job_{job_id}/{os.path.basename(data['pdf_1page_path'])}"
            if data.get("pdf_1page_path")
            else None
        )
        html_1page_url = (
            f"/output/job_{job_id}/{os.path.basename(data['html_1page_path'])}"
            if data.get("html_1page_path")
            else None
        )
        formatted_results[lang_code] = {
            "pdf_url": f"/output/job_{job_id}/{os.path.basename(data['pdf_path'])}",
            "pdf_1page_url": pdf_1page_url,
            "docx_url": docx_url,
            "html_url": f"/output/job_{job_id}/{os.path.basename(data['html_path'])}",
            "html_1page_url": html_1page_url,
            "json_url": f"/output/job_{job_id}/{os.path.basename(data['json_path'])}",
            "page_count": data["page_count"],
            "is_balanced_2_page": data["is_balanced_2_page"],
            "candidate_name": data["candidate_name"],
            "target_title": data["target_title"],
            "previews": preview_urls
        }
    return {
        "status": "success",
        "job_id": job_id,
        "results": formatted_results
    }


# ============================================================
# ATS JOB MATCH SCORING ENDPOINTS  (v4.0 — New Feature)
# ============================================================

def _extract_cv_text_from_output_record(matched_out: Dict[str, Any]) -> str:
    """Extract readable CV JSON/text from a saved user_outputs record (even if disk cache was cleared)."""
    p = matched_out.get("payload") or {}
    results_map = p.get("results") or {}
    for lang_key in ("en", "ar"):
        lang_obj = results_map.get(lang_key)
        if isinstance(lang_obj, dict):
            json_url = lang_obj.get("json_url")
            if isinstance(json_url, str) and json_url.startswith("/output/"):
                stored = db.get_stored_file(json_url)
                if stored and stored.get("content"):
                    try:
                        return stored["content"].decode("utf-8", errors="ignore")
                    except Exception:
                        pass
                disk_path = os.path.join(OUTPUT_DIR, json_url[len("/output/"):].lstrip("/\\"))
                if os.path.isfile(disk_path):
                    with open(disk_path, "r", encoding="utf-8", errors="ignore") as f:
                        return f.read()
    cv_json = p.get("tailored_cv") or p.get("cv_data") or results_map.get("en") or results_map.get("ar") or p
    return json.dumps(cv_json, ensure_ascii=False)


def _resolve_ats_cv_source(
    scorer,
    user_id: int,
    job_id: str = "",
    cv_text: str = "",
    cv_output_id: Optional[str] = None,
    cv_file: Optional[UploadFile] = None,
) -> tuple:
    """Resolve CV input from: 1) uploaded CV file, 2) DB saved output, 3) job_id cache/DB, 4) pasted cv_text."""
    if cv_file and cv_file.filename:
        fname_low = cv_file.filename.lower()
        if not fname_low.endswith((".docx", ".doc", ".pdf", ".txt")):
            raise HTTPException(status_code=400, detail="صيغ السيرة الذاتية المدعومة هي PDF و Word (.docx / .doc) و TXT فقط.")
        temp_cv_path = None
        try:
            temp_cv_path = _safe_save_upload(cv_file, UPLOADS_DIR, prefix=f"ats_cv_{uuid.uuid4().hex[:8]}_")
            if fname_low.endswith(".txt"):
                with open(temp_cv_path, "r", encoding="utf-8", errors="ignore") as f:
                    extracted_cv = f.read()
            else:
                extracted_cv = scorer.extract_text_from_file(temp_cv_path)
            if not extracted_cv or not extracted_cv.strip():
                raise HTTPException(status_code=422, detail="تعذر استخراج نص من ملف السيرة الذاتية المرفوع.")
            return (None, extracted_cv.strip())
        finally:
            if temp_cv_path and os.path.exists(temp_cv_path):
                try:
                    os.remove(temp_cv_path)
                except Exception:
                    pass

    if cv_output_id and str(cv_output_id).strip():
        try:
            oid = int(str(cv_output_id).strip())
        except ValueError:
            raise HTTPException(status_code=400, detail="معرف السيرة المحفوظة غير صالح.")
        outputs = db.get_user_outputs(user_id, limit=200)
        matched_out = next((o for o in outputs if o.get("id") == oid), None)
        if not matched_out:
            raise HTTPException(status_code=404, detail="السيرة الذاتية المختارة غير موجودة في قاعدة البيانات.")
        extracted_cv = _extract_cv_text_from_output_record(matched_out)
        if extracted_cv and extracted_cv.strip():
            return (None, extracted_cv.strip())

    if job_id and job_id.strip():
        clean_jid = _validate_job_id(job_id.strip())
        cache_file = os.path.join(CACHE_DIR, f"{clean_jid}.json")
        if os.path.exists(cache_file):
            with open(cache_file, "r", encoding="utf-8") as f:
                cached_job = json.load(f)
            owner_id = cached_job.get("user_id")
            if owner_id is not None and owner_id != user_id:
                raise HTTPException(status_code=403, detail="Access denied: you do not own this CV session.")
            return (clean_jid, None)
        # Fallback: check user_outputs in DB for this job_id
        outputs = db.get_user_outputs(user_id, limit=100)
        matched_out = next((o for o in outputs if clean_jid in str(o.get("summary") or "")), None)
        if matched_out:
            extracted_cv = _extract_cv_text_from_output_record(matched_out)
            if extracted_cv and extracted_cv.strip():
                return (None, extracted_cv.strip())
        return (clean_jid, None)

    if cv_text and cv_text.strip():
        return (None, cv_text.strip())

    raise HTTPException(
        status_code=400,
        detail="يرجى اختيار سيرة ذاتية محفوظة من قاعدة البيانات، أو رفع ملف سيرة ذاتية (Word/PDF)، أو إدخال معرف السيرة، أو لصق نص السيرة."
    )


@app.post("/api/ats-score-text")
def ats_score_from_text(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    ATS Scoring — JD provided as plain text.
    Supports cv_output_id (DB saved CV), job_id, or cv_text.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "ats")
    jd_text = str(payload.get("jd_text") or "").strip()
    job_id = str(payload.get("job_id") or "").strip()
    cv_output_id = payload.get("cv_output_id")
    cv_text = str(payload.get("cv_text") or "").strip()
    model = payload.get("model") or "gemini-3.8-flash"
    api_key = resolve_api_key(payload.get("api_key"))

    if not jd_text:
        raise HTTPException(status_code=400, detail="jd_text is required.")
    if not api_key:
        raise HTTPException(status_code=400, detail="No AI API key configured. Please add your Gemini API key in settings.")

    from cv_agent.ats_scorer import ATSScorer
    scorer = ATSScorer(api_key=api_key, model=model)

    try:
        resolved_jid, resolved_cv = _resolve_ats_cv_source(
            scorer=scorer,
            user_id=_user["id"],
            job_id=job_id,
            cv_text=cv_text,
            cv_output_id=cv_output_id,
        )
        if resolved_jid:
            result = scorer.score_from_job_cache(job_id=resolved_jid, jd_text=jd_text, cache_dir=CACHE_DIR)
        else:
            result = scorer.score_cv_against_jd(cv_text=resolved_cv, jd_text=jd_text)

        updated_user = db.consume_user_quota(_user["id"], "ats", "فحص توافق ATS (نص)", f"النتيجة: {result.get('overall_score', '—')}%")
        db.save_user_output(_user["id"], "ats", f"تقرير ATS ({result.get('overall_score', '—')}%)", jd_text[:120], {"ats_result": result})
        return {"status": "success", "ats_result": result, "user": updated_user}
    except HTTPException:
        raise
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise _server_error_500(e, "تعذر إتمام تحليل ATS")


@app.post("/api/ats-score-cv-file")
def ats_score_with_cv_file(
    request: Request,
    cv_file: UploadFile = File(...),
    jd_text: str = Form(...),
    provider: str = Form("gemini"),
    model: Optional[str] = Form(None),
    api_key: Optional[str] = Form(None),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """ATS Scoring — JD provided as plain text and CV provided as Word/PDF/TXT upload."""
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "ats")
    if not jd_text or not jd_text.strip():
        raise HTTPException(status_code=400, detail="jd_text is required.")
    resolved_key = resolve_api_key(api_key)
    if not resolved_key:
        raise HTTPException(status_code=400, detail="No AI API key configured. Please add your Gemini API key in settings.")

    from cv_agent.ats_scorer import ATSScorer
    scorer = ATSScorer(api_key=resolved_key, model=model or "gemini-3.5-flash")

    try:
        _, resolved_cv = _resolve_ats_cv_source(scorer=scorer, user_id=_user["id"], cv_file=cv_file)
        result = scorer.score_cv_against_jd(cv_text=resolved_cv, jd_text=jd_text.strip())
        updated_user = db.consume_user_quota(_user["id"], "ats", "فحص توافق ATS (ملف سيرة)", f"ملف: {cv_file.filename} • النتيجة: {result.get('overall_score', '—')}%")
        db.save_user_output(_user["id"], "ats", f"تقرير ATS — {cv_file.filename} ({result.get('overall_score', '—')}%)", jd_text[:120], {"ats_result": result})
        return {"status": "success", "ats_result": result, "user": updated_user}
    except HTTPException:
        raise
    except Exception as e:
        raise _server_error_500(e, "تعذر تحليل ملف السيرة الذاتية")


@app.post("/api/ats-score-file")
def ats_score_from_file(
    request: Request,
    file: UploadFile = File(...),
    job_id: str = Form(""),
    cv_text: str = Form(""),
    cv_output_id: str = Form(""),
    cv_file: Optional[UploadFile] = File(None),
    provider: str = Form("gemini"),
    model: Optional[str] = Form(None),
    api_key: Optional[str] = Form(None),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    ATS Scoring — JD provided as Word/PDF file upload.
    CV can come from cv_file, cv_output_id (DB), job_id, or cv_text.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "ats")
    filename_lower = file.filename.lower()
    if not filename_lower.endswith((".docx", ".doc", ".pdf")):
        raise HTTPException(status_code=400, detail="Only .docx, .doc, and .pdf files are supported for JD upload.")

    resolved_key = resolve_api_key(api_key)
    if not resolved_key:
        raise HTTPException(status_code=400, detail="No AI API key configured. Please add your Gemini API key in settings.")

    resolved_model = model or "gemini-3.5-flash"
    temp_path = _safe_save_upload(file, UPLOADS_DIR, prefix=f"jd_{uuid.uuid4().hex[:8]}_")

    from cv_agent.ats_scorer import ATSScorer
    scorer = ATSScorer(api_key=resolved_key, model=resolved_model)

    try:
        jd_text = scorer.extract_text_from_file(temp_path)
        if not jd_text or not jd_text.strip():
            raise HTTPException(status_code=422, detail="Could not extract text from the uploaded JD file.")

        resolved_jid, resolved_cv = _resolve_ats_cv_source(
            scorer=scorer,
            user_id=_user["id"],
            job_id=job_id,
            cv_text=cv_text,
            cv_output_id=cv_output_id,
            cv_file=cv_file,
        )
        if resolved_jid:
            result = scorer.score_from_job_cache(job_id=resolved_jid, jd_text=jd_text, cache_dir=CACHE_DIR)
        else:
            result = scorer.score_cv_against_jd(cv_text=resolved_cv, jd_text=jd_text)

        updated_user = db.consume_user_quota(_user["id"], "ats", "فحص توافق ATS (ملف)", f"ملف: {file.filename} • النتيجة: {result.get('overall_score', '—')}%")
        db.save_user_output(_user["id"], "ats", f"تقرير ATS — {file.filename} ({result.get('overall_score', '—')}%)", jd_text[:120], {"ats_result": result})
        return {"status": "success", "ats_result": result, "jd_extracted_chars": len(jd_text), "user": updated_user}
    except HTTPException:
        raise
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise _server_error_500(e, "تعذر تحليل ملف الوصف الوظيفي")
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/api/ats-score-image")
def ats_score_from_image(
    request: Request,
    file: UploadFile = File(...),
    job_id: str = Form(""),
    cv_text: str = Form(""),
    cv_output_id: str = Form(""),
    cv_file: Optional[UploadFile] = File(None),
    provider: str = Form("gemini"),
    model: Optional[str] = Form(None),
    api_key: Optional[str] = Form(None),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    ATS Scoring — JD provided as an image (screenshot/photo).
    CV can come from cv_file, cv_output_id (DB), job_id, or cv_text.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "ats")
    filename_lower = file.filename.lower()
    allowed_ext = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".tiff")
    if not filename_lower.endswith(allowed_ext):
        raise HTTPException(status_code=400, detail="Only image files are supported (JPG, PNG, WEBP, GIF, BMP, TIFF).")

    resolved_key = resolve_api_key(api_key)
    if not resolved_key:
        raise HTTPException(status_code=400, detail="No AI API key configured. Please add your Gemini API key in settings.")

    resolved_model = model or "gemini-3.5-flash"
    temp_path = _safe_save_upload(file, UPLOADS_DIR, prefix=f"jd_img_{uuid.uuid4().hex[:8]}_")

    from cv_agent.ats_scorer import ATSScorer
    scorer = ATSScorer(api_key=resolved_key, model=resolved_model)

    try:
        jd_text = scorer.extract_text_from_image(temp_path)
        if not jd_text or not jd_text.strip():
            raise HTTPException(status_code=422, detail="Could not extract text from the uploaded image. Please use a clearer image.")

        resolved_jid, resolved_cv = _resolve_ats_cv_source(
            scorer=scorer,
            user_id=_user["id"],
            job_id=job_id,
            cv_text=cv_text,
            cv_output_id=cv_output_id,
            cv_file=cv_file,
        )
        if resolved_jid:
            result = scorer.score_from_job_cache(job_id=resolved_jid, jd_text=jd_text, cache_dir=CACHE_DIR)
        else:
            result = scorer.score_cv_against_jd(cv_text=resolved_cv, jd_text=jd_text)

        updated_user = db.consume_user_quota(_user["id"], "ats", "فحص توافق ATS (صورة)", f"صورة: {file.filename} • النتيجة: {result.get('overall_score', '—')}%")
        db.save_user_output(_user["id"], "ats", f"تقرير ATS — {file.filename} ({result.get('overall_score', '—')}%)", jd_text[:120], {"ats_result": result})
        return {"status": "success", "ats_result": result, "jd_ocr_chars": len(jd_text), "user": updated_user}
    except HTTPException:
        raise
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise _server_error_500(e, "تعذر تحليل صورة الوصف الوظيفي")
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/api/ats-tailor-cv")
def ats_tailor_cv_and_generate_6_files(
    request: Request,
    missing_keywords: str = Form(""),
    jd_text: str = Form(""),
    job_id: str = Form(""),
    cv_text: str = Form(""),
    cv_output_id: str = Form(""),
    cv_file: Optional[UploadFile] = File(None),
    provider: str = Form("gemini"),
    model: Optional[str] = Form(None),
    api_key: Optional[str] = Form(None),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    Tailor the candidate's CV by integrating missing ATS keywords, generate all 6 output files
    (EN & AR: 2-Page PDF, 1-Page PDF, Word DOCX), persist them in DB (service_type='tailored_cv' + stored_files).
    """
    _check_rate_limit(request, "ai", max_req=20, window_sec=60)
    _require_service_quota(_user, "ats")
    resolved_key = resolve_api_key(api_key)
    if not resolved_key:
        raise HTTPException(status_code=400, detail="No AI API key configured. Please add your Gemini API key in settings.")

    from cv_agent.ats_scorer import ATSScorer
    scorer = ATSScorer(api_key=resolved_key, model=model or "gemini-3.5-flash")

    resolved_jid, resolved_cv = _resolve_ats_cv_source(
        scorer=scorer,
        user_id=_user["id"],
        job_id=job_id,
        cv_text=cv_text,
        cv_output_id=cv_output_id,
        cv_file=cv_file,
    )
    if resolved_jid:
        cached_job = _load_owned_job_cache(resolved_jid, _user, "السيرة الذاتية غير موجودة في الذاكرة المؤقتة.")
        resolved_cv = json.dumps(cached_job, ensure_ascii=False)

    kw_list = [k.strip() for k in re.split(r"[,،\n]+", missing_keywords or "") if k.strip()]
    tailor_dossier = (
        "=== ATS KEYWORD TAILORING & GAP-FILL INSTRUCTIONS ===\n"
        "Naturally and truthfully integrate the following target ATS keywords/skills into the candidate's "
        "Competencies, Professional Summary, and relevant Experience/Project descriptions (without fabricating fake employers or dates):\n"
        f"Keywords to Integrate: {', '.join(kw_list) if kw_list else 'Optimize for target JD'}\n"
        + (f"\nTarget Job Description Context:\n{jd_text.strip()[:1800]}\n" if jd_text and jd_text.strip() else "")
        + f"\n=== CANDIDATE SOURCE CV ===\n{resolved_cv}"
    )

    new_job_id = str(uuid.uuid4())[:8]
    client_folder = os.path.join(OUTPUT_DIR, f"job_{new_job_id}")
    os.makedirs(client_folder, exist_ok=True)

    pipeline = CVAgentPipeline(
        provider=provider,
        api_key=resolved_key,
        model=model or "gemini-3.5-flash",
    )

    try:
        raw_results = pipeline._generate_from_raw_text(
            raw_text=tailor_dossier,
            output_dir=client_folder,
            base_name="Tailored_CV",
            languages=["en", "ar"],
            generate_previews=True,
        )
        resp = _format_response(new_job_id, raw_results)
        updated_user = db.consume_user_quota(_user["id"], "ats", "تخصيص السيرة الذاتية لمتطلبات ATS", f"Job #{new_job_id}")
        cand = next(iter(resp["results"].values()), {}).get("candidate_name") or "Candidate"
        out_id = db.save_user_output(
            _user["id"],
            "tailored_cv",
            f"سيرة ذاتية مخصصة — {cand}",
            f"Job #{new_job_id} (both) • {len(kw_list)} كلمة مضافة",
            resp,
        )
        _persist_output_files_to_db(_user["id"], out_id, resp)
        resp["output_id"] = out_id
        resp["user"] = updated_user
        return resp
    except Exception as e:
        raise _server_error_500(e, "تعذر تخصيص وتوليد السيرة الذاتية")


@app.post("/api/ats-export-report")
def export_ats_report(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    Generates an Executive ATS Compatibility Diagnostic Report in PDF & HTML.
    Supports English ('en') and Arabic ('ar').
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    if _user.get("role_id") != "admin" and (_user.get("subscription_status") or "").lower() in ("pending", "suspended", "expired"):
        raise HTTPException(
            status_code=403,
            detail="حسابك معطّل حالياً وبانتظار مراجعة وموافقة الإدارة."
        )
    from cv_agent.ats_report_builder import ATSReportBuilder

    ats_result = payload.get("ats_result")
    if not ats_result or not isinstance(ats_result, dict):
        raise HTTPException(status_code=400, detail="Invalid or missing ats_result.")

    language = payload.get("language", "ar")
    candidate_name = payload.get("candidate_name")
    target_title = payload.get("target_title")
    job_id = payload.get("job_id")
    if job_id:
        job_id = _validate_job_id(str(job_id))

    # If candidate info not provided, try to resolve from job_id cache (enforcing ownership)
    if job_id and (not candidate_name or not target_title):
        try:
            cached = _load_owned_job_cache(job_id, _user)
            cv_data = cached.get("cv_data", {})
            pinfo = cv_data.get("personal_info", {})
            if not candidate_name:
                candidate_name = pinfo.get("full_name")
            if not target_title:
                target_title = pinfo.get("target_title")
        except HTTPException as he:
            if he.status_code == 403:
                raise
        except Exception:
            pass

    builder = ATSReportBuilder()
    reports_dir = os.path.join(OUTPUT_DIR, "ats_reports")
    report_data = builder.generate_report(
        ats_result=ats_result,
        language=language,
        candidate_name=candidate_name,
        target_title=target_title,
        output_dir=reports_dir
    )

    filename = report_data["filename"]
    base_name = os.path.splitext(filename)[0]
    resp = {
        "status": "success",
        "ref_id": report_data["ref_id"],
        "language": report_data["language"],
        "pdf_url": f"/output/ats_reports/{filename}",
        "html_url": f"/output/ats_reports/{base_name}.html",
        "filename": filename
    }
    _persist_output_files_to_db(_user["id"], None, resp)
    return resp


@app.post("/api/generate-cover-letter")
def api_generate_cover_letter(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    Generates an executive tailored cover letter in Arabic or English
    combining candidate facts and target job description with instant PDF export.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "cover_letter")
    from cv_agent.cover_letter_builder import CoverLetterBuilder

    job_id = payload.get("job_id")
    if job_id:
        job_id = _validate_job_id(str(job_id))
    company_name = (payload.get("company_name") or "الشركة المستهدفة").strip()
    target_role = (payload.get("target_role") or "المسمى الوظيفي المستهدف").strip()
    jd_text = (payload.get("jd_text") or "").strip()
    language = payload.get("language", "ar")
    tone = payload.get("tone", "Executive")
    api_key = resolve_api_key(payload.get("api_key"))

    cv_data = None
    if job_id:
        cache_path = os.path.join(CACHE_DIR, f"{job_id}.json")
        if os.path.exists(cache_path):
            try:
                with open(cache_path, "r", encoding="utf-8") as f:
                    cached = json.load(f)
                    cv_data = cached.get("cv_data")
            except Exception:
                pass
        if not cv_data and "demo" in str(job_id).lower():
            json_en = os.path.join(OUTPUT_DIR, "Agent_Verified_CV_en.json")
            if os.path.exists(json_en):
                try:
                    with open(json_en, "r", encoding="utf-8") as f:
                        cv_data = json.load(f)
                except Exception:
                    pass

    builder = CoverLetterBuilder()
    output_dir = os.path.join(OUTPUT_DIR, "cover_letters")
    res = builder.generate(
        cv_data=cv_data,
        jd_text=jd_text,
        company_name=company_name,
        target_role=target_role,
        language=language,
        tone=tone,
        api_key=api_key,
        output_dir=output_dir
    )

    updated_user = db.consume_user_quota(_user["id"], "cover_letter", "توليد خطاب تقديم تنفيذي", f"{company_name} — {target_role}")
    cl_resp = {
        "status": "success",
        "ref_id": res["ref_id"],
        "language": res["language"],
        "candidate_name": res["candidate_name"],
        "target_role": res["target_role"],
        "company_name": res["company_name"],
        "plain_text": res["plain_text"],
        "pdf_url": res["pdf_url"],
        "user": updated_user,
    }
    out_id = db.save_user_output(_user["id"], "cover_letter", f"خطاب تقديم — {company_name}", target_role, cl_resp)
    _persist_output_files_to_db(_user["id"], out_id, cl_resp)
    return cl_resp


@app.post("/api/linkedin-optimize")
async def api_linkedin_optimize(
    request: Request,
    profile_text: str = Form(""),
    target_role: str = Form(""),
    target_industry: str = Form(""),
    language: str = Form("both"),
    output_id: str = Form(""),
    job_id: str = Form(""),
    api_key: str = Form(""),
    model: str = Form("gemini-3.5-flash"),
    file: Optional[UploadFile] = File(None),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    20-Year LinkedIn Strategist & Recruiter SEO Engine:
    Accepts LinkedIn PDF ('Save to PDF'), saved platform CV (output_id/job_id), and/or pasted profile text, returns full optimization blueprint.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "linkedin")

    from cv_agent.linkedin_optimizer import LinkedInOptimizer

    optimizer = LinkedInOptimizer(
        api_key=resolve_api_key(api_key),
        model=model or "gemini-3.5-flash",
    )

    combined_text = (profile_text or "").strip()

    # Optional: Import from saved platform CV (output_id) or active studio session (job_id)
    cv_imported_text = ""
    if output_id and output_id.strip():
        try:
            oid = int(output_id.strip())
            outputs = db.get_user_outputs(_user["id"], limit=50)
            matched_out = next((o for o in outputs if o.get("id") == oid), None)
            if matched_out:
                p = matched_out.get("payload") or {}
                cv_json = p.get("tailored_cv") or p.get("cv_data") or p
                cv_imported_text = json.dumps(cv_json, ensure_ascii=False)
                if not target_role and matched_out.get("summary"):
                    target_role = str(matched_out.get("summary"))[:120]
        except Exception:
            pass
    elif job_id and job_id.strip() and job_id.strip() != "demo":
        try:
            clean_jid = _validate_job_id(job_id.strip())
            cache_path = os.path.join(CACHE_DIR, f"{clean_jid}.json")
            if os.path.exists(cache_path):
                with open(cache_path, "r", encoding="utf-8") as cf:
                    cv_imported_text = cf.read()
        except Exception:
            pass

    if cv_imported_text:
        combined_text = (combined_text + "\n\n=== PLATFORM CV DATA ===\n" + cv_imported_text).strip()

    temp_path = None
    pdf_li_username = ""
    if file and file.filename:
        try:
            temp_path = _safe_save_upload(file, UPLOADS_DIR, prefix=f"li_{uuid.uuid4().hex[:8]}_")
            if temp_path.lower().endswith(".pdf"):
                try:
                    import fitz
                    doc = fitz.open(temp_path)
                    for page in doc:
                        for lnk in page.get_links():
                            uri = lnk.get("uri") or ""
                            m_u = re.search(r"linkedin\.com/in/([A-Za-z0-9\-_%]+)", uri, re.I)
                            if m_u:
                                cand_u = m_u.group(1).strip("/.,;:")
                                if cand_u and not cand_u.endswith("-") and cand_u.lower() not in ("me", "in", "pub"):
                                    pdf_li_username = cand_u
                                    break
                        if pdf_li_username:
                            break
                    doc.close()
                except Exception:
                    pass
            extracted = optimizer.extract_text_from_file(temp_path)
            if extracted and extracted.strip():
                combined_text = (extracted.strip() + "\n\n" + combined_text).strip()
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"تعذر قراءة الملف المرفوع ({file.filename}): {e}"
            )
        finally:
            if temp_path and os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass

    if not combined_text:
        raise HTTPException(
            status_code=400,
            detail="يرجى رفع ملف LinkedIn PDF أو اختيار سيرة ذاتية من المنصة أو لصق نبذة/خبرات حسابك أولاً."
        )

    try:
        report = optimizer.optimize_profile(
            profile_text=combined_text,
            target_role=target_role,
            target_industry=target_industry,
            language=language,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise _server_error_500(e)

    try:
        updated_user = db.consume_user_quota(
            _user["id"],
            "linkedin",
            "تحسين ملف LinkedIn الشامل",
            f"الوظيفة المستهدفة: {target_role or 'عام'} (النتيجة: {report.get('profile_score', 0)}%)",
        )
    except Exception as e:
        raise _server_error_500(e, "خطأ في تحديث الرصيد")

    li_username = pdf_li_username
    if not li_username:
        unwrapped_text = re.sub(
            r"(linkedin\.com/in/[A-Za-z0-9\-_%]*-)\s*\r?\n\s*([A-Za-z0-9\-_%]+)",
            r"\1\2",
            combined_text,
            flags=re.I,
        )
        m_li = re.search(r"linkedin\.com/in/([A-Za-z0-9\-_%]+)", unwrapped_text, re.I)
        if m_li:
            cand = m_li.group(1).strip("/.,;:")
            if cand and not cand.endswith("-") and cand.lower() not in ("me", "in", "pub"):
                li_username = cand
    if isinstance(report, dict) and li_username and not report.get("linkedin_username"):
        report["linkedin_username"] = li_username

    resp = {
        "status": "success",
        "report": report,
        "linkedin_username": li_username,
        "user": updated_user,
    }
    try:
        db.save_user_output(
            _user["id"],
            "linkedin",
            f"تحسين LinkedIn — {target_role or 'ملف مهني'}",
            f"النتيجة: {report.get('profile_score', 0)}%",
            {"report": report},
        )
    except Exception as save_err:
        print(f"⚠️ LinkedIn save_user_output warning: {save_err}")
    return resp


def _execute_find_jobs(
    request: Request,
    _user: Dict[str, Any],
    output_id: Optional[str] = None,
    profile_text: str = "",
    target_role: str = "",
    location: str = "",
    work_mode: str = "any",
    salary_expectation: str = "",
    api_key: str = "",
    model: str = "gemini-3.5-flash",
) -> Dict[str, Any]:
    """Shared job-matching execution used by both JSON and file-upload endpoints."""
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)

    is_admin = _user.get("role_id") == "admin"
    if not is_admin:
        status = (_user.get("subscription_status") or "").lower()
        if status in ("pending", "suspended", "expired"):
            raise HTTPException(
                status_code=403,
                detail="حسابك معطّل حالياً وبانتظار مراجعة وموافقة الإدارة."
            )

    free_used = int(_user.get("jobs_free_used") or 0)
    free_remaining = max(0, 3 - free_used)
    paid_quota = int(_user.get("jobs_quota") or 0)

    if is_admin:
        limit = 10
        used_free_tier = False
        tier_label = "admin"
    elif paid_quota > 0:
        limit = min(10, paid_quota)
        used_free_tier = False
        tier_label = "paid"
    elif free_remaining > 0:
        limit = free_remaining
        used_free_tier = True
        tier_label = "free"
    else:
        raise HTTPException(
            status_code=403,
            detail="تم استهلاك الـ 3 فرص عمل المجانية المتاحة لك. يمكنك طلب باقة 10 فرص عمل مخصصة (45 ج.م فقط) أو باقة «فرصتك الكاملة™» من صفحة الباقات والتسعير."
        )

    if output_id and not profile_text:
        try:
            oid = int(output_id)
            outputs = db.get_user_outputs(_user["id"], limit=50)
            matched_out = next((o for o in outputs if o.get("id") == oid), None)
            if matched_out:
                profile_text = _extract_cv_text_from_output_record(matched_out)
                p = matched_out.get("payload") or {}
                results_map = p.get("results") or {}
                for cand_obj in (p.get("tailored_cv"), p.get("cv_data"), results_map.get("en"), results_map.get("ar")):
                    if not target_role and isinstance(cand_obj, dict):
                        pi = cand_obj.get("personal_info") if isinstance(cand_obj.get("personal_info"), dict) else cand_obj
                        inferred_title = str(pi.get("target_title") or pi.get("job_title") or "").strip()
                        if inferred_title:
                            target_role = inferred_title[:120]
                            break
        except Exception:
            pass

    if not profile_text:
        raise HTTPException(
            status_code=400,
            detail="يرجى اختيار سيرة ذاتية منشأة من المنصة، أو رفع ملف سيرة ذاتية، أو لصق ملخص خبراتك ومهاراتك أولاً."
        )

    from cv_agent.job_matcher import JobMatcherEngine
    engine = JobMatcherEngine(
        api_key=resolve_api_key(api_key),
        model=model or "gemini-3.5-flash",
    )

    try:
        result = engine.find_jobs(
            profile_text=profile_text,
            target_role=target_role,
            location=location,
            work_mode=work_mode,
            salary_expectation=salary_expectation,
            limit=limit,
        )
    except Exception as e:
        raise _server_error_500(e)

    returned_count = len(result.get("jobs") or []) or limit
    updated_user = db.consume_jobs_search(
        _user["id"],
        jobs_count=returned_count,
        used_free_tier=used_free_tier,
        action_title=f"بحث عن فرص عمل بالذكاء الاصطناعي ({returned_count} فرص)",
        details=f"المسمى: {target_role or result.get('detected_role', 'عام')} • الباقة: {tier_label}",
    )

    resp = {
        "status": "success",
        "tier": tier_label,
        "result": result,
        "user": updated_user,
    }
    db.save_user_output(
        _user["id"],
        "jobs",
        f"فرص عمل متوافقة ({returned_count}) — {target_role or result.get('detected_role', 'ملف مهني')}",
        f"{location or 'Egypt / MENA / Remote'} • {returned_count} فرص",
        resp,
    )
    return resp


@app.post("/api/find-jobs")
def api_find_jobs(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """AI Job Opportunities & Recruitment Matcher (JSON intake)."""
    return _execute_find_jobs(
        request=request,
        _user=_user,
        output_id=payload.get("output_id"),
        profile_text=str(payload.get("profile_text") or "").strip(),
        target_role=str(payload.get("target_role") or "").strip(),
        location=str(payload.get("location") or "").strip(),
        work_mode=str(payload.get("work_mode") or "any").strip(),
        salary_expectation=str(payload.get("salary_expectation") or "").strip(),
        api_key=str(payload.get("api_key") or "").strip(),
        model=str(payload.get("model") or "gemini-3.5-flash").strip(),
    )


@app.post("/api/find-jobs-file")
async def api_find_jobs_file(
    request: Request,
    file: UploadFile = File(...),
    profile_text: str = Form(""),
    target_role: str = Form(""),
    location: str = Form(""),
    work_mode: str = Form("any"),
    salary_expectation: str = Form(""),
    api_key: str = Form(""),
    model: str = Form("gemini-3.5-flash"),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """AI Job Opportunities & Recruitment Matcher with external CV file upload (.pdf, .docx, .doc, .txt)."""
    if not file or not file.filename:
        raise HTTPException(status_code=400, detail="يرجى اختيار ملف سيرة ذاتية أولاً.")

    filename_lower = file.filename.lower()
    if not filename_lower.endswith((".pdf", ".docx", ".doc", ".txt")):
        raise HTTPException(status_code=400, detail="الصيغ المدعومة هي PDF و Word (.docx / .doc) و TXT فقط.")

    temp_path = None
    extracted_text = ""
    try:
        temp_path = _safe_save_upload(file, UPLOADS_DIR, prefix=f"jobs_cv_{uuid.uuid4().hex[:8]}_")
        if filename_lower.endswith(".txt"):
            with open(temp_path, "r", encoding="utf-8", errors="ignore") as f:
                extracted_text = f.read()
        else:
            from cv_agent.ats_scorer import ATSScorer
            scorer = ATSScorer(api_key=resolve_api_key(api_key))
            extracted_text = scorer.extract_text_from_file(temp_path)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"تعذر قراءة ملف السيرة الذاتية ({file.filename}): {e}")
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass

    combined_text = (extracted_text or "").strip()
    if profile_text and profile_text.strip():
        combined_text = (combined_text + "\n\n" + profile_text.strip()).strip()

    if not combined_text:
        raise HTTPException(status_code=400, detail="لم يتم استخراج نص من الملف المرفوع. تأكد أن الملف ليس صورة ممسوحة ضوئياً فقط.")

    return _execute_find_jobs(
        request=request,
        _user=_user,
        output_id=None,
        profile_text=combined_text,
        target_role=target_role.strip(),
        location=location.strip(),
        work_mode=work_mode.strip() or "any",
        salary_expectation=salary_expectation.strip(),
        api_key=api_key.strip(),
        model=model.strip() or "gemini-3.5-flash",
    )


@app.post("/api/search-egypt-jobs")
def api_search_egypt_jobs(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """Direct Egypt AI Job Search — returns 5 real jobs for an exact role and Egyptian city."""
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    if _user.get("role_id") != "admin" and (_user.get("subscription_status") or "").lower() in ("pending", "suspended", "expired"):
        raise HTTPException(status_code=403, detail="حسابك معطّل حالياً وبانتظار مراجعة وموافقة الإدارة.")

    job_title = str(payload.get("job_title") or "").strip()
    city = str(payload.get("city") or "").strip()
    limit = min(max(int(payload.get("limit") or 5), 1), 10)
    if not job_title:
        raise HTTPException(status_code=400, detail="يرجى إدخال المسمى الوظيفي المطلوب (مثال: محاسب).")

    from cv_agent.job_matcher import search_egypt_direct_jobs
    result = search_egypt_direct_jobs(
        job_title=job_title,
        city=city,
        limit=limit,
        api_key=resolve_api_key(str(payload.get("api_key") or "")),
        model=str(payload.get("model") or "gemini-3.5-flash"),
    )
    return {"status": "success", "result": result}


@app.post("/api/generate-portfolio")
async def api_generate_portfolio(
    request: Request,
    cv_text: str = Form(""),
    output_id: str = Form(""),
    language: str = Form("ar"),
    theme: str = Form("executive_dark"),
    linkedin_url: str = Form(""),
    github_url: str = Form(""),
    whatsapp: str = Form(""),
    api_key: str = Form(""),
    model: str = Form("gemini-3.5-flash"),
    cv_file: Optional[UploadFile] = File(None),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    AI Executive Portfolio Studio:
    Generates a live hosted public portfolio (/p/{slug}), downloadable HTML, and Portfolio PDF
    from a saved platform CV, uploaded CV file, or pasted CV text.
    """
    _check_rate_limit(request, "ai", max_req=20, window_sec=60)
    _require_service_quota(_user, "portfolio")

    resolved_cv = (cv_text or "").strip()
    if output_id and output_id.strip():
        try:
            oid = int(output_id.strip())
            outputs = db.get_user_outputs(_user["id"], limit=60)
            matched_out = next((o for o in outputs if o.get("id") == oid), None)
            if matched_out:
                p = matched_out.get("payload") or {}
                cv_json = p.get("tailored_cv") or p.get("cv_data") or p
                resolved_cv = (resolved_cv + "\n" + json.dumps(cv_json, ensure_ascii=False)).strip()
        except Exception:
            pass
    if cv_file and cv_file.filename:
        extracted = _extract_upload_text_temp(cv_file, "port_cv")
        if extracted:
            resolved_cv = (extracted + "\n\n" + resolved_cv).strip()

    if not resolved_cv:
        raise HTTPException(status_code=400, detail="يرجى اختيار سيرة ذاتية محفوظة، أو رفع ملف سيرة ذاتية، أو لصق بيانات السيرة أولاً.")

    from cv_agent.portfolio_builder import PortfolioBuilder
    builder = PortfolioBuilder()
    port_dir = os.path.join(OUTPUT_DIR, "portfolios")
    try:
        res = await asyncio.to_thread(
            builder.generate_portfolio,
            cv_source=resolved_cv,
            output_dir=port_dir,
            language=language,
            theme=theme,
            socials={
                "linkedin": linkedin_url.strip(),
                "github": github_url.strip(),
                "whatsapp": whatsapp.strip(),
            },
            api_key=resolve_api_key(api_key),
            model=model or "gemini-3.5-flash",
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise _server_error_500(exc, "فشل إنشاء البورتفوليو الاحترافي")

    slug = res["slug"]
    db.save_portfolio(
        user_id=_user["id"],
        slug=slug,
        title=res["title"],
        language=res["language"],
        theme=res["theme"],
        html_content=res["html_content"],
    )

    resp = {
        "status": "success",
        "slug": slug,
        "title": res["title"],
        "live_url": f"/p/{slug}",
        "html_url": f"/output/portfolios/{res['html_filename']}",
        "pdf_url": f"/output/portfolios/{res['pdf_filename']}",
        "portfolio_data": res["portfolio_data"],
    }
    updated_user = db.consume_user_quota(_user["id"], "portfolio", "إنشاء بورتفوليو احترافي", res["title"])
    out_id = db.save_user_output(_user["id"], "portfolio", f"بورتفوليو — {res['title']}", f"/p/{slug} ({res['theme']})", resp)
    _persist_output_files_to_db(_user["id"], out_id, resp)
    resp["output_id"] = out_id
    resp["user"] = updated_user
    return resp


@app.get("/p/{slug}", response_class=HTMLResponse)
def view_public_portfolio(slug: str):
    """Public live hosted executive portfolio page."""
    clean_slug = re.sub(r"[^A-Za-z0-9_-]", "", slug or "")
    if not clean_slug:
        raise HTTPException(status_code=404, detail="Portfolio not found.")
    port = db.get_portfolio_by_slug(clean_slug)
    if not port:
        raise HTTPException(status_code=404, detail="البورتفوليو غير موجود.")
    return HTMLResponse(content=port["html_content"])


def _extract_upload_text_temp(upload: Optional[UploadFile], prefix: str) -> str:
    if not upload or not upload.filename:
        return ""
    temp_path = None
    try:
        temp_path = _safe_save_upload(upload, UPLOADS_DIR, prefix=f"{prefix}_{uuid.uuid4().hex[:8]}_")
        ext = os.path.splitext(temp_path)[1].lower()
        if ext == ".txt":
            with open(temp_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read().strip()
        from cv_agent.extractor import DocumentExtractor
        return (DocumentExtractor.extract_text(temp_path) or "").strip()
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass


@app.post("/api/interview-prep")
async def api_interview_prep(
    request: Request,
    cv_text: str = Form(""),
    jd_text: str = Form(""),
    target_role: str = Form(""),
    company_name: str = Form(""),
    interview_stage: str = Form("technical_functional"),
    language: str = Form("both"),
    output_id: str = Form(""),
    job_id: str = Form(""),
    api_key: str = Form(""),
    model: str = Form("gemini-3.5-flash"),
    cv_file: Optional[UploadFile] = File(None),
    jd_file: Optional[UploadFile] = File(None),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """
    25-Year Global HR & Talent Acquisition Interview Prep Engine:
    Generates tailored STAR answers, gap defense scripts, recruiter mindset,
    reverse questions, and salary negotiation playbook for a specific job.
    """
    _check_rate_limit(request, "ai", max_req=25, window_sec=60)
    _require_service_quota(_user, "interview_prep")

    resolved_cv = (cv_text or "").strip()
    if output_id and output_id.strip():
        try:
            oid = int(output_id.strip())
            outputs = db.get_user_outputs(_user["id"], limit=60)
            matched_out = next((o for o in outputs if o.get("id") == oid), None)
            if matched_out:
                p = matched_out.get("payload") or {}
                cv_json = p.get("tailored_cv") or p.get("cv_data") or p
                resolved_cv = (resolved_cv + "\n\n=== PLATFORM CV DATA ===\n" + json.dumps(cv_json, ensure_ascii=False)).strip()
        except Exception:
            pass
    elif job_id and job_id.strip() and job_id.strip() != "demo":
        try:
            clean_jid = _validate_job_id(job_id.strip())
            cache_path = os.path.join(CACHE_DIR, f"{clean_jid}.json")
            if os.path.exists(cache_path):
                with open(cache_path, "r", encoding="utf-8") as cf:
                    resolved_cv = (resolved_cv + "\n\n" + cf.read()).strip()
        except Exception:
            pass

    if cv_file and cv_file.filename:
        try:
            ext_cv = _extract_upload_text_temp(cv_file, "iv_cv")
            if ext_cv:
                resolved_cv = (ext_cv + "\n\n" + resolved_cv).strip()
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"تعذر قراءة ملف السيرة الذاتية ({cv_file.filename}): {e}")

    resolved_jd = (jd_text or "").strip()
    if jd_file and jd_file.filename:
        try:
            ext_jd = _extract_upload_text_temp(jd_file, "iv_jd")
            if ext_jd:
                resolved_jd = (ext_jd + "\n\n" + resolved_jd).strip()
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"تعذر قراءة ملف الوصف الوظيفي ({jd_file.filename}): {e}")

    if not resolved_cv:
        raise HTTPException(status_code=400, detail="يرجى اختيار سيرة ذاتية من المنصة أو رفع/لصق سيرتك الذاتية.")
    if not resolved_jd:
        raise HTTPException(status_code=400, detail="يرجى إدخال الوصف الوظيفي (نص أو ملف) للوظيفة المستهدفة.")

    from cv_agent.interview_prep import InterviewPrepEngine
    engine = InterviewPrepEngine(
        api_key=resolve_api_key(api_key),
        model=model or "gemini-3.5-flash",
    )

    try:
        bilingual = engine.generate_bilingual_blueprints(
            cv_text=resolved_cv,
            jd_text=resolved_jd,
            target_role=target_role,
            company_name=company_name,
            interview_stage=interview_stage,
            language=language,
        )
        blueprint = bilingual["primary"]
        ar_bp = bilingual["ar"]
        en_bp = bilingual["en"]
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise _server_error_500(e, "تعذر توليد خطة التجهيز للانترفيو")

    # Build BOTH Arabic & English executive A4 PDFs
    pdf_ar_url = ""
    pdf_en_url = ""
    try:
        from cv_agent.interview_report_builder import InterviewReportBuilder
        rep_builder = InterviewReportBuilder()
        iv_out_dir = os.path.join(OUTPUT_DIR, "interview_reports")
        cand_name = _user.get("full_name") or _user.get("username") or "Executive Candidate"
        ar_res = rep_builder.generate_report(ar_bp, language="ar", candidate_name=cand_name, output_dir=iv_out_dir)
        en_res = rep_builder.generate_report(en_bp, language="en", candidate_name=cand_name, output_dir=iv_out_dir)
        pdf_ar_url = ar_res.get("pdf_url") or ""
        pdf_en_url = en_res.get("pdf_url") or ""
    except Exception as pdf_err:
        print(f"⚠️ InterviewPrep PDF generation warning: {pdf_err}")

    blueprint["pdf_ar_url"] = pdf_ar_url
    blueprint["pdf_en_url"] = pdf_en_url
    blueprint["ar_report"] = ar_bp
    blueprint["en_report"] = en_bp

    role_label = blueprint.get("target_role") or target_role or "المقابلة الشخصية"
    comp_label = blueprint.get("company_name") or company_name or ""
    title_str = f"تجهيز انترفيو — {role_label}" + (f" ({comp_label})" if comp_label else "")
    summary_str = f"Readiness {blueprint.get('readiness_score', 0)}% · {interview_stage}"

    out_id = None
    try:
        out_id = db.save_user_output(
            _user["id"],
            "interview_prep",
            title_str,
            summary_str,
            blueprint,
        )
        _persist_output_files_to_db(_user["id"], out_id, blueprint)
    except Exception as save_err:
        print(f"⚠️ InterviewPrep save_user_output warning: {save_err}")

    updated_user = db.consume_user_quota(
        _user["id"],
        "interview_prep",
        "التجهيز الاحترافي للانترفيو",
        f"{role_label}" + (f" — {comp_label}" if comp_label else ""),
    )

    return {
        "status": "success",
        "output_id": out_id,
        "pdf_ar_url": pdf_ar_url,
        "pdf_en_url": pdf_en_url,
        "report": blueprint,
        "user": updated_user,
    }


@app.post("/api/interview-evaluate")
def api_interview_evaluate(
    request: Request,
    payload: Dict[str, Any] = Body(...),
    _user: Dict[str, Any] = Depends(_require_user),
):
    """Live Mock Interview Answer Evaluator (25-Year HR Coach Feedback)."""
    _check_rate_limit(request, "ai", max_req=30, window_sec=60)
    if _user.get("role_id") != "admin":
        st = (_user.get("subscription_status") or "").lower()
        if st in ("pending", "suspended", "expired"):
            raise HTTPException(status_code=403, detail="حسابك معطّل حالياً وبانتظار مراجعة وموافقة الإدارة.")

    from cv_agent.interview_prep import InterviewPrepEngine
    engine = InterviewPrepEngine(
        api_key=resolve_api_key(payload.get("api_key")),
        model=str(payload.get("model") or "gemini-3.5-flash"),
    )
    try:
        ev = engine.evaluate_answer(
            question=str(payload.get("question") or ""),
            user_answer=str(payload.get("user_answer") or ""),
            jd_text=str(payload.get("jd_text") or ""),
            target_role=str(payload.get("target_role") or ""),
            company_name=str(payload.get("company_name") or ""),
            language=str(payload.get("language") or "both"),
        )
        return {"status": "success", "evaluation": ev}
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise _server_error_500(e, "تعذر تقييم الإجابة")


@app.post("/api/user/outputs/{output_id}/interview-pdf")
def api_generate_saved_interview_pdf(
    output_id: int,
    lang: str = "ar",
    _user: Dict[str, Any] = Depends(_require_user),
):
    """Ensure AR & EN PDFs exist for any saved interview_prep output (including older sessions) and return pdf_url."""
    target_lang = "ar" if str(lang).lower().startswith("ar") else "en"
    outputs = db.get_user_outputs(_user["id"], limit=200)
    matched = next((o for o in outputs if o.get("id") == output_id), None)
    if not matched:
        raise HTTPException(status_code=404, detail="الجلسة غير موجودة")
    if matched.get("service_type") != "interview_prep":
        raise HTTPException(status_code=400, detail="هذا المخرج ليس من نوع التجهيز للانترفيو")

    p = matched.get("payload") or {}
    if isinstance(p, str):
        try:
            p = json.loads(p)
        except Exception:
            p = {}

    url_key = "pdf_ar_url" if target_lang == "ar" else "pdf_en_url"
    existing_url = p.get(url_key)
    if isinstance(existing_url, str) and existing_url.startswith("/output/"):
        rel = existing_url[len("/output/"):].lstrip("/\\")
        disk_path = os.path.abspath(os.path.join(OUTPUT_DIR, rel))
        if os.path.isfile(disk_path) or db.get_stored_file(existing_url):
            return {"status": "success", "pdf_url": existing_url}

    # Build missing PDF on-the-fly
    from cv_agent.interview_prep import InterviewPrepEngine
    from cv_agent.interview_report_builder import InterviewReportBuilder

    sub_key = "ar_report" if target_lang == "ar" else "en_report"
    bp = p.get(sub_key)
    if not isinstance(bp, dict) or not bp.get("questions"):
        sample_txt = " ".join([
            str((p.get("elevator_pitch") or {}).get("pitch_30s") or ""),
            str(((p.get("questions") or [{}])[0] if p.get("questions") else {}).get("question") or ""),
        ])
        ar_chars = sum(1 for ch in sample_txt if "\u0600" <= ch <= "\u06FF")
        src_is_ar = ar_chars >= 20
        if (target_lang == "ar" and src_is_ar) or (target_lang == "en" and not src_is_ar):
            bp = p
        else:
            try:
                engine = InterviewPrepEngine(api_key=resolve_api_key(None), model="gemini-3.5-flash")
                bp = engine.translate_blueprint(p, target_lang)
            except Exception:
                bp = p

    rep_builder = InterviewReportBuilder()
    iv_out_dir = os.path.join(OUTPUT_DIR, "interview_reports")
    cand_name = _user.get("full_name") or _user.get("username") or "Executive Candidate"
    res = rep_builder.generate_report(bp, language=target_lang, candidate_name=cand_name, output_dir=iv_out_dir)
    pdf_url = res.get("pdf_url") or ""
    if not pdf_url:
        raise HTTPException(status_code=500, detail="تعذر إنشاء ملف PDF")

    p[url_key] = pdf_url
    p[sub_key] = bp
    _persist_output_files_to_db(_user["id"], output_id, {url_key: pdf_url})
    db.update_user_output_payload(_user["id"], output_id, p)
    return {"status": "success", "pdf_url": pdf_url}


def _send_contact_email_async(name: str, email: str, subject: str, message: str, msg_id: int):
    """Best-effort background email notification to the official admin inbox."""
    import smtplib
    import threading
    from email.message import EmailMessage

    target_email = os.environ.get("CONTACT_NOTIFY_EMAIL", "mahmoud.albarram@yahoo.com").strip()
    smtp_host = os.environ.get("SMTP_HOST", "").strip()
    smtp_port = int(os.environ.get("SMTP_PORT", "465") or "465")
    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_pass = os.environ.get("SMTP_PASS", "").strip()

    if not (smtp_host and smtp_user and smtp_pass and target_email):
        print(f"📩 Contact #{msg_id} saved to DB (SMTP not configured; target={target_email})")
        return

    def _worker():
        try:
            msg = EmailMessage()
            msg["Subject"] = f"[HirePath AI™] رسالة جديدة #{msg_id}: {subject}"
            msg["From"] = smtp_user
            msg["To"] = target_email
            msg["Reply-To"] = email
            msg.set_content(
                f"رسالة جديدة من نموذج تواصل معنا — HirePath AI™\n"
                f"------------------------------------------\n"
                f"رقم الرسالة: #{msg_id}\n"
                f"الاسم: {name}\n"
                f"البريد: {email}\n"
                f"الموضوع: {subject}\n\n"
                f"نص الرسالة:\n{message}\n"
            )
            if smtp_port == 465:
                with smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=15) as srv:
                    srv.login(smtp_user, smtp_pass)
                    srv.send_message(msg)
            else:
                with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as srv:
                    srv.starttls()
                    srv.login(smtp_user, smtp_pass)
                    srv.send_message(msg)
            print(f"✅ Contact #{msg_id} forwarded to {target_email}")
        except Exception as exc:
            print(f"⚠️ Contact email forward failed for #{msg_id}: {exc}")

    threading.Thread(target=_worker, daemon=True).start()


@app.post("/api/public/quick-ats-grade")
def api_public_quick_ats_grade(
    request: Request,
    cv_text: str = Form(""),
    target_role: str = Form(""),
    cv_file: Optional[UploadFile] = File(None),
):
    """
    Free 5-Second ATS Grader (Public Lead Magnet):
    Fast deterministic ATS audit of pasted CV text or uploaded file (.pdf/.docx/.txt).
    """
    _check_rate_limit(request, "public_grader", max_req=12, window_sec=60)
    raw = (cv_text or "").strip()
    if cv_file and cv_file.filename:
        extracted = _extract_upload_text_temp(cv_file, "lead_ats")
        if extracted:
            raw = (extracted + "\n" + raw).strip()

    if len(raw) < 40:
        raise HTTPException(status_code=400, detail="يرجى لصق نص السيرة الذاتية (40 حرفاً على الأقل) أو رفع ملف PDF / Word.")

    low = raw.lower()
    words = re.findall(r"\S+", raw)
    word_count = len(words)

    score = 32
    issues_ar, issues_en = [], []
    wins_ar, wins_en = [], []

    # 1. Contact & LinkedIn completeness
    has_email = bool(re.search(r"[A-Za-z0-9_.+-]+@[A-Za-z0-9-]+\.[A-Za-z0-9-.]+", raw))
    has_phone = bool(re.search(r"\+?\d[\d\s\-()]{7,}\d", raw))
    has_linkedin = "linkedin.com" in low
    if has_email and has_phone:
        score += 12
        wins_ar.append("بيانات التواصل الأساسية (البريد والهاتف) متوفرة")
        wins_en.append("Core contact details (email & phone) detected")
    else:
        issues_ar.append("بيانات التواصل ناقصة أو غير واضحة لأنظمة الفحص الآلي (ATS)")
        issues_en.append("Missing or unparseable contact details (email/phone)")

    if has_linkedin:
        score += 6
    else:
        issues_ar.append("غياب رابط LinkedIn الشخصي يضعف الموثوقية لدى مسؤولي التوظيف")
        issues_en.append("Missing LinkedIn profile URL reduces recruiter trust")

    # 2. Quantified metrics & KPIs
    metrics = re.findall(r"\b\d+(?:\.\d+)?\s*(?:%|k|m|b|\$|egp|sar|aed|ألف|مليون|بالمئة|سنوات)\b", low)
    if len(metrics) >= 3:
        score += 18
        wins_ar.append(f"تحتوي السيرة على {len(metrics)} مؤشرات وأرقام قياس للأثر")
        wins_en.append(f"Contains {len(metrics)} quantified impact metrics")
    elif len(metrics) >= 1:
        score += 8
        issues_ar.append("نسبة الأرقام ومؤشرات الأداء (KPIs / %) قليلة جداً — الشركات تفضل الإنجاز الموثق رقمياً")
        issues_en.append("Too few quantified KPIs (%, $, revenue, time saved) to prove impact")
    else:
        issues_ar.append("السيرة خالية تقريباً من الأرقام ومؤشرات الأداء (تظهر كوصف وظيفي روتيني)")
        issues_en.append("Zero quantified metrics found — reads like a generic job description")

    # 3. Executive structure & sections
    section_hits = sum(1 for kw in (
        "experience", "education", "skills", "summary", "projects",
        "الخبر", "التعليم", "المؤهلات", "المهارات", "الملخص", "المشاريع"
    ) if kw in low)
    if section_hits >= 4:
        score += 14
        wins_ar.append("هيكل الأقسام القياسي واضح (خبرات، تعليم، مهارات)")
        wins_en.append("Standard ATS section headers detected")
    else:
        issues_ar.append("عناوين الأقسام القياسية غير مكتملة مما يربك قراءة أنظمة ATS")
        issues_en.append("Incomplete standard ATS section headers (Summary, Experience, Skills, Education)")

    # 4. Word count / density
    if 220 <= word_count <= 950:
        score += 10
        wins_ar.append("حجم المحتوى متوازن ومناسب لصفحة أو صفحتين")
        wins_en.append("Balanced resume length for 1–2 page ATS parsing")
    elif word_count < 220:
        issues_ar.append(f"السيرة مختصرة جداً ({word_count} كلمة) وتفتقر للتفاصيل والمشاريع")
        issues_en.append(f"Resume is too brief ({word_count} words) and lacks achievement depth")
    else:
        score += 4
        issues_ar.append(f"السيرة طويلة ({word_count} كلمة) وتحتاج تكثيفاً تنفيذياً لتجنب التشتت")
        issues_en.append(f"Resume is overly dense ({word_count} words); needs executive tightening")

    # 5. Passive phrasing check
    passive_hits = sum(1 for p in ("responsible for", "duties included", "worked on", "مسؤول عن", "القيام ب", "المساعدة في") if p in low)
    if passive_hits >= 2:
        issues_ar.append("استخدام عبارات سلبية مثل «مسؤول عن» بدلاً من أفعال القيادة والإنجاز (Google XYZ)")
        issues_en.append("Uses passive phrases ('responsible for') instead of action-impact verbs")
    else:
        score += 6

    # 6. Target role alignment
    role_clean = (target_role or "").strip()
    if role_clean:
        role_tokens = [t for t in re.split(r"\s+", role_clean.lower()) if len(t) >= 3]
        matched = sum(1 for t in role_tokens if t in low)
        if role_tokens and matched == len(role_tokens):
            score += 8
            wins_ar.append(f"تطابق جيد مع المسمى المستهدف «{role_clean}»")
            wins_en.append(f"Good keyword alignment with target role '{role_clean}'")
        else:
            issues_ar.append(f"الكلمات المفتاحية للمسمى المستهدف «{role_clean}» غير بارزة بما يكفي")
            issues_en.append(f"Target role keywords for '{role_clean}' are underrepresented")

    score = max(28, min(89, score))
    if score >= 75:
        grade_ar, grade_en = "جيدة — تحتاج صقلاً تنفيذياً للوصول إلى +95%", "Good — Needs Executive Polish for 95%+"
    elif score >= 55:
        grade_ar, grade_en = "متوسطة — معرضة للتصفية في الوظائف التنافسية", "Fair — At Risk in Competitive ATS Filters"
    else:
        grade_ar, grade_en = "ضعيفة — احتمال رفض آلي مرتفع (ATS)", "Needs Work — High Risk of ATS Rejection"

    if not issues_ar:
        issues_ar.append("يمكن رفع التوافق إلى +95% بإضافة كلمات مفتاحية مخصصة للوصف الوظيفي وبورتفوليو تفاعلي")
        issues_en.append("Reach 95%+ by tailoring keywords to the JD and attaching a live portfolio")

    return {
        "status": "success",
        "score": score,
        "word_count": word_count,
        "grade_ar": grade_ar,
        "grade_en": grade_en,
        "issues_ar": issues_ar[:3],
        "issues_en": issues_en[:3],
        "wins_ar": wins_ar[:2],
        "wins_en": wins_en[:2],
    }


@app.post("/api/contact")
def api_submit_contact(request: Request, payload: Dict[str, Any] = Body(...)):
    """Public & in-app Contact Us endpoint — stores inquiry in DB and notifies official email."""
    _check_rate_limit(request, "contact", max_req=10, window_sec=60)
    name = str(payload.get("name") or "").strip()
    email = str(payload.get("email") or "").strip()
    subject = str(payload.get("subject") or "").strip() or "استفسار عام"
    message = str(payload.get("message") or "").strip()

    if len(name) < 2 or "@" not in email or len(message) < 5:
        raise HTTPException(status_code=400, detail="يرجى إدخال الاسم والبريد الإلكتروني الصحيح ونص الرسالة.")

    saved = db.save_contact_message(name[:120], email[:160], subject[:200], message[:3000])
    _send_contact_email_async(name[:120], email[:160], subject[:200], message[:3000], saved["id"])
    return {"status": "success", "id": saved["id"], "message": "تم استلام رسالتك بنجاح وسيتواصل معك فريقنا قريباً."}


@app.get("/api/admin/contact-messages")
def api_admin_list_contact_messages(_admin: Dict[str, Any] = Depends(_require_admin)):
    """Admin only: list all incoming contact messages."""
    return {"messages": db.list_contact_messages(limit=100)}


@app.post("/api/admin/contact-messages/{msg_id}/status")
def api_admin_update_contact_status(
    msg_id: int,
    payload: Dict[str, Any] = Body(...),
    _admin: Dict[str, Any] = Depends(_require_admin),
):
    """Admin only: mark a contact inquiry as read/replied/new."""
    status = str(payload.get("status") or "read").strip()
    if status not in ("new", "read", "replied"):
        raise HTTPException(status_code=400, detail="Invalid status.")
    ok = db.update_contact_message_status(msg_id, status)
    if not ok:
        raise HTTPException(status_code=404, detail="Message not found.")
    return {"status": "success"}


@app.delete("/api/admin/contact-messages/{msg_id}")
def api_admin_delete_contact_message(msg_id: int, _admin: Dict[str, Any] = Depends(_require_admin)):
    """Admin only: delete a contact inquiry."""
    ok = db.delete_contact_message(msg_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Message not found.")
    return {"status": "success"}


if __name__ == "__main__":
    import uvicorn
    print("\n========================================================")
    print("   HirePath AI™ - Enterprise ATS & Career Platform v4.0")
    print("   Developed & Owned by Dr. Eng. Mahmoud Mohamed Mahmoud Al-Barram")
    print("   Localhost Web Server running at: http://localhost:8000")
    print("========================================================\n")
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
