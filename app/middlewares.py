"""Har bir xabar/tugma bosilishida foydalanuvchi tilini aniqlaydi."""
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User

from app.db import Database
from app.texts import DEFAULT_LANG


class LanguageMiddleware(BaseMiddleware):
    """Handlerlarga `lang` (doim bor) va `user_lang` (foydalanuvchi o'zi tanlagan, bo'lmasa None) beradi."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user: User | None = data.get("event_from_user")
        db: Database = data["db"]
        user_lang = await db.get_user_lang(user.id) if user else None
        data["user_lang"] = user_lang
        data["lang"] = user_lang or DEFAULT_LANG
        return await handler(event, data)
