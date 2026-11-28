"""Istalgan chatda ishlaydigan buyruqlar (guruhda ham)."""
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router(name="common")


@router.message(Command("chatid", "id"))
async def chat_id(message: Message) -> None:
    """Buyurtmalar guruhining ID raqamini bilish uchun (.env dagi ORDERS_CHAT_ID)."""
    text = f"Chat ID: <code>{message.chat.id}</code>"
    if message.from_user:
        text += f"\nSizning ID: <code>{message.from_user.id}</code>"
    await message.answer(text)
