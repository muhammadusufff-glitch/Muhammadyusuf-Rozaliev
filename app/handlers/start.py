"""/start, bekor qilish, kafe haqida ma'lumot va fikr-mulohaza."""
from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.config import Config
from app.db import Database
from app.keyboards import BTN_ABOUT, BTN_CANCEL, BTN_CONTACT, cancel_kb, feedback_kb, main_kb
from app.orders import notify_staff
from app.states import Feedback
from app.utils import escape, fmt_price, user_link

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, db: Database, config: Config) -> None:
    await state.clear()
    user = message.from_user
    await db.upsert_user(user.id, user.full_name, user.username)
    await message.answer(
        f"Assalomu alaykum, <b>{escape(user.first_name)}</b>! 👋\n\n"
        f"<b>{escape(config.cafe_name)}</b> botiga xush kelibsiz.\n"
        "Bu yerda menyuni ko'rib, bir necha bosishda buyurtma berishingiz mumkin 😋\n\n"
        "Quyidagi bo'limlardan birini tanlang 👇",
        reply_markup=main_kb(user.id in config.admin_ids),
    )


@router.message(Command("cancel"))
@router.message(F.text == BTN_CANCEL)
async def cancel(message: Message, state: FSMContext, config: Config) -> None:
    was_in_state = await state.get_state() is not None
    await state.clear()
    await message.answer(
        "Bekor qilindi. Asosiy menyu 👇" if was_in_state else "Asosiy menyu 👇",
        reply_markup=main_kb(message.from_user.id in config.admin_ids),
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer(
        "ℹ️ <b>Botdan foydalanish</b>\n\n"
        "1. «🍽 Menyu» — kategoriya va taomni tanlang\n"
        "2. Sonini belgilab «🛒 Savatga qo'shish» ni bosing\n"
        "3. «🛒 Savat» — «✅ Buyurtma berish» tugmasini bosing\n"
        "4. Manzil, telefon va to'lov usulini kiriting\n\n"
        "Buyurtma holati o'zgarganda bot sizga xabar beradi 🔔\n\n"
        "/start — bosh menyu\n/cancel — amalni bekor qilish"
    )


@router.message(F.text == BTN_ABOUT)
async def about(message: Message, state: FSMContext, config: Config) -> None:
    await state.clear()
    lines = [
        f"🏠 <b>{escape(config.cafe_name)}</b>",
        "",
        f"📍 Manzil: {escape(config.cafe_address)}",
        f"🕒 Ish vaqti: {config.work_hours_text}",
        f"📞 Telefon: {escape(config.cafe_phone)}",
        f"🚚 Yetkazib berish narxi: {fmt_price(config.delivery_price) if config.delivery_price else 'bepul'}",
    ]
    if config.min_order_amount:
        lines.append(f"🧾 Minimal buyurtma: {fmt_price(config.min_order_amount)}")
    await message.answer("\n".join(lines))
    if config.cafe_latitude is not None and config.cafe_longitude is not None:
        await message.answer_venue(
            latitude=config.cafe_latitude,
            longitude=config.cafe_longitude,
            title=config.cafe_name,
            address=config.cafe_address,
        )


@router.message(F.text == BTN_CONTACT)
async def contacts(message: Message, state: FSMContext, config: Config) -> None:
    await state.clear()
    await message.answer(
        "📞 <b>Biz bilan bog'lanish</b>\n\n"
        f"Telefon: {escape(config.cafe_phone)}\n\n"
        "Taklif yoki shikoyatingiz bo'lsa, quyidagi tugma orqali yozib qoldiring — "
        "xabaringiz to'g'ridan-to'g'ri ma'muriyatga yetkaziladi 👇",
        reply_markup=feedback_kb(),
    )


@router.callback_query(F.data == "feedback")
async def feedback_start(call: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(Feedback.text)
    await call.message.answer("✍️ Fikringizni yozib yuboring:", reply_markup=cancel_kb())
    await call.answer()


@router.message(Feedback.text, F.text)
async def feedback_receive(message: Message, state: FSMContext, bot: Bot, config: Config) -> None:
    await state.clear()
    user = message.from_user
    sender = user_link(user.id, user.full_name)
    if user.username:
        sender += f" (@{escape(user.username)})"
    await notify_staff(bot, config, f"✍️ <b>Yangi fikr-mulohaza</b>\n👤 {sender}\n\n{escape(message.text)}")
    await message.answer(
        "Rahmat! Fikringiz qabul qilindi 🙏", reply_markup=main_kb(user.id in config.admin_ids)
    )


@router.message(Feedback.text)
async def feedback_not_text(message: Message) -> None:
    await message.answer("Iltimos, fikringizni matn ko'rinishida yozing.")
