"""
Multi-Gateway Prepaid Payment Engine for CVStudio AI™
Supports free-to-start payment providers (0 monthly fee):
  1. Paymob Accept (Egypt / MENA: Visa, Mastercard, Mobile Wallets, Meeza, Fawry)
  2. Stripe Checkout (Global: Cards, Apple Pay, Google Pay)
  3. Built-in Prepaid Sandbox (Zero-config instant activation & Supabase ledger)
"""

import os
import uuid
import httpx
from typing import Dict, Any, Optional

NEW_YEAR_PROMO_ACTIVE = False
NEW_YEAR_PROMO_DISCOUNT = 0.0

PRICING_CATALOG: Dict[str, Dict[str, Any]] = {
    "tailor": {
        "title_ar": "إنشاء سيرة ذاتية احترافية بالذكاء الاصطناعي",
        "title_en": "AI Professional ATS Resume Creation",
        "regular_amount_egp": 100.0,
        "amount_egp": 100.0,
        "type": "micro",
        "quotas": {"cv_quota": 1, "ats_quota": 0, "cl_quota": 0},
    },
    "ats": {
        "title_ar": "فحص ATS عميق + تقرير شامل",
        "title_en": "Deep ATS Audit & PDF Report",
        "regular_amount_egp": 45.0,
        "amount_egp": 45.0,
        "type": "micro",
        "quotas": {"cv_quota": 0, "ats_quota": 1, "cl_quota": 0},
    },
    "cover_letter": {
        "title_ar": "خطاب تقديم تنفيذي مخصص",
        "title_en": "Executive Tailored Cover Letter",
        "regular_amount_egp": 35.0,
        "amount_egp": 35.0,
        "type": "micro",
        "quotas": {"cv_quota": 0, "ats_quota": 0, "cl_quota": 1, "linkedin_quota": 0},
    },
    "linkedin": {
        "title_ar": "تحسين ملف LinkedIn الشامل (SEO + Headline + About + رسائل)",
        "title_en": "Full LinkedIn Profile Optimization & Audit",
        "regular_amount_egp": 100.0,
        "amount_egp": 100.0,
        "type": "micro",
        "quotas": {"cv_quota": 0, "ats_quota": 0, "cl_quota": 0, "linkedin_quota": 1},
    },
    "interview_prep": {
        "title_ar": "التجهيز الاحترافي للانترفيو لوظيفة محددة (ملفان PDF عربي وإنجليزي + محاكي)",
        "title_en": "Executive Job-Specific Interview Prep (AR + EN PDF + Live Simulator)",
        "regular_amount_egp": 75.0,
        "amount_egp": 75.0,
        "type": "micro",
        "quotas": {"cv_quota": 0, "ats_quota": 0, "cl_quota": 0, "linkedin_quota": 0, "jobs_quota": 0, "interview_quota": 1},
    },
    "bundle": {
        "title_ar": "الحزمة الكاملة للتقديم الوظيفي",
        "title_en": "All-in-One Job Application Pack",
        "regular_amount_egp": 125.0,
        "amount_egp": 125.0,
        "type": "micro",
        "quotas": {"cv_quota": 1, "ats_quota": 1, "cl_quota": 1, "linkedin_quota": 0},
    },
    "vip_bundle": {
        "title_ar": "باقة التقديم المهني الشاملة VIP (CV + ATS + خطاب + LinkedIn)",
        "title_en": "Executive Career VIP Pack (CV + ATS + Cover Letter + LinkedIn)",
        "regular_amount_egp": 200.0,
        "amount_egp": 200.0,
        "type": "micro",
        "quotas": {"cv_quota": 1, "ats_quota": 1, "cl_quota": 1, "linkedin_quota": 1, "jobs_quota": 0},
    },
    "jobs_pack": {
        "title_ar": "باقة 10 فرص عمل مخصصة بالذكاء الاصطناعي",
        "title_en": "10 AI-Matched Job Opportunities Pack",
        "regular_amount_egp": 45.0,
        "amount_egp": 45.0,
        "type": "micro",
        "quotas": {"cv_quota": 0, "ats_quota": 0, "cl_quota": 0, "linkedin_quota": 0, "jobs_quota": 10},
    },
    "egypt_jobs_pack": {
        "title_ar": "باقة البحث الفوري لوظائف مصر حسب التخصص والمدينة (5 مرات بحث / 25 وظيفة)",
        "title_en": "Egypt Live Jobs Search Pack (5 City Searches / 25 Real Jobs)",
        "regular_amount_egp": 25.0,
        "amount_egp": 25.0,
        "type": "micro",
        "quotas": {"cv_quota": 0, "ats_quota": 0, "cl_quota": 0, "linkedin_quota": 0, "jobs_quota": 5},
    },
    "portfolio": {
        "title_ar": "استوديو البورتفوليو الاحترافي (رابط حي + HTML + PDF)",
        "title_en": "AI Executive Portfolio Studio (Live Link + HTML + PDF)",
        "regular_amount_egp": 100.0,
        "amount_egp": 100.0,
        "type": "micro",
        "quotas": {"cv_quota": 0, "ats_quota": 0, "cl_quota": 0, "linkedin_quota": 0, "jobs_quota": 0, "interview_quota": 0, "portfolio_quota": 1},
    },
    "career_complete": {
        "title_ar": "باقة «فرصتك الكاملة™» — جميع خدمات المنصة + البورتفوليو + الانترفيو + 10 فرص عمل",
        "title_en": "CareerComplete™ — All Platform Services + AI Portfolio + Interview Prep + 10 AI Job Matches",
        "regular_amount_egp": 350.0,
        "amount_egp": 350.0,
        "type": "micro",
        "quotas": {"cv_quota": 1, "ats_quota": 1, "cl_quota": 1, "linkedin_quota": 1, "jobs_quota": 10, "interview_quota": 1, "portfolio_quota": 1},
    },
    "sub_starter": {
        "title_ar": "اشتراك الباقة التمهيدية Starter",
        "title_en": "Starter Monthly Plan",
        "regular_amount_egp": 360.0,
        "amount_egp": 360.0,
        "type": "subscription",
        "plan_name": "Starter",
        "role_id": "pro",
    },
    "sub_pro": {
        "title_ar": "اشتراك الباقة الاحترافية PRO",
        "title_en": "PRO Monthly Plan",
        "regular_amount_egp": 565.0,
        "amount_egp": 565.0,
        "type": "subscription",
        "plan_name": "PRO",
        "role_id": "pro",
    },
    "sub_ent": {
        "title_ar": "اشتراك باقة المؤسسات Enterprise",
        "title_en": "Enterprise Monthly Plan",
        "regular_amount_egp": 975.0,
        "amount_egp": 975.0,
        "type": "subscription",
        "plan_name": "Enterprise",
        "role_id": "enterprise",
    },
}


