"""Menyu: kategoriyalar, taomlar va savatga qo'shish."""
from typing import Any, Mapping

from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.callbacks import MenuCB
from app.db import MAX_QUANTITY, Database
from app.keyboards import after_add_kb, categories_kb, product_kb, products_kb
from app.texts import localized, t, variants
from app.utils import escape, fmt_price, show

router = Router(name="menu")


def product_text(product: Mapping[str, Any], lang: str) -> str:
    text = f"<b>{escape(localized(product, 'name', lang))}</b>\n\n"
    description = localized(product, "description", lang)
    if description:
        text += f"{escape(description)}\n\n"
    return text + t("price_line", lang, price=fmt_price(product["price"]))


@router.message(F.text.in_(variants("btn_menu")))
@router.message(Command("menu"))
async def open_menu(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    await state.clear()
    categories = await db.list_categories()
    if not categories:
        await message.answer(t("menu_empty", lang))
        return
    await message.answer(t("menu_title", lang), reply_markup=categories_kb(categories, lang))


@router.callback_query(MenuCB.filter(F.action == "cats"))
async def back_to_categories(call: CallbackQuery, db: Database, lang: str) -> None:
    categories = await db.list_categories()
    if not categories:
        await call.answer(t("menu_empty", lang), show_alert=True)
        return
    await show(call, t("menu_title", lang), categories_kb(categories, lang))
    await call.answer()


@router.callback_query(MenuCB.filter(F.action == "cat"))
async def open_category(call: CallbackQuery, callback_data: MenuCB, db: Database, lang: str) -> None:
    category = await db.get_category(callback_data.cid)
    products = await db.list_products(callback_data.cid) if category else []
    if not products:
        await call.answer(t("category_empty", lang), show_alert=True)
        return
    await show(
        call,
        t("choose_product", lang, cat=escape(localized(category, "name", lang))),
        products_kb(products, category["id"], lang),
    )
    await call.answer()


@router.callback_query(MenuCB.filter(F.action == "prod"))
async def open_product(call: CallbackQuery, callback_data: MenuCB, db: Database, lang: str) -> None:
    product = await db.get_product(callback_data.pid)
    if not product or not product["is_available"]:
        await call.answer(t("product_unavailable", lang), show_alert=True)
        return
    await show(
        call,
        product_text(product, lang),
        product_kb(product["id"], callback_data.cid, 1, lang),
        photo=product["photo"],
    )
    await call.answer()


@router.callback_query(MenuCB.filter(F.action == "qty"))
async def change_quantity(call: CallbackQuery, callback_data: MenuCB, lang: str) -> None:
    qty = callback_data.qty
    if qty < 1 or qty > MAX_QUANTITY:
        await call.answer()
        return
    try:
        await call.message.edit_reply_markup(
            reply_markup=product_kb(callback_data.pid, callback_data.cid, qty, lang)
        )
    except TelegramBadRequest:
        pass
    await call.answer()


@router.callback_query(MenuCB.filter(F.action == "add"))
async def add_to_cart(call: CallbackQuery, callback_data: MenuCB, db: Database, lang: str) -> None:
    product = await db.get_product(callback_data.pid)
    if not product or not product["is_available"]:
        await call.answer(t("product_unavailable", lang), show_alert=True)
        return
    qty = max(1, min(callback_data.qty, MAX_QUANTITY))
    await db.add_to_cart(call.from_user.id, product["id"], qty)
    name = localized(product, "name", lang)
    await call.answer(t("added_alert", lang, name=name, qty=qty))

    products = await db.list_products(callback_data.cid)
    if not products:  # kategoriya bo'shab qolgan bo'lsa
        categories = await db.list_categories()
        await show(call, t("menu_title", lang), categories_kb(categories, lang))
        return
    await show(
        call,
        t("added_text", lang, name=escape(name), qty=qty),
        after_add_kb(products, callback_data.cid, lang),
    )


@router.callback_query(MenuCB.filter(F.action == "noop"))
async def noop(call: CallbackQuery) -> None:
    await call.answer()
