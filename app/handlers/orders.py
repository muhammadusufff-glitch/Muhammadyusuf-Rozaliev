"""Mijozning buyurtmalari: tarix, bekor qilish, to'lov ko'rsatmasi va chek yuborish."""
from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from app.callbacks import MyOrderCB
from app.config import Config
from app.db import Database
from app.keyboards import main_kb, my_orders_kb
from app.orders import (
    AWAITING_PAYMENT,
    CANCELLED,
    CUSTOMER_CANCELLABLE,
    notify_staff,
    order_lang,
    order_total,
    refresh_staff_messages,
    send_receipt_to_staff,
    status_title,
)
from app.payments import NEEDS_RECEIPT, load_settings, payment_instructions
from app.states import PaymentReceipt
from app.texts import localized, t, variants
from app.utils import escape, fmt_price, show

router = Router(name="orders")


async def build_my_orders(db: Database, user_id: int, lang: str) -> tuple[str, InlineKeyboardMarkup | None]:
    orders = await db.get_user_orders(user_id, limit=5)
    if not orders:
        return t("my_orders_empty", lang), None

    lines = [t("my_orders_title", lang), ""]
    for order in orders:
        items = await db.get_order_items(order["id"])
        names = ", ".join(f"{escape(localized(item, 'name', lang))} × {item['quantity']}" for item in items)
        lines.append(
            f"<b>№{order['id']}</b> · {order['created_at'][:16]}\n"
            f"{names}\n"
            f"💰 {fmt_price(order_total(order))} · {status_title(order['status'], lang)}\n"
        )
    cancellable = [o for o in orders if o["status"] in CUSTOMER_CANCELLABLE]
    unpaid = [o for o in orders if o["status"] == AWAITING_PAYMENT]
    return "\n".join(lines), my_orders_kb(cancellable, lang, unpaid)


@router.message(F.text.in_(variants("btn_orders")))
@router.message(Command("orders"))
async def my_orders(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    await state.clear()
    text, markup = await build_my_orders(db, message.from_user.id, lang)
    await message.answer(text, reply_markup=markup)


@router.callback_query(MyOrderCB.filter(F.action == "cancel"))
async def cancel_my_order(
    call: CallbackQuery, callback_data: MyOrderCB, bot: Bot, db: Database, config: Config, lang: str
) -> None:
    order = await db.get_order(callback_data.order_id)
    if not order or order["user_id"] != call.from_user.id:
        await call.answer(t("order_not_found", lang), show_alert=True)
        return
    cancelled = order["status"] in CUSTOMER_CANCELLABLE and await db.update_order_status(
        order["id"], CANCELLED, expected_status=order["status"]
    )
    if not cancelled:
        await call.answer(t("cannot_cancel", lang, phone=config.cafe_phone), show_alert=True)
    else:
        await call.answer(t("order_cancelled_alert", lang, id=order["id"]))
        await refresh_staff_messages(bot, db, order["id"])
        await notify_staff(bot, config, "staff_customer_cancelled", order_lang(order), id=order["id"])

    text, markup = await build_my_orders(db, call.from_user.id, lang)
    await show(call, text, markup)


# ---------- to'lov va chek ----------


@router.callback_query(MyOrderCB.filter(F.action == "pay"))
async def pay_order(
    call: CallbackQuery, callback_data: MyOrderCB, state: FSMContext, bot: Bot, db: Database, lang: str
) -> None:
    """To'lov ko'rsatmasini qayta yuboradi va chek kutadi."""
    order = await db.get_order(callback_data.order_id)
    if not order or order["user_id"] != call.from_user.id or order["status"] != AWAITING_PAYMENT:
        await call.answer(t("order_not_found", lang), show_alert=True)
        return
    text, photo = payment_instructions(order, await load_settings(db), lang)
    if photo:
        await bot.send_photo(call.from_user.id, photo, caption=text)
    else:
        await bot.send_message(call.from_user.id, text)
    if order["payment"] in NEEDS_RECEIPT:
        await state.set_state(PaymentReceipt.waiting)
        await state.update_data(order_id=order["id"])
    await call.answer()


@router.message(PaymentReceipt.waiting, F.photo | F.document)
async def receive_receipt(
    message: Message, state: FSMContext, bot: Bot, db: Database, config: Config, lang: str
) -> None:
    data = await state.get_data()
    await state.clear()
    order = await db.get_order(data.get("order_id", 0))
    keyboard = main_kb(lang, message.from_user.id in config.admin_ids)
    if not order or order["user_id"] != message.from_user.id:
        await message.answer(t("order_not_found", lang), reply_markup=keyboard)
        return
    is_photo = bool(message.photo)
    file_id = message.photo[-1].file_id if is_photo else message.document.file_id
    await db.set_order_receipt(order["id"], file_id)
    order = await db.get_order(order["id"])
    await send_receipt_to_staff(bot, db, config, order, file_id, is_photo)
    await refresh_staff_messages(bot, db, order["id"])  # kartada "🧾 Mijoz chek yubordi"
    await message.answer(t("receipt_thanks", lang), reply_markup=keyboard)


@router.message(PaymentReceipt.waiting)
async def receipt_not_photo(message: Message, lang: str) -> None:
    await message.answer(t("receipt_expected", lang))
