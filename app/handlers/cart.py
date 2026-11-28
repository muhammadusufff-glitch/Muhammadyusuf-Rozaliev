"""Savat: ko'rish, sonini o'zgartirish, tozalash."""
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from app.callbacks import CartCB
from app.db import Database
from app.keyboards import BTN_CART, cart_kb, empty_cart_kb
from app.utils import escape, fmt_price, show

router = Router(name="cart")

EMPTY_CART_TEXT = "🛒 Savatingiz hozircha bo'sh.\n\n«🍽 Menyu» bo'limidan taom tanlang."


async def build_cart(db: Database, user_id: int) -> tuple[str, InlineKeyboardMarkup]:
    items = await db.get_cart(user_id)
    if not items:
        return EMPTY_CART_TEXT, empty_cart_kb()

    lines = ["🛒 <b>Savatingiz:</b>", ""]
    total = 0
    for i, item in enumerate(items, 1):
        name = escape(item["name"])
        if item["is_available"]:
            subtotal = item["price"] * item["quantity"]
            total += subtotal
            lines.append(f"{i}. <b>{name}</b>\n     {item['quantity']} × {fmt_price(item['price'])} = {fmt_price(subtotal)}")
        else:
            lines.append(f"{i}. <s>{name}</s> — hozir mavjud emas, buyurtmaga kirmaydi")
    lines += ["", f"💰 <b>Jami: {fmt_price(total)}</b>"]
    return "\n".join(lines), cart_kb(items)


@router.message(F.text == BTN_CART)
@router.message(Command("cart"))
async def open_cart(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    text, markup = await build_cart(db, message.from_user.id)
    await message.answer(text, reply_markup=markup)


@router.callback_query(CartCB.filter(F.action == "show"))
async def show_cart(call: CallbackQuery, db: Database) -> None:
    text, markup = await build_cart(db, call.from_user.id)
    await show(call, text, markup)
    await call.answer()


@router.callback_query(CartCB.filter(F.action.in_({"inc", "dec"})))
async def change_quantity(call: CallbackQuery, callback_data: CartCB, db: Database) -> None:
    delta = 1 if callback_data.action == "inc" else -1
    await db.change_cart_quantity(call.from_user.id, callback_data.pid, delta)
    text, markup = await build_cart(db, call.from_user.id)
    await show(call, text, markup)
    await call.answer()


@router.callback_query(CartCB.filter(F.action == "clear"))
async def clear_cart(call: CallbackQuery, db: Database) -> None:
    await db.clear_cart(call.from_user.id)
    await show(call, EMPTY_CART_TEXT, empty_cart_kb())
    await call.answer("Savat tozalandi")


@router.callback_query(CartCB.filter(F.action == "noop"))
async def noop(call: CallbackQuery) -> None:
    await call.answer()
