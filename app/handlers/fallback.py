"""Boshqa handlerlar ushlamagan xabarlar va eskirgan tugmalar."""
from aiogram import Router
from aiogram.filters import StateFilter
from aiogram.types import CallbackQuery, Message

from app.config import Config
from app.keyboards import language_kb, main_kb
from app.texts import choose_language_text, t

router = Router(name="fallback")


@router.message(StateFilter(None))
async def unknown_message(message: Message, config: Config, lang: str, user_lang: str | None) -> None:
    if not user_lang:  # til hali tanlanmagan
        is_admin = message.from_user.id in config.admin_ids
        await message.answer(choose_language_text(is_admin), reply_markup=language_kb(is_admin))
        return
    await message.answer(t("use_menu", lang), reply_markup=main_kb(lang, message.from_user.id in config.admin_ids))


@router.message()
async def unexpected_in_state(message: Message, lang: str) -> None:
    await message.answer(t("in_state", lang))


@router.callback_query()
async def stale_button(call: CallbackQuery, lang: str) -> None:
    await call.answer(t("stale_button", lang), show_alert=True)
