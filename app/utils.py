"""Yordamchi funksiyalar."""
from __future__ import annotations

import html
import re
from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from app.config import Config


def escape(text: str) -> str:
    """Foydalanuvchi matnini HTML uchun xavfsiz qiladi (apostroflarga tegmaydi)."""
    return html.escape(text, quote=False)


def fmt_price(amount: int) -> str:
    """45000 -> "45 000 so'm" """
    return f"{amount:,}".replace(",", " ") + " so'm"


def now_local(config: Config) -> datetime:
    return datetime.now(ZoneInfo(config.timezone))


def now_str(config: Config) -> str:
    return now_local(config).strftime("%Y-%m-%d %H:%M:%S")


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
    """Foydalanuvchi yozgan raqamni +998XXXXXXXXX ko'rinishiga keltiradi."""
    raw = raw.strip()
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 9:  # 901234567
        return "+998" + digits
    if len(digits) == 12 and digits.startswith("998"):
        return "+" + digits
    if raw.startswith("+") and 10 <= len(digits) <= 15:  # chet el raqami
        return "+" + digits
    return None


def parse_price(raw: str) -> int | None:
    digits = re.sub(r"[\s'`,._]", "", raw.lower().replace("so'm", "").replace("som", ""))
    if not digits.isdigit():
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
