"""Boshqa handlerlar ushlamagan xabarlar va eskirgan tugmalar."""
from aiogram import Router
from aiogram.filters import StateFilter
from aiogram.types import CallbackQuery, Message

from app.config import Config
from app.keyboards import main_kb

router = Router(name="fallback")


@router.message(StateFilter(None))
async def unknown_message(message: Message, config: Config) -> None:
    await message.answer(
        "Kerakli bo'limni quyidagi menyudan tanlang 👇",
        reply_markup=main_kb(message.from_user.id in config.admin_ids),
    )


@router.message()
async def unexpected_in_state(message: Message) -> None:
    await message.answer("Iltimos, so'ralgan ma'lumotni yuboring yoki «❌ Bekor qilish» tugmasini bosing.")


@router.callback_query()
async def stale_button(call: CallbackQuery) -> None:
    await call.answer("Bu tugma eskirgan. /start ni bosing.", show_alert=True)
