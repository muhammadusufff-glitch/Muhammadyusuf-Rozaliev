"""Mijozning buyurtmalari tarixi va yangi buyurtmani bekor qilish."""
from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from app.callbacks import MyOrderCB
from app.config import Config
from app.db import Database
from app.keyboards import BTN_ORDERS, my_orders_kb
from app.orders import CANCELLED, NEW, STATUS_TITLES, notify_staff, order_total, refresh_staff_messages
from app.utils import escape, fmt_price, show

router = Router(name="orders")


async def build_my_orders(db: Database, user_id: int) -> tuple[str, InlineKeyboardMarkup | None]:
    orders = await db.get_user_orders(user_id, limit=5)
    if not orders:
        return "📦 Sizda hali buyurtmalar yo'q.\n\n«🍽 Menyu» bo'limidan birinchi buyurtmangizni bering 😋", None

    lines = ["📦 <b>So'nggi buyurtmalaringiz:</b>", ""]
    for order in orders:
        items = await db.get_order_items(order["id"])
        names = ", ".join(f"{escape(item['name'])} × {item['quantity']}" for item in items)
        lines.append(
            f"<b>№{order['id']}</b> · {order['created_at'][:16]}\n"
            f"{names}\n"
            f"💰 {fmt_price(order_total(order))} · {STATUS_TITLES.get(order['status'], order['status'])}\n"
        )
    return "\n".join(lines), my_orders_kb([o for o in orders if o["status"] == NEW])


@router.message(F.text == BTN_ORDERS)
@router.message(Command("orders"))
async def my_orders(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    text, markup = await build_my_orders(db, message.from_user.id)
    await message.answer(text, reply_markup=markup)


@router.callback_query(MyOrderCB.filter(F.action == "cancel"))
async def cancel_my_order(
    call: CallbackQuery, callback_data: MyOrderCB, bot: Bot, db: Database, config: Config
) -> None:
    order = await db.get_order(callback_data.order_id)
    if not order or order["user_id"] != call.from_user.id:
        await call.answer("Buyurtma topilmadi", show_alert=True)
        return
    if not await db.update_order_status(order["id"], CANCELLED, expected_status=NEW):
        await call.answer(
            "Bu buyurtmani endi bekor qilib bo'lmaydi — u allaqachon tayyorlanmoqda.\n"
            f"Iltimos, qo'ng'iroq qiling: {config.cafe_phone}",
            show_alert=True,
        )
    else:
        await call.answer(f"Buyurtma №{order['id']} bekor qilindi")
        await refresh_staff_messages(bot, db, order["id"])
        await notify_staff(bot, config, f"❌ Mijoz buyurtma <b>№{order['id']}</b> ni bekor qildi.")

    text, markup = await build_my_orders(db, call.from_user.id)
    await show(call, text, markup)
