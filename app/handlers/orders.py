"""Mijozning buyurtmalari: tarix, bekor qilish, to'lov ko'rsatmasi, chek va "To'ladim"."""
from typing import Any

from aiogram import Bot, F, Router
from aiogram.filters import BaseFilter, Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from app.callbacks import MyOrderCB, PayChoiceCB
from app.config import Config
from app.country import COUNTRY
from app.db import Database
from app.keyboards import i_paid_kb, main_kb, my_orders_kb, pay_choice_kb, phone_kb
from app.orders import (
    AWAITING_PAYMENT,
    CANCELLED,
    CUSTOMER_CANCELLABLE,
    notify_staff,
    notify_staff_order,
    order_lang,
    order_total,
    refresh_staff_messages,
    send_receipt_to_staff,
    status_title,
)
from app.payments import (
    NEEDS_RECEIPT,
    ON_RECEIPT,
    REMOTE_METHODS,
    bank_title,
    enabled_methods,
    is_allowed,
    load_settings,
    payment_instructions,
)
from app.states import PaymentFix, PaymentReceipt
from app.texts import localized, t, variants
from app.utils import escape, fmt_price, normalize_phone, show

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


# ---------- to'lov ----------


async def _own_unpaid_order(db: Database, order_id: int, user_id: int) -> dict[str, Any] | None:
    order = await db.get_order(order_id)
    if not order or order["user_id"] != user_id or order["status"] != AWAITING_PAYMENT:
        return None
    return order


async def send_payment_info(
    bot: Bot, db: Database, state: FSMContext, order: dict[str, Any], user_id: int, lang: str
) -> None:
    """To'lov ko'rsatmasi: raqam / QR / udalyonka holati yoki (naqd rad etilgan bo'lsa) usul tanlash."""
    settings = await load_settings(db)
    if order["payment"] == ON_RECEIPT:  # naqd qabul qilinmagan — onlayn usulni tanlaydi
        methods = enabled_methods(settings, online_only=True)
        await bot.send_message(
            user_id, t("n_cash_refused", lang, id=order["id"]), reply_markup=pay_choice_kb(order["id"], methods, lang)
        )
        return
    if order["payment"] in REMOTE_METHODS and order.get("invoice_sent"):  # hisob allaqachon yuborilgan
        text = t(
            "n_invoice_sent",
            lang,
            id=order["id"],
            bank=bank_title(order["payment"], lang),
            phone=escape(order.get("payment_phone") or order["phone"]),
            total=fmt_price(order_total(order)),
        )
        await bot.send_message(user_id, text, reply_markup=i_paid_kb(order["id"], lang))
        return
    text, photo = payment_instructions(order, settings, lang)
    if photo:
        await bot.send_photo(user_id, photo, caption=text)
    else:
        await bot.send_message(user_id, text)
    if order["payment"] in NEEDS_RECEIPT:
        await state.set_state(PaymentReceipt.waiting)
        await state.update_data(order_id=order["id"])


@router.callback_query(MyOrderCB.filter(F.action == "pay"))
async def pay_order(
    call: CallbackQuery, callback_data: MyOrderCB, state: FSMContext, bot: Bot, db: Database, lang: str
) -> None:
    """"💳 To'lash / chek" tugmasi — ko'rsatmani qayta yuboradi."""
    order = await _own_unpaid_order(db, callback_data.order_id, call.from_user.id)
    if not order:
        await call.answer(t("order_not_found", lang), show_alert=True)
        return
    await send_payment_info(bot, db, state, order, call.from_user.id, lang)
    await call.answer()


@router.callback_query(MyOrderCB.filter(F.action == "paid"))
async def i_paid(call: CallbackQuery, callback_data: MyOrderCB, bot: Bot, db: Database, config: Config, lang: str) -> None:
    """"✅ To'ladim" — mijoz to'laganini aytadi, xodimlarga tasdiqlash tugmasi bilan boradi."""
    order = await _own_unpaid_order(db, callback_data.order_id, call.from_user.id)
    if not order:
        await call.answer(t("order_not_found", lang), show_alert=True)
        return
    await notify_staff_order(bot, config, order, "staff_paid_claim", with_paid_button=True)
    await call.answer(t("paid_claim_thanks", lang), show_alert=True)


