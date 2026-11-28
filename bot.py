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
from app.handlers import setup
from app.texts import DEFAULT_LANG

# Telegram'dagi "Menu" tugmasi ro'yxati, foydalanuvchi ilovasi tiliga qarab
COMMANDS = {
    "uz": [
        ("start", "Bosh menyu"),
        ("menu", "🍽 Menyu"),
        ("cart", "🛒 Savat"),
        ("orders", "📦 Buyurtmalarim"),
        ("lang", "🌐 Til"),
        ("help", "Yordam"),
    ],
    "ru": [
        ("start", "Главное меню"),
        ("menu", "🍽 Меню"),
        ("cart", "🛒 Корзина"),
        ("orders", "📦 Мои заказы"),
        ("lang", "🌐 Язык"),
        ("help", "Помощь"),
    ],
    "kk": [
        ("start", "Басты мәзір"),
        ("menu", "🍽 Мәзір"),
        ("cart", "🛒 Себет"),
        ("orders", "📦 Тапсырыстарым"),
        ("lang", "🌐 Тіл"),
        ("help", "Көмек"),
    ],
}


async def set_commands(bot: Bot) -> None:
    def build(lang: str) -> list[BotCommand]:
        return [BotCommand(command=c, description=d) for c, d in COMMANDS[lang]]

    for lang in COMMANDS:  # Telegram ilovasi shu tilda bo'lganlar uchun
        await bot.set_my_commands(build(lang), language_code=lang)
    await bot.set_my_commands(build(DEFAULT_LANG))  # qolgan barcha foydalanuvchilar uchun


def fatal(message: str) -> None:
    """Tushunarli xato xabarini chiqarib, botni to'xtatadi."""
    print(f"❌ {message}", file=sys.stderr, flush=True)
    raise SystemExit(1)


async def main() -> None:
    # Oddiy xabarlar — stdout (Railway'da oq), ogohlantirish va xatolar — stderr (qizil)
    normal = logging.StreamHandler(sys.stdout)
    normal.addFilter(lambda record: record.levelno < logging.WARNING)
    problems = logging.StreamHandler(sys.stderr)
    problems.setLevel(logging.WARNING)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s: %(message)s",
        handlers=[normal, problems],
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
    setup(dp)

    if storage_is_temporary():
        logging.warning(
            "Railway'da Volume ulanmagan! Menyu va buyurtmalar har qayta ishga tushganda o'chib ketadi. "
            "Loyihaga Volume qo'shing (Mount path: /data)."
        )
    if not config.admin_ids:
        logging.warning("ADMIN_IDS ko'rsatilmagan — admin panel hech kimga ochilmaydi")

    try:
        await set_commands(bot)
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
