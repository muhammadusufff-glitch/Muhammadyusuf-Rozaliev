"""Savat: ko'rish, sonini o'zgartirish, tozalash."""
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from app.callbacks import CartCB
from app.db import Database
from app.keyboards import cart_kb, empty_cart_kb
from app.texts import localized, t, variants
from app.utils import escape, fmt_price, show

router = Router(name="cart")


async def build_cart(db: Database, user_id: int, lang: str) -> tuple[str, InlineKeyboardMarkup]:
    items = await db.get_cart(user_id)
    if not items:
        return t("cart_empty", lang), empty_cart_kb(lang)

    lines = [t("cart_title", lang), ""]
    total = 0
    for i, item in enumerate(items, 1):
        name = escape(localized(item, "name", lang))
        if item["is_available"]:
            subtotal = item["price"] * item["quantity"]
            total += subtotal
            lines.append(
                f"{i}. <b>{name}</b>\n     {item['quantity']} × {fmt_price(item['price'])} = {fmt_price(subtotal)}"
            )
        else:
            lines.append(t("cart_unavailable", lang, i=i, name=name))
    lines += ["", t("total", lang, v=fmt_price(total))]
    return "\n".join(lines), cart_kb(items, lang)


@router.message(F.text.in_(variants("btn_cart")))
@router.message(Command("cart"))
async def open_cart(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    await state.clear()
    text, markup = await build_cart(db, message.from_user.id, lang)
    await message.answer(text, reply_markup=markup)


@router.callback_query(CartCB.filter(F.action == "show"))
async def show_cart(call: CallbackQuery, db: Database, lang: str) -> None:
    text, markup = await build_cart(db, call.from_user.id, lang)
    await show(call, text, markup)
    await call.answer()


@router.callback_query(CartCB.filter(F.action.in_({"inc", "dec"})))
async def change_quantity(call: CallbackQuery, callback_data: CartCB, db: Database, lang: str) -> None:
    delta = 1 if callback_data.action == "inc" else -1
    await db.change_cart_quantity(call.from_user.id, callback_data.pid, delta)
    text, markup = await build_cart(db, call.from_user.id, lang)
    await show(call, text, markup)
    await call.answer()


@router.callback_query(CartCB.filter(F.action == "clear"))
async def clear_cart(call: CallbackQuery, db: Database, lang: str) -> None:
    await db.clear_cart(call.from_user.id)
    await show(call, t("cart_empty", lang), empty_cart_kb(lang))
    await call.answer(t("cart_cleared", lang))


@router.callback_query(CartCB.filter(F.action == "noop"))
async def noop(call: CallbackQuery) -> None:
    await call.answer()
