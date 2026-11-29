"""To'lov usullari: Kaspi/Halyk o'tkazma, Kaspi QR, Kaspi masofaviy to'lov (удалёнка), olganda to'lash.

Raqamlar, ismlar va QR rasmni admin "💳 To'lov sozlamalari" bo'limida o'zgartiradi (bazada saqlanadi).
Baza bo'sh bo'lsa, Railway Variables'dagi KASPI_PHONE, KASPI_NAME, HALYK_PHONE, HALYK_NAME,
PAYMENT_REMOTE (1/0), PAYMENT_ON_RECEIPT (1/0) qiymatlari ishlatiladi.

Oldindan to'lanadigan buyurtmalar "to'lov kutilmoqda" holatida turadi va admin
"✅ To'lov olindi — tayyorlash" ni bosgandan keyingina tayyorlanadi.
"""
from __future__ import annotations

import os
from typing import Any, Mapping

from app.country import COUNTRY
from app.texts import t, variants
from app.utils import escape, fmt_price

KASPI, KASPI_QR, HALYK, REMOTE, ON_RECEIPT = "kaspi", "kaspi_qr", "halyk", "remote", "cash"
METHODS = (KASPI, KASPI_QR, HALYK, REMOTE, ON_RECEIPT)
PREPAID = {KASPI, KASPI_QR, HALYK, REMOTE}  # tayyorlashdan oldin to'lanadi
NEEDS_RECEIPT = {KASPI, KASPI_QR, HALYK}  # mijoz chek yuboradi

TITLE_KEYS = {
    KASPI: "pay_kaspi",
    KASPI_QR: "pay_kaspi_qr",
    HALYK: "pay_halyk",
    REMOTE: "pay_remote",
    ON_RECEIPT: "pay_on_receipt",
    "card": "btn_card",  # eski buyurtmalar uchun
}

# sozlama kaliti -> (Railway Variables nomi, standart qiymat)
SETTING_DEFAULTS = {
    "kaspi_phone": ("KASPI_PHONE", ""),
    "kaspi_name": ("KASPI_NAME", ""),
    "halyk_phone": ("HALYK_PHONE", ""),
    "halyk_name": ("HALYK_NAME", ""),
    "kaspi_qr": (None, ""),
    # Qozog'istonda standart — faqat oldindan to'lov (Kaspi), O'zbekistonda — olganda to'lash
    "remote_enabled": ("PAYMENT_REMOTE", "1" if COUNTRY.code == "KZ" else "0"),
    "on_receipt_enabled": ("PAYMENT_ON_RECEIPT", "0" if COUNTRY.code == "KZ" else "1"),
}


def payment_title(method: str, lang: str) -> str:
    return t(TITLE_KEYS.get(method, "pay_on_receipt"), lang)


def method_from_text(text: str | None) -> str | None:
    for method in METHODS:
        if text in variants(TITLE_KEYS[method]):
            return method
    return None


async def load_settings(db: Any) -> dict[str, str]:
    stored = await db.get_settings()
    settings = {}
    for key, (env_name, default) in SETTING_DEFAULTS.items():
        if key in stored:
            settings[key] = stored[key] or ""
        else:
            settings[key] = (os.getenv(env_name, default) if env_name else default).strip()
    return settings


def enabled_methods(settings: Mapping[str, str]) -> list[str]:
    methods = []
    if settings["kaspi_phone"]:
        methods.append(KASPI)
    if settings["kaspi_qr"]:
        methods.append(KASPI_QR)
    if settings["halyk_phone"]:
        methods.append(HALYK)
    if settings["remote_enabled"] == "1":
        methods.append(REMOTE)
    if settings["on_receipt_enabled"] == "1":
        methods.append(ON_RECEIPT)
    return methods or [ON_RECEIPT]  # hech narsa sozlanmagan bo'lsa ham bot ishlayversin


def payment_instructions(order: Mapping[str, Any], settings: Mapping[str, str], lang: str) -> tuple[str, str | None]:
    """Mijozga to'lov ko'rsatmasi: (matn, QR rasm file_id yoki None)."""
    method = order["payment"]
    total = fmt_price(order["items_total"] + order["delivery_price"])
    lines = [t("pay_title", lang, id=order["id"], total=total), ""]
    photo = None
    title = payment_title(method, lang)
    if method in (KASPI, HALYK):
        lines.append(
            t(
                "pay_transfer",
                lang,
                method=title,
                phone=escape(settings[f"{method}_phone"]),
                name=escape(settings[f"{method}_name"] or "—"),
            )
        )
    elif method == KASPI_QR:
        lines.append(t("pay_qr", lang, method=title))
        photo = settings["kaspi_qr"] or None
    elif method == REMOTE:
        lines.append(t("pay_remote_info", lang, phone=escape(order.get("payment_phone") or order["phone"])))
    if method in NEEDS_RECEIPT:
        lines += ["", t("pay_send_receipt", lang)]
    lines += ["", t("pay_cooking_after", lang)]
    return "\n".join(lines), photo
