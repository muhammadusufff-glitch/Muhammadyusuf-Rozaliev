"""Xodimlar buyurtma holatini o'zgartirishi (admin chatida yoki buyurtmalar guruhida)."""
from aiogram import Bot, Router
from aiogram.types import CallbackQuery

from app.callbacks import StaffCB
from app.config import Config
from app.db import Database
from app.orders import (
    CANCELLED,
    STATUS_TITLES,
    next_statuses,
    notify_customer,
    refresh_staff_messages,
    staff_cancel_confirm_kb,
    staff_order_kb,
)
from app.utils import safe_edit_markup

router = Router(name="staff")


def can_manage_orders(call: CallbackQuery, config: Config) -> bool:
    if call.from_user.id in config.admin_ids:
        return True
    # Buyurtmalar guruhidagi barcha xodimlar holatni o'zgartira oladi
    return bool(config.orders_chat_id and call.message and call.message.chat.id == config.orders_chat_id)


@router.callback_query(StaffCB.filter())
async def change_order_status(
    call: CallbackQuery, callback_data: StaffCB, bot: Bot, db: Database, config: Config
) -> None:
    if not can_manage_orders(call, config):
        await call.answer("Sizda bu amal uchun ruxsat yo'q", show_alert=True)
        return
    order = await db.get_order(callback_data.order_id)
    if not order:
        await call.answer("Buyurtma topilmadi", show_alert=True)
        return

    target = callback_data.status
    if target == "back":
        await safe_edit_markup(call, staff_order_kb(order))
        await call.answer()
        return
    if target not in next_statuses(order):
        await call.answer("Bu buyurtma holati allaqachon o'zgargan", show_alert=True)
        await refresh_staff_messages(bot, db, order["id"])
        return
    if target == CANCELLED and not callback_data.confirmed:
        await safe_edit_markup(call, staff_cancel_confirm_kb(order["id"]))
        await call.answer("Bekor qilishni tasdiqlang")
        return

    if not await db.update_order_status(order["id"], target, expected_status=order["status"]):
        await call.answer("Bu buyurtma holati allaqachon o'zgargan", show_alert=True)
        await refresh_staff_messages(bot, db, order["id"])
        return

    order = await db.get_order(order["id"])
    await refresh_staff_messages(bot, db, order["id"])
    await notify_customer(bot, config, order)
    await call.answer(f"Holat: {STATUS_TITLES[target]}")