def get_gateway_status() -> Dict[str, Any]:
    paymob_key = (os.environ.get("PAYMOB_API_KEY") or "").strip()
    paymob_int = (os.environ.get("PAYMOB_INTEGRATION_ID") or "").strip()
    paymob_iframe = (os.environ.get("PAYMOB_IFRAME_ID") or "").strip()
    stripe_key = (os.environ.get("STRIPE_SECRET_KEY") or "").strip()

    if paymob_key and paymob_int and paymob_iframe:
        return {
            "provider": "paymob",
            "label_ar": "بوابة Paymob Accept مفعّلة (فيزا / محافظ / فوري)",
            "label_en": "Paymob Accept Connected (Cards / Wallets / Fawry)",
            "is_live": True,
        }
    if stripe_key:
        return {
            "provider": "stripe",
            "label_ar": "بوابة Stripe Checkout العالمية مفعّلة",
            "label_en": "Stripe Checkout Connected (Global Cards)",
            "is_live": True,
        }
    return {
        "provider": "sandbox",
        "label_ar": "بوابة الدفع المسبق الذكية (Paymob / Stripe Ready — وضع الاختبار المجاني)",
        "label_en": "Smart Prepaid Gateway (Paymob / Stripe Ready — Free Sandbox)",
        "is_live": False,
    }


