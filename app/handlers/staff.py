"""Xodimlar buyurtma holatini o'zgartirishi va kartani tarjima qilishi (admin chatida yoki guruhda)."""
from aiogram import Bot, Router
from aiogram.types import CallbackQuery

from app.callbacks import StaffCB, TranslateCB
from app.config import Config
from app.db import Database
from app.orders import (
    AWAITING_PAYMENT,
    CANCELLED,
    CASH_REFUSED,
    COOKING,
    INVOICE_SENT,
    NEW,
    ask_online_payment,
    next_statuses,
    notify_customer,
    notify_invoice_sent,
    order_lang,
    refresh_staff_messages,
    staff_cancel_confirm_kb,
    staff_order_kb,
    status_title,
    translate_order_card,
)
from app.payments import ON_RECEIPT, REMOTE_METHODS
from app.texts import LANG_CODES, LANGUAGES, t
from app.utils import safe_edit_markup

router = Router(name="staff")


def can_manage_orders(call: CallbackQuery, config: Config) -> bool:
    if call.from_user.id in config.admin_ids:
        return True
    # Buyurtmalar guruhidagi barcha xodimlar holatni o'zgartira oladi
    return bool(config.orders_chat_id and call.message and call.message.chat.id == config.orders_chat_id)


@router.callback_query(TranslateCB.filter())
async def translate_order(
    call: CallbackQuery, callback_data: TranslateCB, bot: Bot, db: Database, config: Config, lang: str
) -> None:
    if not can_manage_orders(call, config) or not call.message:
        await call.answer(t("no_permission", lang), show_alert=True)
        return
    target = callback_data.lang if callback_data.lang in LANG_CODES else lang
    if not await translate_order_card(
        bot, db, callback_data.order_id, call.message.chat.id, call.message.message_id, target
    ):
        await call.answer(t("order_not_found", lang), show_alert=True)
        return
    await call.answer(LANGUAGES[target])


@router.callback_query(StaffCB.filter())
async def change_order_status(
    call: CallbackQuery, callback_data: StaffCB, bot: Bot, db: Database, config: Config, lang: str
) -> None:
    if not can_manage_orders(call, config):
        await call.answer(t("no_permission", lang), show_alert=True)
        return
    order = await db.get_order(callback_data.order_id)
    if not order:
        await call.answer(t("order_not_found", lang), show_alert=True)
        return

    # Tugmalar shu kartaning hozirgi tilida chiziladi
    card_lang = order_lang(order)
    if call.message:
        card_lang = await db.get_order_message_lang(call.message.chat.id, call.message.message_id) or card_lang
    target = callback_data.status
    if target == "back":
        await safe_edit_markup(call, staff_order_kb(order, card_lang))
        await call.answer()
        return
    if target == INVOICE_SENT:  # udalyonka: admin bankdan hisob yubordi
        if order["status"] != AWAITING_PAYMENT or order["payment"] not in REMOTE_METHODS or order["invoice_sent"]:
            await call.answer(t("status_already_changed", lang), show_alert=True)
            await refresh_staff_messages(bot, db, order["id"])
            return
        await db.set_invoice_sent(order["id"])
        order = await db.get_order(order["id"])
        await refresh_staff_messages(bot, db, order["id"])
        await notify_invoice_sent(bot, db, order)  # mijozga: to'lang va chek yuboring
        await call.answer(t("od_invoice_sent", lang))
        return
    if target == CASH_REFUSED:  # bu buyurtma uchun naqd qabul qilinmaydi
        if order["status"] != NEW or order["payment"] != ON_RECEIPT or not await db.update_order_status(
            order["id"], AWAITING_PAYMENT, expected_status=NEW
        ):
            await call.answer(t("status_already_changed", lang), show_alert=True)
            await refresh_staff_messages(bot, db, order["id"])
            return
        order = await db.get_order(order["id"])
        await refresh_staff_messages(bot, db, order["id"])
        await ask_online_payment(bot, db, order)  # mijozga: uzr, onlayn to'lovni tanlang
        await call.answer(t("act_cash_no", lang))
        return
    if target not in next_statuses(order):
        await call.answer(t("status_already_changed", lang), show_alert=True)
        await refresh_staff_messages(bot, db, order["id"])
        return
    if target == CANCELLED and not callback_data.confirmed:
        await safe_edit_markup(call, staff_cancel_confirm_kb(order["id"], card_lang))
        await call.answer(t("confirm_cancel", lang))
        return

    if not await db.update_order_status(order["id"], target, expected_status=order["status"]):
        await call.answer(t("status_already_changed", lang), show_alert=True)
        await refresh_staff_messages(bot, db, order["id"])
        return
    if order["status"] == AWAITING_PAYMENT and target == COOKING:  # "To'lov olindi — tayyorlash"
        await db.set_order_paid(order["id"])
    is_receipt_message = call.message and not await db.get_order_message_lang(
        call.message.chat.id, call.message.message_id
    )
    if is_receipt_message:  # chek xabaridagi tugmani olib tashlaymiz
        await safe_edit_markup(call, None)

    order = await db.get_order(order["id"])
    await refresh_staff_messages(bot, db, order["id"])
    await notify_customer(bot, db, config, order)
    await call.answer(t("status_set", lang, v=status_title(target, lang)))
