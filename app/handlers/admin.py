"""Admin panel: statistika, menyuni boshqarish, faol buyurtmalar, xabar tarqatish."""
import asyncio
import logging
from typing import Any, Mapping

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest, TelegramRetryAfter
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.callbacks import AdminCB
from app.config import Config
from app.country import COUNTRY
from app.db import Database
from app.filters import IsAdmin
from app.keyboards import (
    active_orders_kb,
    admin_categories_kb,
    admin_panel_kb,
    admin_product_kb,
    admin_products_kb,
    back_kb,
    broadcast_confirm_kb,
    cancel_kb,
    confirm_delete_kb,
    main_kb,
    skip_cancel_kb,
)
from app.orders import order_total, send_order_card, status_title
from app.states import AddCategory, AddProduct, Broadcast, EditProduct, RenameCategory
from app.texts import t, variants
from app.utils import escape, fmt_price, now_local, parse_price, show

logger = logging.getLogger(__name__)

router = Router(name="admin")
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())

SKIP = variants("btn_skip")


def admin_product_text(product: Mapping[str, Any], category_name: str, lang: str) -> str:
    text = f"<b>{escape(product['name'])}</b>\n"
    if product["description"]:
        text += f"{escape(product['description'])}\n"
    status = t("prod_in_menu" if product["is_available"] else "prod_hidden", lang)
    return (
        text
        + "\n"
        + t("prod_card_cat", lang, v=escape(category_name))
        + "\n"
        + t("price_line", lang, price=fmt_price(product["price"]))
        + f"\n📌 {status}"
    )


async def show_product_card(call: CallbackQuery, db: Database, product_id: int, lang: str) -> None:
    product = await db.get_product(product_id)
    if not product:
        await call.answer(t("prod_not_found", lang), show_alert=True)
        return
    category = await db.get_category(product["category_id"])
    await show(
        call,
        admin_product_text(product, category["name"] if category else "—", lang),
        admin_product_kb(product, lang),
        photo=product["photo"],
    )


async def send_product_card(message: Message, db: Database, product_id: int, lang: str) -> None:
    """Taom kartasini yangi xabar sifatida yuboradi (matn kiritilgandan keyin)."""
    product = await db.get_product(product_id)
    if not product:
        return
    category = await db.get_category(product["category_id"])
    text = admin_product_text(product, category["name"] if category else "—", lang)
    markup = admin_product_kb(product, lang)
    if product["photo"]:
        try:
            await message.answer_photo(product["photo"], caption=text, reply_markup=markup)
            return
        except TelegramBadRequest:
            pass
    await message.answer(text, reply_markup=markup)


async def show_category_products(call: CallbackQuery, db: Database, category_id: int, lang: str) -> None:
    category = await db.get_category(category_id)
    if not category:
        await show_categories(call, db, lang)
        return
    products = await db.list_products(category_id, only_available=False)
    text = f"📂 <b>{escape(category['name'])}</b>\n\n"
    text += t("cat_products_count", lang, n=len(products)) if products else t("cat_no_products", lang)
    await show(call, text, admin_products_kb(products, category_id, lang))


async def show_categories(call: CallbackQuery, db: Database, lang: str) -> None:
    categories = await db.list_categories(only_with_products=False)
    text = t("manage_menu_title", lang) if categories else t("no_categories", lang)
    await show(call, text, admin_categories_kb(categories, "m_cat", lang))


# ---------- panel ----------


@router.message(Command("admin"))
@router.message(F.text.in_(variants("btn_admin")))
async def admin_panel(message: Message, state: FSMContext, lang: str) -> None:
    await state.clear()
    await message.answer(t("adm_panel", lang), reply_markup=admin_panel_kb(lang))


@router.callback_query(AdminCB.filter(F.action == "panel"))
async def admin_panel_cb(call: CallbackQuery, state: FSMContext, lang: str) -> None:
    await state.clear()
    await show(call, t("adm_panel", lang), admin_panel_kb(lang))
    await call.answer()


# ---------- statistika ----------


