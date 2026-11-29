"""/start, til tanlash, bekor qilish, kafe haqida ma'lumot va fikr-mulohaza."""
from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, User

from app.callbacks import LangCB
from app.config import Config
from app.db import Database
from app.keyboards import cancel_kb, feedback_kb, language_kb, main_kb
from app.orders import notify_staff
from app.states import Feedback
from app.texts import DEFAULT_LANG, LANGUAGES, choose_language_text, language_choices, t, variants
from app.utils import escape, fmt_price, safe_edit_text, user_link, work_hours_text

router = Router(name="start")


async def send_welcome(bot: Bot, user: User, lang: str, config: Config) -> None:
    await bot.send_message(
        user.id,
        t("welcome", lang, name=escape(user.first_name), cafe=escape(config.cafe_name)),
        reply_markup=main_kb(lang, user.id in config.admin_ids),
    )


@router.message(CommandStart())
async def cmd_start(
    message: Message, state: FSMContext, bot: Bot, db: Database, config: Config, user_lang: str | None
) -> None:
    await state.clear()
    user = message.from_user
    await db.upsert_user(user.id, user.full_name, user.username)
    if not user_lang:  # birinchi marta — avval til tanlanadi
        is_admin = user.id in config.admin_ids
        await message.answer(choose_language_text(is_admin), reply_markup=language_kb(is_admin))
        return
    await send_welcome(bot, user, user_lang, config)


@router.message(Command("lang"))
@router.message(F.text.in_(variants("btn_lang")))
async def change_language(message: Message, state: FSMContext, db: Database, config: Config) -> None:
    await state.clear()
    user = message.from_user
    await db.upsert_user(user.id, user.full_name, user.username)
    is_admin = user.id in config.admin_ids
    await message.answer(choose_language_text(is_admin), reply_markup=language_kb(is_admin))


@router.callback_query(LangCB.filter())
async def set_language(call: CallbackQuery, callback_data: LangCB, bot: Bot, db: Database, config: Config) -> None:
    user = call.from_user
    allowed = language_choices(user.id in config.admin_ids)
    code = callback_data.code if callback_data.code in allowed else DEFAULT_LANG
    await db.upsert_user(user.id, user.full_name, user.username)
    await db.set_user_lang(user.id, code)
    await call.answer(LANGUAGES[code])
    await safe_edit_text(call, f"✅ {LANGUAGES[code]}")
    await send_welcome(bot, user, code, config)


@router.message(Command("cancel"))
@router.message(F.text.in_(variants("btn_cancel")))
async def cancel(message: Message, state: FSMContext, config: Config, lang: str) -> None:
    was_in_state = await state.get_state() is not None
    await state.clear()
    await message.answer(
        t("cancelled" if was_in_state else "main_menu", lang),
        reply_markup=main_kb(lang, message.from_user.id in config.admin_ids),
    )


@router.message(Command("help"))
async def cmd_help(message: Message, lang: str) -> None:
    await message.answer(t("help", lang))


@router.message(F.text.in_(variants("btn_about")))
async def about(message: Message, state: FSMContext, config: Config, lang: str) -> None:
    await state.clear()
    delivery = fmt_price(config.delivery_price) if config.delivery_price else t("free", lang)
    lines = [
        f"🏠 <b>{escape(config.cafe_name)}</b>",
        "",
        t("about_address", lang, v=escape(config.cafe_address)),
        t("about_hours", lang, v=work_hours_text(config, lang)),
        t("about_phone", lang, v=escape(config.cafe_phone)),
        *([t("about_site", lang, v=escape(config.site_url))] if config.site_url else []),
        t("about_delivery", lang, v=delivery),
    ]
    if config.min_order_amount:
        lines.append(t("about_min_order", lang, v=fmt_price(config.min_order_amount)))
    await message.answer("\n".join(lines))
    if config.cafe_latitude is not None and config.cafe_longitude is not None:
        await message.answer_venue(
            latitude=config.cafe_latitude,
            longitude=config.cafe_longitude,
            title=config.cafe_name,
            address=config.cafe_address,
        )


@router.message(F.text.in_(variants("btn_contact")))
async def contacts(message: Message, state: FSMContext, config: Config, lang: str) -> None:
    await state.clear()
    await message.answer(t("contacts", lang, phone=escape(config.cafe_phone)), reply_markup=feedback_kb(lang))


@router.callback_query(F.data == "feedback")
async def feedback_start(call: CallbackQuery, state: FSMContext, bot: Bot, lang: str) -> None:
    await state.set_state(Feedback.text)
    await bot.send_message(call.from_user.id, t("feedback_ask", lang), reply_markup=cancel_kb(lang))
    await call.answer()


@router.message(Feedback.text, F.text)
async def feedback_receive(
    message: Message, state: FSMContext, bot: Bot, db: Database, config: Config, lang: str
) -> None:
    await state.clear()
    user = message.from_user
    sender = user_link(user.id, user.full_name)
    if user.username:
        sender += f" (@{escape(user.username)})"
    await notify_staff(bot, config, "staff_feedback", lang, sender=sender, text=escape(message.text))
    await message.answer(t("feedback_thanks", lang), reply_markup=main_kb(lang, user.id in config.admin_ids))


@router.message(Feedback.text)
async def feedback_not_text(message: Message, lang: str) -> None:
    await message.answer(t("feedback_text_only", lang))
