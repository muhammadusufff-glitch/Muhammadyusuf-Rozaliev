"""Menyu: kategoriyalar, taomlar va savatga qo'shish."""

from typing import Any, Mapping

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.callbacks import MenuCB
from app.db import MAX_QUANTITY, Database
from app.keyboards import BTN_MENU, after_add_kb, categories_kb, product_kb, products_kb
from app.utils import escape, fmt_price, show

router = Router(name="menu")

MENU_TEXT = "🍽 <b>Menyu</b>\n\nKategoriyani tanlang:"
EMPTY_MENU_TEXT = "😔 Hozircha menyu bo'sh. Birozdan so'ng qayta urinib ko'ring."


def product_text(product: Mapping[str, Any]) -> str:
    text = f"<b>{escape(product['name'])}</b>\n\n"
    if product["description"]:
        text += f"{escape(product['description'])}\n\n"
    return text + f"💰 Narxi: <b>{fmt_price(product['price'])}</b>"


@router.message(F.text == BTN_MENU)
@router.message(Command("menu"))
async def open_menu(message: Message, state: FSMContext, db: Database) -> None:
    await state.clear()
    categories = await db.list_categories()
    if not categories:
        await message.answer(EMPTY_MENU_TEXT)
        return
    await message.answer(MENU_TEXT, reply_markup=categories_kb(categories))


@router.callback_query(MenuCB.filter(F.action == "cats"))
async def back_to_categories(call: CallbackQuery, db: Database) -> None:
    categories = await db.list_categories()
    if not categories:
        await call.answer(EMPTY_MENU_TEXT, show_alert=True)
        return
    await show(call, MENU_TEXT, categories_kb(categories))
    await call.answer()


@router.callback_query(MenuCB.filter(F.action == "cat"))
async def open_category(call: CallbackQuery, callback_data: MenuCB, db: Database) -> None:
    category = await db.get_category(callback_data.cid)
    products = await db.list_products(callback_data.cid) if category else []
    if not products:
        await call.answer("Bu bo'limda hozircha taom yo'q", show_alert=True)
        return
    await show(call, f"<b>{escape(category['name'])}</b>\n\nTaomni tanlang:", products_kb(products, category["id"]))
    await call.answer()


@router.callback_query(MenuCB.filter(F.action == "prod"))
async def open_product(call: CallbackQuery, callback_data: MenuCB, db: Database) -> None:
    product = await db.get_product(callback_data.pid)
    if not product or not product["is_available"]:
        await call.answer("Bu taom hozir mavjud emas", show_alert=True)
        return
    await show(
        call,
        product_text(product),
        product_kb(product["id"], callback_data.cid, 1),
        photo=product["photo"],
    )
    await call.answer()


@router.callback_query(MenuCB.filter(F.action == "qty"))
async def change_quantity(call: CallbackQuery, callback_data: MenuCB) -> None:
    qty = callback_data.qty
    if qty < 1 or qty > MAX_QUANTITY:
        await call.answer()
        return
    try:
        await call.message.edit_reply_markup(reply_markup=product_kb(callback_data.pid, callback_data.cid, qty))
    except TelegramBadRequest:
        pass
    await call.answer()


@router.callback_query(MenuCB.filter(F.action == "add"))
async def add_to_cart(call: CallbackQuery, callback_data: MenuCB, db: Database) -> None:
    product = await db.get_product(callback_data.pid)
    if not product or not product["is_available"]:
        await call.answer("Bu taom hozir mavjud emas", show_alert=True)
        return
    qty = max(1, min(callback_data.qty, MAX_QUANTITY))
    await db.add_to_cart(call.from_user.id, product["id"], qty)
    await call.answer(f"✅ {product['name']} × {qty} savatga qo'shildi")

    products = await db.list_products(callback_data.cid)
    if not products:  # kategoriya bo'shab qolgan bo'lsa
        categories = await db.list_categories()
        await show(call, MENU_TEXT, categories_kb(categories))
        return
    await show(
        call,
        f"✅ <b>{escape(product['name'])} × {qty}</b> savatga qo'shildi!\n\n"
        "Yana nimadir tanlaysizmi yoki buyurtma berasizmi?",
        after_add_kb(products, callback_data.cid),
    )


@router.callback_query(MenuCB.filter(F.action == "noop"))
async def noop(call: CallbackQuery) -> None:
    await call.answer()
