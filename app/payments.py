"""To'lov usullari.

- 💸 Perevod — mijoz kafening Kaspi yoki Halyk raqamiga pul o'tkazadi va chek yuboradi.
  Admin kiritgan raqamlarning hammasi ko'rsatiladi, mijoz bank tanlamaydi.
- 📲 Masofaviy to'lov (udalyonka) — mijoz bankni (Kaspi yoki Halyk) tanlaydi va raqamini yuboradi,
  admin shu bankdan hisob (счёт) jo'natib "📤 Hisob yuborildi" ni bosadi, mijoz to'lab chek yuboradi.
- 💵 Naqd pul — admin umuman yoqib/o'chirib qo'yadi va har bir buyurtma uchun "qabul qilamiz /
  qabul qilmaymiz" deb qaror qiladi.

Oldindan to'lanadigan buyurtmalar "to'lov kutilmoqda" holatida turadi va admin
"✅ To'lov olindi — tayyorlash" ni bosgandan keyingina tayyorlanadi.

Raqamlar, ismlar va kalitlarni admin "💳 To'lov sozlamalari" bo'limida o'zgartiradi (bazada).
Baza bo'sh bo'lsa, Railway Variables'dagi KASPI_PHONE, KASPI_NAME, HALYK_PHONE, HALYK_NAME,
PAYMENT_REMOTE (1/0) va PAYMENT_ON_RECEIPT (1/0) ishlatiladi.

Udalyonka tugmasi bitta ("📲 Удалённая оплата"), lekin buyurtmada bank bilan saqlanadi:
remote_kaspi yoki remote_halyk. Eski buyurtmalardagi usullar (Kaspi/Halyk o'tkazma, Kaspi QR)
ham to'g'ri ko'rsatiladi va to'lanadi, lekin yangi buyurtmada ular tanlanmaydi.
"""
from __future__ import annotations

import os
from typing import Any, Mapping

from app.country import COUNTRY
from app.texts import t, variants
from app.utils import escape, fmt_price

TRANSFER, REMOTE, ON_RECEIPT = "transfer", "remote", "cash"
METHODS = (TRANSFER, REMOTE, ON_RECEIPT)  # yangi buyurtmada tanlanadigan usullar
# Eski buyurtmalardagi usullar (faqat ko'rsatish va to'lovni yakunlash uchun)
KASPI, KASPI_QR, HALYK = "kaspi", "kaspi_qr", "halyk"
REMOTE_KASPI, REMOTE_HALYK = "remote_kaspi", "remote_halyk"

REMOTE_METHODS = {REMOTE, REMOTE_KASPI, REMOTE_HALYK}
REMOTE_BANK_METHODS = (REMOTE_KASPI, REMOTE_HALYK)  # udalyonka bank bilan: shular saqlanadi
TRANSFER_METHODS = {TRANSFER, KASPI, KASPI_QR, HALYK}
PREPAID = TRANSFER_METHODS | REMOTE_METHODS  # tayyorlashdan oldin to'lanadi
NEEDS_RECEIPT = TRANSFER_METHODS  # buyurtmadan keyin darhol chek so'raladi

BANKS = ("kaspi", "halyk")
BANK_OF = {KASPI: "kaspi", KASPI_QR: "kaspi", HALYK: "halyk", REMOTE_KASPI: "kaspi", REMOTE_HALYK: "halyk"}
REMOTE_OF_BANK = {"kaspi": REMOTE_KASPI, "halyk": REMOTE_HALYK}

TITLE_KEYS = {
    TRANSFER: "pay_transfer_m",
    REMOTE: "pay_remote",
    ON_RECEIPT: "pay_on_receipt",
    KASPI: "pay_kaspi",
    KASPI_QR: "pay_kaspi_qr",
    HALYK: "pay_halyk",
    REMOTE_KASPI: "pay_remote_kaspi",
    REMOTE_HALYK: "pay_remote_halyk",
    "card": "btn_card",  # eski sayt buyurtmalari uchun
}

