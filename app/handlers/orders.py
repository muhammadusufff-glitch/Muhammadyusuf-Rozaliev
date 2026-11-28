"""Mijozning buyurtmalari tarixi va yangi buyurtmani bekor qilish."""
from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from app.callbacks import MyOrderCB
from app.config import Config
from app.db import Database
from app.keyboards import my_orders_kb
from app.orders import CANCELLED, NEW, notify_staff, order_lang, order_total, refresh_staff_messages, status_title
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
    return "\n".join(lines), my_orders_kb([o for o in orders if o["status"] == NEW], lang)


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
    if not await db.update_order_status(order["id"], CANCELLED, expected_status=NEW):
        await call.answer(t("cannot_cancel", lang, phone=config.cafe_phone), show_alert=True)
    else:
        await call.answer(t("order_cancelled_alert", lang, id=order["id"]))
        await refresh_staff_messages(bot, db, order["id"])
        await notify_staff(bot, config, "staff_customer_cancelled", order_lang(order), id=order["id"])

    text, markup = await build_my_orders(db, call.from_user.id, lang)
    await show(call, text, markup)
