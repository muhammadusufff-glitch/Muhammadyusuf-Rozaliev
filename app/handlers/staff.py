"""Xodimlar buyurtma holatini o'zgartirishi (admin chatida yoki buyurtmalar guruhida)."""
from aiogram import Bot, Router
from aiogram.types import CallbackQuery

from app.callbacks import StaffCB
from app.config import Config
from app.db import Database
from app.orders import (
    CANCELLED,
    chat_lang,
    next_statuses,
    notify_customer,
    refresh_staff_messages,
    staff_cancel_confirm_kb,
    staff_order_kb,
    status_title,
)
from app.texts import t
from app.utils import safe_edit_markup

router = Router(name="staff")


def can_manage_orders(call: CallbackQuery, config: Config) -> bool:
    if call.from_user.id in config.admin_ids:
        return True
    # Buyurtmalar guruhidagi barcha xodimlar holatni o'zgartira oladi
    return bool(config.orders_chat_id and call.message and call.message.chat.id == config.orders_chat_id)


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

    # Tugmalar o'sha chat tilida chiziladi (guruhda — standart tilda)
    markup_lang = await chat_lang(db, call.message.chat.id) if call.message else lang
    target = callback_data.status
    if target == "back":
        await safe_edit_markup(call, staff_order_kb(order, markup_lang))
        await call.answer()
        return
    if target not in next_statuses(order):
        await call.answer(t("status_already_changed", lang), show_alert=True)
        await refresh_staff_messages(bot, db, order["id"])
        return
    if target == CANCELLED and not callback_data.confirmed:
        await safe_edit_markup(call, staff_cancel_confirm_kb(order["id"], markup_lang))
        await call.answer(t("confirm_cancel", lang))
        return

    if not await db.update_order_status(order["id"], target, expected_status=order["status"]):
        await call.answer(t("status_already_changed", lang), show_alert=True)
        await refresh_staff_messages(bot, db, order["id"])
        return

    order = await db.get_order(order["id"])
    await refresh_staff_messages(bot, db, order["id"])
    await notify_customer(bot, db, config, order)
    await call.answer(t("status_set", lang, v=status_title(target, lang)))