def create_checkout_session(
    item_code: str,
    payment_method: str,
    user: Optional[Dict[str, Any]] = None,
    origin_url: str = "http://127.0.0.1:8000",
) -> Dict[str, Any]:
    if item_code not in PRICING_CATALOG:
        raise ValueError("Invalid pricing item code.")

    item = PRICING_CATALOG[item_code]
    amount_egp = float(item["amount_egp"])
    vat_egp = 0.0
    total_egp = round(amount_egp, 2)
    order_ref = f"ORD-{uuid.uuid4().hex[:8].upper()}"

    gw = get_gateway_status()
    provider = gw["provider"]
    checkout_url: Optional[str] = None

    if provider == "paymob":
        checkout_url = _create_paymob_checkout(total_egp, order_ref, item["title_en"], user)
    elif provider == "stripe":
        checkout_url = _create_stripe_checkout(total_egp, order_ref, item["title_en"], origin_url, user)

    return {
        "provider": provider,
        "is_live": gw["is_live"],
        "order_ref": order_ref,
        "item_code": item_code,
        "item_title_ar": item["title_ar"],
        "item_title_en": item["title_en"],
        "amount_egp": amount_egp,
        "vat_egp": vat_egp,
        "total_egp": total_egp,
        "payment_method": payment_method,
        "checkout_url": checkout_url,
    }


def _create_paymob_checkout(
    total_egp: float,
    order_ref: str,
    item_title: str,
    user: Optional[Dict[str, Any]] = None,
) -> str:
    api_key = os.environ["PAYMOB_API_KEY"].strip()
    integration_id = int(os.environ["PAYMOB_INTEGRATION_ID"].strip())
    iframe_id = os.environ["PAYMOB_IFRAME_ID"].strip()
    amount_cents = int(round(total_egp * 100))

    with httpx.Client(timeout=15.0) as client:
        auth_res = client.post("https://accept.paymob.com/api/auth/tokens", json={"api_key": api_key})
        auth_res.raise_for_status()
        auth_token = auth_res.json()["token"]

        order_res = client.post(
            "https://accept.paymob.com/api/ecommerce/orders",
            json={
                "auth_token": auth_token,
                "delivery_needed": "false",
                "amount_cents": str(amount_cents),
                "currency": "EGP",
                "merchant_order_id": order_ref,
                "items": [{"name": item_title, "amount_cents": str(amount_cents), "quantity": "1"}],
            },
        )
        order_res.raise_for_status()
        paymob_order_id = order_res.json()["id"]

        full_name = (user or {}).get("full_name", "CVStudio Customer")
        parts = full_name.split(" ", 1)
        billing_data = {
            "apartment": "NA",
            "email": (user or {}).get("email", "customer@cvstudio.ai"),
            "floor": "NA",
            "first_name": parts[0] or "CVStudio",
            "street": "NA",
            "building": "NA",
            "phone_number": (user or {}).get("phone") or "+201000000000",
            "shipping_method": "NA",
            "postal_code": "NA",
            "city": "Cairo",
            "country": "EG",
            "last_name": parts[1] if len(parts) > 1 else "User",
            "state": "Cairo",
        }

        key_res = client.post(
            "https://accept.paymob.com/api/acceptance/payment_keys",
            json={
                "auth_token": auth_token,
                "amount_cents": str(amount_cents),
                "expiration": 3600,
                "order_id": paymob_order_id,
                "billing_data": billing_data,
                "currency": "EGP",
                "integration_id": integration_id,
            },
        )
        key_res.raise_for_status()
        payment_token = key_res.json()["token"]

    return f"https://accept.paymob.com/api/acceptance/iframes/{iframe_id}?payment_token={payment_token}"


def _create_stripe_checkout(
    total_egp: float,
    order_ref: str,
    item_title: str,
    origin_url: str,
    user: Optional[Dict[str, Any]] = None,
) -> str:
    secret_key = os.environ["STRIPE_SECRET_KEY"].strip()
    amount_piastres = int(round(total_egp * 100))

    with httpx.Client(timeout=15.0) as client:
        res = client.post(
            "https://api.stripe.com/v1/checkout/sessions",
            auth=(secret_key, ""),
            data={
                "mode": "payment",
                "success_url": f"{origin_url}/?payment_success={order_ref}",
                "cancel_url": f"{origin_url}/?payment_cancelled=1",
                "client_reference_id": order_ref,
                "customer_email": (user or {}).get("email") or None,
                "line_items[0][price_data][currency]": "egp",
                "line_items[0][price_data][product_data][name]": item_title,
                "line_items[0][price_data][unit_amount]": str(amount_piastres),
                "line_items[0][quantity]": "1",
            },
        )
        res.raise_for_status()
        return res.json()["url"]
