"""Kafe Telegram boti — ishga tushirish fayli.

    python bot.py
"""
import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramUnauthorizedError
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from app.config import ConfigError, load_config, storage_is_temporary
from app.db import Database
from app.handlers import setup_routers

COMMANDS = [
    BotCommand(command="start", description="Bosh menyu"),
    BotCommand(command="menu", description="🍽 Menyu"),
    BotCommand(command="cart", description="🛒 Savat"),
    BotCommand(command="orders", description="📦 Buyurtmalarim"),
    BotCommand(command="help", description="Yordam"),
]


def fatal(message: str) -> None:
    """Tushunarli xato xabarini chiqarib, botni to'xtatadi."""
    print(f"❌ {message}", file=sys.stderr, flush=True)
    raise SystemExit(1)


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s: %(message)s",
        stream=sys.stdout,  # oddiy xabarlar Railway'da qizil bo'lib chiqmasin
    )
    try:
        config = load_config()
    except ConfigError as exc:
        fatal(f"SOZLAMALARDA XATO: {exc}")

    db = Database(config.db_path)
    await db.connect()
    if config.seed_demo_menu and await db.seed_demo_menu():
        logging.info("Namuna menyu bazaga qo'shildi")

    bot = Bot(config.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(storage=MemoryStorage(), db=db, config=config)
    dp.include_router(setup_routers())

    if storage_is_temporary():
        logging.warning(
            "Railway'da Volume ulanmagan! Menyu va buyurtmalar har qayta ishga tushganda o'chib ketadi. "
            "Loyihaga Volume qo'shing (Mount path: /data)."
        )
    if not config.admin_ids:
        logging.warning("ADMIN_IDS ko'rsatilmagan — admin panel hech kimga ochilmaydi")

    try:
        await bot.set_my_commands(COMMANDS)
        await bot.delete_webhook()
        me = await bot.get_me()
        logging.info("Bot ishga tushdi: @%s", me.username)
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except TelegramUnauthorizedError:
        fatal("BOT_TOKEN noto'g'ri: Telegram bu tokenni tanimadi. BotFather'dan tokenni qayta nusxalang.")
    finally:
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