@router.callback_query(AdminCB.filter(F.action == "stats"))
async def stats(call: CallbackQuery, db: Database, config: Config, lang: str) -> None:
    now = now_local(config)
    month_start = now.strftime("%Y-%m-01 00:00:00")
    today = await db.order_stats(since=now.strftime("%Y-%m-%d 00:00:00"))
    month = await db.order_stats(since=month_start)
    top = await db.top_products(since=month_start)
    active = await db.get_active_orders()
    users = await db.count_users()

    lines = [
        t("stat_title", lang),
        "",
        t("stat_today", lang, date=f"{now:%d.%m.%Y}"),
        t("stat_orders", lang, n=today["orders"]),
        t("stat_revenue", lang, v=fmt_price(today["revenue"])),
        "",
        t("stat_month", lang),
        t("stat_orders", lang, n=month["orders"]),
        t("stat_revenue", lang, v=fmt_price(month["revenue"])),
        "",
        t("stat_active", lang, n=len(active)),
        t("stat_users", lang, n=users),
    ]
    if top:
        lines += ["", t("stat_top", lang)]
        lines += [
            t("stat_top_row", lang, i=i, name=escape(row["name"]), n=row["quantity"]) for i, row in enumerate(top, 1)
        ]
    lines += ["", t("stat_note", lang)]
    await show(call, "\n".join(lines), back_kb(lang))
    await call.answer()


# ---------- faol buyurtmalar ----------


@router.callback_query(AdminCB.filter(F.action == "orders"))
async def active_orders(call: CallbackQuery, db: Database, lang: str) -> None:
    orders = await db.get_active_orders()
    if not orders:
        await show(call, t("no_active_orders", lang), back_kb(lang))
        await call.answer()
        return
    lines = [t("active_orders_title", lang), ""]
    lines += [
        f"№{o['id']} · {o['created_at'][11:16]} · {fmt_price(order_total(o))} · {status_title(o['status'], lang)}"
        for o in orders
    ]
    lines += ["", t("active_orders_hint", lang)]
    await show(call, "\n".join(lines), active_orders_kb(orders, lang))
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "order"))
async def open_order(call: CallbackQuery, callback_data: AdminCB, bot: Bot, db: Database, lang: str) -> None:
    if not await send_order_card(bot, db, call.from_user.id, callback_data.id):
        await call.answer(t("order_not_found", lang), show_alert=True)
        return
    await call.answer()


# ---------- kategoriyalar ----------


@router.callback_query(AdminCB.filter(F.action == "add_cat"))
async def add_category_start(call: CallbackQuery, state: FSMContext, bot: Bot, lang: str) -> None:
    await state.set_state(AddCategory.name)
    await bot.send_message(call.from_user.id, t("ask_cat_name", lang), reply_markup=cancel_kb(lang))
    await call.answer()


@router.message(AddCategory.name, F.text)
async def add_category_name(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    name = message.text.strip()[:40]
    await db.add_category(name)
    await state.clear()
    await message.answer(t("cat_added", lang, name=escape(name)), reply_markup=main_kb(lang, True))
    await message.answer(t("cat_added_hint", lang), reply_markup=admin_panel_kb(lang))


@router.callback_query(AdminCB.filter(F.action == "products"))
async def manage_menu(call: CallbackQuery, state: FSMContext, db: Database, lang: str) -> None:
    await state.clear()
    await show_categories(call, db, lang)
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "m_cat"))
async def manage_category(
    call: CallbackQuery, callback_data: AdminCB, state: FSMContext, db: Database, lang: str
) -> None:
    await state.clear()
    await show_category_products(call, db, callback_data.id, lang)
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "ren_cat"))
async def rename_category_start(
    call: CallbackQuery, callback_data: AdminCB, state: FSMContext, bot: Bot, db: Database, lang: str
) -> None:
    category = await db.get_category(callback_data.id)
    if not category:
        await call.answer(t("cat_not_found", lang), show_alert=True)
        return
    await state.set_state(RenameCategory.name)
    await state.update_data(category_id=category["id"])
    await bot.send_message(
        call.from_user.id, t("ask_cat_new_name", lang, name=escape(category["name"])), reply_markup=cancel_kb(lang)
    )
    await call.answer()


@router.message(RenameCategory.name, F.text)
async def rename_category_finish(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    data = await state.get_data()
    await state.clear()
    await db.rename_category(data["category_id"], message.text.strip()[:40])
    await message.answer(t("saved", lang), reply_markup=main_kb(lang, True))
    await message.answer(t("adm_panel", lang), reply_markup=admin_panel_kb(lang))


@router.callback_query(AdminCB.filter(F.action == "del_cat"))
async def delete_category_ask(call: CallbackQuery, callback_data: AdminCB, db: Database, lang: str) -> None:
    category = await db.get_category(callback_data.id)
    if not category:
        await call.answer(t("cat_not_found", lang), show_alert=True)
        return
    count = len(await db.list_products(category["id"], only_available=False))
    await show(
        call,
        t("del_cat_ask", lang, name=escape(category["name"]), n=count),
        confirm_delete_kb("del_cat_ok", "m_cat", category["id"], lang),
    )
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "del_cat_ok"))
async def delete_category(call: CallbackQuery, callback_data: AdminCB, db: Database, lang: str) -> None:
    await db.delete_category(callback_data.id)
    await call.answer(t("cat_deleted", lang))
    await show_categories(call, db, lang)


