"""To'lov usullari.

- 🔴 Kaspi o'tkazma, 🟢 Halyk (Народный) o'tkazma, 🔴 Kaspi QR — mijoz o'tkazadi va chek yuboradi
- 📲 Masofaviy to'lov (udalyonka) — Kaspi yoki Halyk: mijoz raqamini yuboradi, admin shu raqamga
  hisob (счёт) jo'natib "📤 Hisob yuborildi" ni bosadi, mijoz to'lab chek yuboradi
- 💵 Naqd pul — admin umuman yoqib/o'chirib qo'yadi va har bir buyurtma uchun "qabul qilamiz /
  qabul qilmaymiz" deb qaror qiladi

Oldindan to'lanadigan buyurtmalar "to'lov kutilmoqda" holatida turadi va admin
"✅ To'lov olindi — tayyorlash" ni bosgandan keyingina tayyorlanadi.

Raqamlar, ismlar, QR va kalitlarni admin "💳 To'lov sozlamalari" bo'limida o'zgartiradi (bazada).
Baza bo'sh bo'lsa, Railway Variables'dagi KASPI_PHONE, KASPI_NAME, HALYK_PHONE, HALYK_NAME,
PAYMENT_REMOTE (1/0) va PAYMENT_ON_RECEIPT (1/0) ishlatiladi.
"""
from __future__ import annotations

import os
from typing import Any, Mapping

from app.country import COUNTRY
from app.texts import t, variants
from app.utils import escape, fmt_price

KASPI, KASPI_QR, HALYK = "kaspi", "kaspi_qr", "halyk"
REMOTE_KASPI, REMOTE_HALYK = "remote_kaspi", "remote_halyk"
LEGACY_REMOTE = "remote"  # eski buyurtmalar (faqat Kaspi udalyonka bo'lgan paytdagi)
ON_RECEIPT = "cash"
METHODS = (KASPI, KASPI_QR, HALYK, REMOTE_KASPI, REMOTE_HALYK, ON_RECEIPT)
REMOTE_METHODS = {REMOTE_KASPI, REMOTE_HALYK, LEGACY_REMOTE}
PREPAID = {KASPI, KASPI_QR, HALYK} | REMOTE_METHODS  # tayyorlashdan oldin to'lanadi
NEEDS_RECEIPT = {KASPI, KASPI_QR, HALYK}  # buyurtmadan keyin darhol chek so'raladi
ONLINE = (KASPI, KASPI_QR, HALYK, REMOTE_KASPI, REMOTE_HALYK)

BANK_OF = {REMOTE_KASPI: "kaspi", REMOTE_HALYK: "halyk", LEGACY_REMOTE: "kaspi"}
REMOTE_OF_BANK = {"kaspi": REMOTE_KASPI, "halyk": REMOTE_HALYK}

TITLE_KEYS = {
    KASPI: "pay_kaspi",
    KASPI_QR: "pay_kaspi_qr",
    HALYK: "pay_halyk",
    REMOTE_KASPI: "pay_remote_kaspi",
    REMOTE_HALYK: "pay_remote_halyk",
    LEGACY_REMOTE: "pay_remote_kaspi",
    ON_RECEIPT: "pay_on_receipt",
    "card": "btn_card",  # saytdan / eski buyurtmalar uchun
}

_KZ = COUNTRY.code == "KZ"
# sozlama kaliti -> (Railway Variables nomi, standart qiymat)
SETTING_DEFAULTS = {
    "kaspi_phone": ("KASPI_PHONE", ""),
    "kaspi_name": ("KASPI_NAME", ""),
    "halyk_phone": ("HALYK_PHONE", ""),
    "halyk_name": ("HALYK_NAME", ""),
    "kaspi_qr": (None, ""),
    "remote_kaspi_enabled": ("PAYMENT_REMOTE", "1" if _KZ else "0"),
    "remote_halyk_enabled": ("PAYMENT_REMOTE", "1" if _KZ else "0"),
    "on_receipt_enabled": ("PAYMENT_ON_RECEIPT", "1"),
}


def payment_title(method: str, lang: str) -> str:
    return t(TITLE_KEYS.get(method, "pay_on_receipt"), lang)


def bank_title(method_or_bank: str, lang: str) -> str:
    bank = BANK_OF.get(method_or_bank, method_or_bank)
    return t(f"bank_{bank}", lang)


async def load_settings(db: Any) -> dict[str, str]:
    stored = await db.get_settings()
    settings = {}
    for key, (env_name, default) in SETTING_DEFAULTS.items():
        if key in stored:
            settings[key] = stored[key] or ""
        else:
            settings[key] = (os.getenv(env_name, default) if env_name else default).strip()
    return settings


def enabled_methods(settings: Mapping[str, str], online_only: bool = False) -> list[str]:
    methods = []
    if settings["kaspi_phone"]:
        methods.append(KASPI)
    if settings["kaspi_qr"]:
        methods.append(KASPI_QR)
    if settings["halyk_phone"]:
        methods.append(HALYK)
    if settings["remote_kaspi_enabled"] == "1":
        methods.append(REMOTE_KASPI)
    if settings["remote_halyk_enabled"] == "1":
        methods.append(REMOTE_HALYK)
    if settings["on_receipt_enabled"] == "1" and not online_only:
        methods.append(ON_RECEIPT)
    if not methods and not online_only:
        methods = [ON_RECEIPT]  # hech narsa sozlanmagan bo'lsa ham bot ishlayversin
    return methods


def payment_buttons(methods: list[str]) -> list[str]:
    """To'lov qadamidagi tugmalar (matn kalitlari): udalyonkalar bitta "📲 Masofaviy to'lov" tugmasiga yig'iladi."""
    keys = [TITLE_KEYS[m] for m in methods if m not in REMOTE_METHODS]
    if any(m in REMOTE_METHODS for m in methods):
        keys.insert(len([m for m in methods if m in (KASPI, KASPI_QR, HALYK)]), "pay_remote")
    return keys


def method_from_text(text: str | None) -> str | None:
    for method in (KASPI, KASPI_QR, HALYK, ON_RECEIPT):
        if text in variants(TITLE_KEYS[method]):
            return method
    return None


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
    elif method in REMOTE_METHODS:
        phone = escape(order.get("payment_phone") or order["phone"])
        lines.append(t("pay_remote_info", lang, bank=bank_title(method, lang), phone=phone))
    if method in NEEDS_RECEIPT:
        lines += ["", t("pay_send_receipt", lang)]
    lines += ["", t("pay_cooking_after", lang)]
    return "\n".join(lines), photo
