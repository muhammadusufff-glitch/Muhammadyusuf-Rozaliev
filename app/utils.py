"""Yordamchi funksiyalar."""
from __future__ import annotations

import html
import re
from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from app.config import Config
from app.country import COUNTRY
from app.texts import t


def escape(text: str) -> str:
    """Foydalanuvchi matnini HTML uchun xavfsiz qiladi (apostroflarga tegmaydi)."""
    return html.escape(text, quote=False)


def fmt_price(amount: int) -> str:
    """45000 -> "45 000 so'm" (Qozog'istonda: "2 500 ₸")"""
    return f"{amount:,}".replace(",", " ") + " " + COUNTRY.currency


def now_local(config: Config) -> datetime:
    return datetime.now(ZoneInfo(config.timezone))


def now_str(config: Config) -> str:
    return now_local(config).strftime("%Y-%m-%d %H:%M:%S")


def work_hours_text(config: Config, lang: str) -> str:
    if config.always_open:
        return t("hours_always", lang)
    close = f"{config.close_time:%H:%M}"
    if close == "00:00":  # yarim tun — odamlarga "24:00" tushunarliroq
        close = "24:00"
    return t("hours", lang, open=f"{config.open_time:%H:%M}", close=close)


def is_open_now(config: Config, now: datetime | None = None) -> bool:
    if config.always_open:
        return True
    current = (now or now_local(config)).time().replace(tzinfo=None)
    opens, closes = config.open_time, config.close_time
    if opens < closes:
        return opens <= current < closes
    # Tungi ish vaqti, masalan 18:00 – 03:00
    return current >= opens or current < closes


def normalize_phone(raw: str) -> str | None:
    """Foydalanuvchi yozgan raqamni xalqaro ko'rinishga keltiradi.

    O'zbekiston: 90 123 45 67 / 998901234567 -> +998901234567
    Qozog'iston: 8 701 123 45 67 / 701 123 45 67 -> +77011234567
    """
    raw = raw.strip()
    digits = re.sub(r"\D", "", raw)
    code, local = COUNTRY.phone_code, COUNTRY.phone_local_digits
    if raw.startswith("+") and 10 <= len(digits) <= 15:  # xalqaro formatda yozilgan
        return "+" + digits
    if len(digits) == local:
        return "+" + code + digits
    if len(digits) == len(code) + local and digits.startswith(code):
        return "+" + digits
    trunk = COUNTRY.phone_trunk_prefix
    if trunk and len(digits) == len(trunk) + local and digits.startswith(trunk):
        return "+" + code + digits[len(trunk):]
    return None


def parse_price(raw: str) -> int | None:
    """ "35 000 so'm" -> 35000, "2500₸" -> 2500"""
    digits = re.sub(r"\D", "", raw)
    if not digits:
        return None
    value = int(digits)
    return value if 0 < value <= 100_000_000 else None


def user_link(user_id: int, name: str) -> str:
    return f'<a href="tg://user?id={user_id}">{escape(name or "Mijoz")}</a>'


def short(text: str, limit: int = 24) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


async def show(
    call: CallbackQuery,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
    photo: str | None = None,
) -> None:
    """Inline tugma bosilganda xabarni yangilaydi.

    Matnli xabarni rasmga (yoki aksincha) tahrirlab bo'lmaydi, shuning uchun
    bunday holatda eski xabar o'chirilib, yangisi yuboriladi.
    """
    message = call.message
    if not isinstance(message, Message):  # juda eski xabar
        await call.bot.send_message(call.from_user.id, text, reply_markup=reply_markup)
        return

    if photo:
        try:
            await message.answer_photo(photo, caption=text, reply_markup=reply_markup)
        except TelegramBadRequest:
            await message.answer(text, reply_markup=reply_markup)
        await _safe_delete(message)
        return

    if message.photo:
        await message.answer(text, reply_markup=reply_markup)
        await _safe_delete(message)
        return

    try:
        await message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc):
            await message.answer(text, reply_markup=reply_markup)


async def safe_edit_text(
    call: CallbackQuery, text: str, reply_markup: InlineKeyboardMarkup | None = None
) -> None:
    if isinstance(call.message, Message):
        try:
            await call.message.edit_text(text, reply_markup=reply_markup)
        except TelegramBadRequest:
            pass


async def safe_edit_markup(call: CallbackQuery, reply_markup: InlineKeyboardMarkup | None) -> None:
    if isinstance(call.message, Message):
        try:
            await call.message.edit_reply_markup(reply_markup=reply_markup)
        except TelegramBadRequest:
            pass


async def _safe_delete(message: Message) -> None:
    try:
        await message.delete()
    except TelegramBadRequest:
        pass