@router.callback_query(PayChoiceCB.filter())
async def choose_online_payment(
    call: CallbackQuery, callback_data: PayChoiceCB, state: FSMContext, bot: Bot, db: Database, config: Config, lang: str
) -> None:
    """Naqd qabul qilinmaganda mijoz onlayn usulni tanlaydi."""
    order = await _own_unpaid_order(db, callback_data.order_id, call.from_user.id)
    methods = enabled_methods(await load_settings(db), online_only=True)
    if not order or not is_allowed(callback_data.method, methods):
        await call.answer(t("order_not_found" if not order else "payment_invalid", lang), show_alert=True)
        return
    await call.answer()
    if callback_data.method in REMOTE_METHODS:  # udalyonka — avval raqam kerak
        await state.set_state(PaymentFix.remote_phone)
        await state.update_data(order_id=order["id"], method=callback_data.method)
        await bot.send_message(
            call.from_user.id,
            t("ask_remote_phone", lang, bank=bank_title(callback_data.method, lang)),
            reply_markup=phone_kb(lang, order["phone"]),
        )
        return
    await db.update_order_payment(order["id"], callback_data.method)
    await _after_method_chosen(bot, db, config, state, order["id"], call.from_user.id, lang)


async def _after_method_chosen(
    bot: Bot, db: Database, config: Config, state: FSMContext, order_id: int, user_id: int, lang: str
) -> None:
    order = await db.get_order(order_id)
    await refresh_staff_messages(bot, db, order_id)
    await notify_staff_order(bot, config, order, "staff_method_chosen")
    await send_payment_info(bot, db, state, order, user_id, lang)


@router.message(PaymentFix.remote_phone, F.contact | F.text)
async def remote_phone_after_refusal(
    message: Message, state: FSMContext, bot: Bot, db: Database, config: Config, lang: str
) -> None:
    if message.contact:
        raw = message.contact.phone_number
        phone = raw if raw.startswith("+") else "+" + raw
    else:
        phone = normalize_phone(message.text)
    if not phone:
        await message.answer(t("phone_bad", lang, example=COUNTRY.phone_example))
        return
    data = await state.get_data()
    await state.clear()
    order = await _own_unpaid_order(db, data["order_id"], message.from_user.id)
    keyboard = main_kb(lang, message.from_user.id in config.admin_ids)
    if not order:
        await message.answer(t("order_not_found", lang), reply_markup=keyboard)
        return
    await db.update_order_payment(order["id"], data["method"], phone)
    await message.answer("✅", reply_markup=keyboard)
    await _after_method_chosen(bot, db, config, state, order["id"], message.from_user.id, lang)


# ---------- chek ----------


class HasUnpaidOrder(BaseFilter):
    """Mijozda to'lanmagan buyurtma bo'lsa, yuborgan rasmi chek deb qabul qilinadi."""

    async def __call__(self, message: Message, db: Database) -> bool | dict[str, Any]:
        order = await db.get_unpaid_order(message.from_user.id)
        return {"unpaid_order": order} if order else False


async def process_receipt(
    message: Message, order: dict[str, Any], bot: Bot, db: Database, config: Config, lang: str
) -> None:
    is_photo = bool(message.photo)
    file_id = message.photo[-1].file_id if is_photo else message.document.file_id
    await db.set_order_receipt(order["id"], file_id)
    order = await db.get_order(order["id"])
    await send_receipt_to_staff(bot, db, config, order, file_id, is_photo)
    await refresh_staff_messages(bot, db, order["id"])  # kartada "🧾 Mijoz chek yubordi"
    await message.answer(t("receipt_thanks", lang), reply_markup=main_kb(lang, message.from_user.id in config.admin_ids))


@router.message(PaymentReceipt.waiting, F.photo | F.document)
async def receive_receipt(
    message: Message, state: FSMContext, bot: Bot, db: Database, config: Config, lang: str
) -> None:
    data = await state.get_data()
    await state.clear()
    order = await _own_unpaid_order(db, data.get("order_id", 0), message.from_user.id)
    if not order:
        order = await db.get_unpaid_order(message.from_user.id)
    if not order:
        await message.answer(t("order_not_found", lang))
        return
    await process_receipt(message, order, bot, db, config, lang)


@router.message(StateFilter(None), F.photo | F.document, HasUnpaidOrder())
async def receive_receipt_any_time(
    message: Message, unpaid_order: dict[str, Any], bot: Bot, db: Database, config: Config, lang: str
) -> None:
    """Masalan, udalyonka hisobini to'lagach mijoz chekni istalgan vaqtda yuboradi."""
    await process_receipt(message, unpaid_order, bot, db, config, lang)


@router.message(PaymentReceipt.waiting)
async def receipt_not_photo(message: Message, lang: str) -> None:
    await message.answer(t("receipt_expected", lang))