_KZ = COUNTRY.code == "KZ"
# sozlama kaliti -> (Railway Variables nomi, standart qiymat)
SETTING_DEFAULTS = {
    "kaspi_phone": ("KASPI_PHONE", ""),
    "kaspi_name": ("KASPI_NAME", ""),
    "halyk_phone": ("HALYK_PHONE", ""),
    "halyk_name": ("HALYK_NAME", ""),
    "kaspi_qr": (None, ""),  # faqat eski "Kaspi QR" buyurtmalari uchun
    "remote_enabled": ("PAYMENT_REMOTE", "1" if _KZ else "0"),
    "on_receipt_enabled": ("PAYMENT_ON_RECEIPT", "1"),
}
OLD_REMOTE_KEYS = ("remote_kaspi_enabled", "remote_halyk_enabled")


def payment_title(method: str, lang: str) -> str:
    return t(TITLE_KEYS.get(method, "pay_on_receipt"), lang)


def bank_title(method_or_bank: str, lang: str) -> str:
    """Bank nomi; yangi udalyonka va perevodda bank oldindan ma'lum emas — "Kaspi / Halyk"."""
    bank = BANK_OF.get(method_or_bank, method_or_bank)
    return t(f"bank_{bank}" if bank in BANKS else "bank_any", lang)


def transfer_accounts(settings: Mapping[str, str], method: str = TRANSFER) -> list[tuple[str, str, str]]:
    """Perevod uchun kafe hisoblari: [(bank, telefon, qabul qiluvchi), ...]."""
    banks = (BANK_OF[method],) if method in BANK_OF and method in TRANSFER_METHODS else BANKS
    return [(bank, settings[f"{bank}_phone"], settings[f"{bank}_name"]) for bank in banks if settings[f"{bank}_phone"]]


async def load_settings(db: Any) -> dict[str, str]:
    stored = await db.get_settings()
    settings = {}
    for key, (env_name, default) in SETTING_DEFAULTS.items():
        if key in stored:
            settings[key] = stored[key] or ""
        else:
            settings[key] = (os.getenv(env_name, default) if env_name else default).strip()
    if "remote_enabled" not in stored and any(key in stored for key in OLD_REMOTE_KEYS):
        # eski sozlama: Kaspi va Halyk udalyonkasi alohida yoqilardi — bittasi yoniq bo'lsa, yoniq
        settings["remote_enabled"] = "1" if any(stored.get(key) == "1" for key in OLD_REMOTE_KEYS) else "0"
    return settings


def enabled_methods(settings: Mapping[str, str], online_only: bool = False) -> list[str]:
    methods = []
    if transfer_accounts(settings):
        methods.append(TRANSFER)
    if settings["remote_enabled"] == "1":
        methods.append(REMOTE)
    if settings["on_receipt_enabled"] == "1" and not online_only:
        methods.append(ON_RECEIPT)
    if not methods and not online_only:
        methods = [ON_RECEIPT]  # hech narsa sozlanmagan bo'lsa ham bot ishlayversin
    return methods


def is_allowed(method: str, methods: list[str]) -> bool:
    """Usul hozir ruxsat etilganmi: udalyonkaning Kaspi/Halyk turi "udalyonka" yoqilgan bo'lsa ruxsat."""
    return method in methods or (method in REMOTE_BANK_METHODS and REMOTE in methods)


def expand_remote(methods: list[str]) -> list[str]:
    """Inline tanlov uchun: "udalyonka" o'rniga "Kaspi udalyonka" va "Halyk udalyonka"."""
    expanded = []
    for method in methods:
        expanded += list(REMOTE_BANK_METHODS) if method == REMOTE else [method]
    return expanded


def payment_buttons(methods: list[str]) -> list[str]:
    """To'lov qadamidagi tugmalar (matn kalitlari)."""
    return [TITLE_KEYS[m] for m in methods]


def method_from_text(text: str | None) -> str | None:
    for method in METHODS:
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
    if method in TRANSFER_METHODS and method != KASPI_QR:
        accounts = [
            t("pay_transfer", lang, method=bank_title(bank, lang), phone=escape(phone), name=escape(name or "—"))
            for bank, phone, name in transfer_accounts(settings, method)
        ]
        lines.append("\n\n".join(accounts) or t("pay_no_account", lang))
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