# ---------- taom qo'shish ----------


@router.callback_query(AdminCB.filter(F.action == "add_prod"))
async def add_product_start(call: CallbackQuery, db: Database, lang: str) -> None:
    categories = await db.list_categories(only_with_products=False)
    if not categories:
        await call.answer(t("add_cat_first", lang), show_alert=True)
        return
    await show(call, t("pick_cat_for_product", lang), admin_categories_kb(categories, "add_prod_cat", lang))
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "add_prod_cat"))
async def add_product_category(
    call: CallbackQuery, callback_data: AdminCB, state: FSMContext, bot: Bot, db: Database, lang: str
) -> None:
    category = await db.get_category(callback_data.id)
    if not category:
        await call.answer(t("cat_not_found", lang), show_alert=True)
        return
    await state.clear()
    await state.set_state(AddProduct.name)
    await state.update_data(category_id=category["id"])
    await bot.send_message(
        call.from_user.id, t("ask_prod_name", lang, cat=escape(category["name"])), reply_markup=cancel_kb(lang)
    )
    await call.answer()


@router.message(AddProduct.name, F.text)
async def add_product_name(message: Message, state: FSMContext, lang: str) -> None:
    await state.update_data(name=message.text.strip()[:60])
    await state.set_state(AddProduct.description)
    await message.answer(t("ask_prod_desc", lang), reply_markup=skip_cancel_kb(lang))


@router.message(AddProduct.description, F.text)
async def add_product_description(message: Message, state: FSMContext, lang: str) -> None:
    description = "" if message.text in SKIP else message.text.strip()[:500]
    await state.update_data(description=description)
    await state.set_state(AddProduct.price)
    await message.answer(
        t("ask_prod_price", lang, cur=COUNTRY.currency, example=COUNTRY.price_example), reply_markup=cancel_kb(lang)
    )


@router.message(AddProduct.price, F.text)
async def add_product_price(message: Message, state: FSMContext, lang: str) -> None:
    price = parse_price(message.text)
    if price is None:
        await message.answer(t("price_bad", lang, example=COUNTRY.price_example))
        return
    await state.update_data(price=price)
    await state.set_state(AddProduct.photo)
    await message.answer(t("ask_prod_photo", lang), reply_markup=skip_cancel_kb(lang))


@router.message(AddProduct.photo, F.photo)
async def add_product_photo(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    await finish_add_product(message, state, db, lang, photo=message.photo[-1].file_id)


@router.message(AddProduct.photo, F.text.in_(SKIP))
async def add_product_no_photo(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    await finish_add_product(message, state, db, lang, photo=None)


@router.message(AddProduct.photo)
async def add_product_photo_invalid(message: Message, lang: str) -> None:
    await message.answer(t("photo_invalid", lang))


async def finish_add_product(
    message: Message, state: FSMContext, db: Database, lang: str, photo: str | None
) -> None:
    data = await state.get_data()
    await state.clear()
    category = await db.get_category(data["category_id"])
    if not category:
        await message.answer(t("cat_gone", lang), reply_markup=main_kb(lang, True))
        return
    product_id = await db.add_product(category["id"], data["name"], data["description"], data["price"], photo)
    await message.answer(t("prod_added", lang), reply_markup=main_kb(lang, True))
    await send_product_card(message, db, product_id, lang)


# ---------- taomni boshqarish ----------


@router.callback_query(AdminCB.filter(F.action == "m_prod"))
async def manage_product(
    call: CallbackQuery, callback_data: AdminCB, state: FSMContext, db: Database, lang: str
) -> None:
    await state.clear()
    await show_product_card(call, db, callback_data.id, lang)
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "toggle"))
async def toggle_product(call: CallbackQuery, callback_data: AdminCB, db: Database, lang: str) -> None:
    await db.toggle_product(callback_data.id)
    product = await db.get_product(callback_data.id)
    if not product:
        await call.answer(t("prod_not_found", lang), show_alert=True)
        return
    await call.answer(t("shown_alert" if product["is_available"] else "hidden_alert", lang))
    await show_product_card(call, db, product["id"], lang)


EDIT_PROMPTS = {
    "price": "ask_new_price",
    "name": "ask_new_name",
    "description": "ask_new_desc",
    "photo": "ask_new_photo",
}


