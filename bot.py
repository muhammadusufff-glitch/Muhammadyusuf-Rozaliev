"""Kafe Telegram boti va sayti — ishga tushirish fayli.

python bot.py
"""

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError, TelegramUnauthorizedError
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from app.config import Config, ConfigError, load_config, storage_is_temporary
from app.db import Database
from app.handlers import setup
from app.texts import DEFAULT_LANG, LANG_CODES, t
from app.utils import work_hours_text
from app.web import start_web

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


async def set_profile(bot: Bot, config: Config) -> None:
    """Bot profilidagi qisqa tavsif va "Bu bot nima qila oladi?" matnini har tilda o'rnatadi."""
    for lang in LANG_CODES:
        values = {
            "cafe": config.cafe_name,
            "address": config.cafe_address,
            "phone": config.cafe_phone,
            "hours": work_hours_text(config, lang),
            "site": f"\n🌐 {config.site_url}" if config.site_url else "",
        }
        short = t("profile_short", lang, **values)[:120]
        description = t("profile_description", lang, **values)[:512]
        try:
            await bot.set_my_short_description(short, language_code=lang)
            await bot.set_my_description(description, language_code=lang)
            if lang == DEFAULT_LANG:  # boshqa tildagi Telegram foydalanuvchilari uchun
                await bot.set_my_short_description(short)
                await bot.set_my_description(description)
        except TelegramAPIError as exc:
            logging.warning("Bot profil matnini o'rnatib bo'lmadi (%s): %s", lang, exc)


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

    site = None
    try:
        await set_commands(bot)
        await set_profile(bot, config)
        await bot.delete_webhook()
        me = await bot.get_me()
        logging.info("Bot ishga tushdi: @%s", me.username)
        site = await start_web(db, config, bot, me.username)  # kafe sayti (web/ papkasi)
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except TelegramUnauthorizedError:
        fatal("BOT_TOKEN noto'g'ri: Telegram bu tokenni tanimadi. BotFather'dan tokenni qayta nusxalang.")
    finally:
        if site is not None:
            await site.cleanup()
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