@router.callback_query(AdminCB.filter(F.action.in_({f"e_{field}" for field in EDIT_PROMPTS})))
async def edit_product_start(
    call: CallbackQuery, callback_data: AdminCB, state: FSMContext, bot: Bot, db: Database, lang: str
) -> None:
    product = await db.get_product(callback_data.id)
    if not product:
        await call.answer(t("prod_not_found", lang), show_alert=True)
        return
    field = callback_data.action[2:]
    await state.set_state(EditProduct.value)
    await state.update_data(product_id=product["id"], field=field)
    prompt = t(EDIT_PROMPTS[field], lang, name=escape(product["name"]), price=fmt_price(product["price"]))
    keyboard = skip_cancel_kb(lang) if field in ("description", "photo") else cancel_kb(lang)
    await bot.send_message(call.from_user.id, prompt, reply_markup=keyboard)
    await call.answer()


@router.message(EditProduct.value)
async def edit_product_finish(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    data = await state.get_data()
    field, product_id = data["field"], data["product_id"]
    skipped = message.text in SKIP if message.text else False

    if field == "price":
        value = parse_price(message.text or "")
        if value is None:
            await message.answer(t("price_bad", lang, example=COUNTRY.price_example))
            return
    elif field == "photo":
        if message.photo:
            value = message.photo[-1].file_id
        elif skipped:
            value = None
        else:
            await message.answer(t("photo_invalid", lang))
            return
    else:  # name yoki description
        if not message.text:
            await message.answer(t("text_expected", lang))
            return
        if field == "name":
            value = message.text.strip()[:60]
        else:
            value = "" if skipped else message.text.strip()[:500]

    await state.clear()
    if not await db.get_product(product_id):
        await message.answer(t("prod_not_found", lang), reply_markup=main_kb(lang, True))
        return
    await db.update_product(product_id, field, value)
    await message.answer(t("saved", lang), reply_markup=main_kb(lang, True))
    await send_product_card(message, db, product_id, lang)


@router.callback_query(AdminCB.filter(F.action == "del_prod"))
async def delete_product_ask(call: CallbackQuery, callback_data: AdminCB, db: Database, lang: str) -> None:
    product = await db.get_product(callback_data.id)
    if not product:
        await call.answer(t("prod_not_found", lang), show_alert=True)
        return
    await show(
        call,
        t("del_prod_ask", lang, name=escape(product["name"])),
        confirm_delete_kb("del_prod_ok", "m_prod", product["id"], lang),
    )
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "del_prod_ok"))
async def delete_product(call: CallbackQuery, callback_data: AdminCB, db: Database, lang: str) -> None:
    product = await db.get_product(callback_data.id)
    if not product:
        await call.answer(t("prod_not_found", lang), show_alert=True)
        return
    await db.delete_product(product["id"])
    await call.answer(t("prod_deleted", lang))
    await show_category_products(call, db, product["category_id"], lang)


# ---------- xabar tarqatish ----------


@router.callback_query(AdminCB.filter(F.action == "broadcast"))
async def broadcast_start(call: CallbackQuery, state: FSMContext, bot: Bot, lang: str) -> None:
    await state.set_state(Broadcast.message)
    await bot.send_message(call.from_user.id, t("bc_ask", lang), reply_markup=cancel_kb(lang))
    await call.answer()


@router.message(Broadcast.message)
async def broadcast_preview(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    await state.update_data(chat_id=message.chat.id, message_id=message.message_id)
    await state.set_state(Broadcast.confirm)
    users = await db.count_users()
    await message.answer(t("bc_preview", lang), reply_markup=main_kb(lang, True))
    await message.answer(t("bc_confirm", lang, n=users), reply_markup=broadcast_confirm_kb(lang))


@router.callback_query(Broadcast.confirm, AdminCB.filter(F.action == "bc_send"))
async def broadcast_send(call: CallbackQuery, state: FSMContext, bot: Bot, db: Database, lang: str) -> None:
    data = await state.get_data()
    await state.clear()
    await show(call, t("bc_sending", lang))
    await call.answer()

    sent = failed = 0
    for user_id in await db.get_all_user_ids():
        for _ in range(2):  # Telegram cheklov qo'ysa, kutib qayta urinadi
            try:
                await bot.copy_message(user_id, data["chat_id"], data["message_id"])
                sent += 1
                break
            except TelegramRetryAfter as exc:
                await asyncio.sleep(exc.retry_after)
            except TelegramAPIError:
                failed += 1
                break
        else:
            failed += 1
        await asyncio.sleep(0.05)

    logger.info("Xabar tarqatildi: %s ta yuborildi, %s ta xato", sent, failed)
    await show(call, t("bc_done", lang, sent=sent, failed=failed), back_kb(lang))


@router.callback_query(AdminCB.filter(F.action == "bc_send"))
async def broadcast_expired(call: CallbackQuery, lang: str) -> None:
    await call.answer(t("bc_expired", lang), show_alert=True)
