"""Admin panel: statistika, menyuni boshqarish, faol buyurtmalar, xabar tarqatish."""
import asyncio
import logging
from typing import Any, Mapping

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError, TelegramRetryAfter
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.callbacks import AdminCB
from app.config import Config
from app.country import COUNTRY
from app.db import Database
from app.filters import IsAdmin
from app.keyboards import (
    BTN_ADMIN,
    BTN_SKIP,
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
from app.orders import STATUS_TITLES, order_total, send_order_card
from app.states import AddCategory, AddProduct, Broadcast, EditPrice
from app.utils import escape, fmt_price, now_local, parse_price, show

logger = logging.getLogger(__name__)

router = Router(name="admin")
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())

PANEL_TEXT = "⚙️ <b>Admin panel</b>\n\nKerakli bo'limni tanlang:"


def admin_product_text(product: Mapping[str, Any], category_name: str) -> str:
    status = "✅ Menyuda bor" if product["is_available"] else "🚫 Menyuda ko'rinmaydi"
    text = f"<b>{escape(product['name'])}</b>\n"
    if product["description"]:
        text += f"{escape(product['description'])}\n"
    return (
        text + f"\n📂 Kategoriya: {escape(category_name)}"
        f"\n💰 Narxi: {fmt_price(product['price'])}"
        f"\n📌 Holat: {status}"
    )


async def show_product_card(call: CallbackQuery, db: Database, product_id: int) -> None:
    product = await db.get_product(product_id)
    if not product:
        await call.answer("Taom topilmadi", show_alert=True)
        return
    category = await db.get_category(product["category_id"])
    await show(
        call,
        admin_product_text(product, category["name"] if category else "—"),
        admin_product_kb(product),
        photo=product["photo"],
    )


async def show_category_products(call: CallbackQuery, db: Database, category_id: int) -> None:
    category = await db.get_category(category_id)
    if not category:
        await show_categories(call, db)
        return
    products = await db.list_products(category_id, only_available=False)
    text = f"📂 <b>{escape(category['name'])}</b>\n\n"
    text += f"Taomlar soni: {len(products)}\n🚫 — menyuda ko'rinmaydi" if products else "Bu kategoriyada hali taom yo'q."
    await show(call, text, admin_products_kb(products, category_id))


async def show_categories(call: CallbackQuery, db: Database) -> None:
    categories = await db.list_categories(only_with_products=False)
    text = "📋 <b>Menyuni boshqarish</b>\n\nKategoriyani tanlang:" if categories else "Hali kategoriya yo'q."
    await show(call, text, admin_categories_kb(categories, action="m_cat"))


# ---------- panel ----------


@router.message(Command("admin"))
@router.message(F.text == BTN_ADMIN)
async def admin_panel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(PANEL_TEXT, reply_markup=admin_panel_kb())


@router.callback_query(AdminCB.filter(F.action == "panel"))
async def admin_panel_cb(call: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await show(call, PANEL_TEXT, admin_panel_kb())
    await call.answer()


# ---------- statistika ----------


@router.callback_query(AdminCB.filter(F.action == "stats"))
async def stats(call: CallbackQuery, db: Database, config: Config) -> None:
    now = now_local(config)
    today = await db.order_stats(since=now.strftime("%Y-%m-%d 00:00:00"))
    month = await db.order_stats(since=now.strftime("%Y-%m-01 00:00:00"))
    top = await db.top_products(since=now.strftime("%Y-%m-01 00:00:00"))
    active = await db.get_active_orders()
    users = await db.count_users()

    lines = [
        "📊 <b>Statistika</b>",
        "",
        f"<b>Bugun</b> ({now:%d.%m.%Y}):",
        f"   Buyurtmalar: {today['orders']} ta",
        f"   Tushum: {fmt_price(today['revenue'])}",
        "",
        "<b>Shu oy:</b>",
        f"   Buyurtmalar: {month['orders']} ta",
        f"   Tushum: {fmt_price(month['revenue'])}",
        "",
        f"🧾 Faol buyurtmalar: {len(active)} ta",
        f"👥 Foydalanuvchilar: {users} ta",
    ]
    if top:
        lines += ["", "🏆 <b>Oyning eng ko'p sotilgan taomlari:</b>"]
        lines += [f"{i}. {escape(row['name'])} — {row['quantity']} ta" for i, row in enumerate(top, 1)]
    lines += ["", "<i>Bekor qilingan buyurtmalar hisobga olinmaydi.</i>"]
    await show(call, "\n".join(lines), back_kb())
    await call.answer()


# ---------- faol buyurtmalar ----------


@router.callback_query(AdminCB.filter(F.action == "orders"))
async def active_orders(call: CallbackQuery, db: Database) -> None:
    orders = await db.get_active_orders()
    if not orders:
        await show(call, "✅ Hozir faol buyurtmalar yo'q.", back_kb())
        await call.answer()
        return
    lines = ["🧾 <b>Faol buyurtmalar:</b>", ""]
    lines += [
        f"№{o['id']} · {o['created_at'][11:16]} · {fmt_price(order_total(o))} · {STATUS_TITLES[o['status']]}"
        for o in orders
    ]
    lines += ["", "Batafsil ko'rish va holatni o'zgartirish uchun buyurtmani tanlang:"]
    await show(call, "\n".join(lines), active_orders_kb(orders, STATUS_TITLES))
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "order"))
async def open_order(call: CallbackQuery, callback_data: AdminCB, bot: Bot, db: Database) -> None:
    if not await send_order_card(bot, db, call.message.chat.id, callback_data.id):
        await call.answer("Buyurtma topilmadi", show_alert=True)
        return
    await call.answer()


# ---------- kategoriyalar ----------


@router.callback_query(AdminCB.filter(F.action == "add_cat"))
async def add_category_start(call: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AddCategory.name)
    await call.message.answer(
        "Yangi kategoriya nomini yozing.\n<i>Masalan: 🍕 Pitsalar</i>", reply_markup=cancel_kb()
    )
    await call.answer()


@router.message(AddCategory.name, F.text)
async def add_category_name(message: Message, state: FSMContext, db: Database) -> None:
    name = message.text.strip()[:40]
    await db.add_category(name)
    await state.clear()
    await message.answer(f"✅ «{escape(name)}» kategoriyasi qo'shildi.", reply_markup=main_kb(True))
    await message.answer(
        "Endi bu kategoriyaga taom qo'shing: «➕ Taom qo'shish».", reply_markup=admin_panel_kb()
    )


@router.callback_query(AdminCB.filter(F.action == "products"))
async def manage_menu(call: CallbackQuery, state: FSMContext, db: Database) -> None:
    await state.clear()
    await show_categories(call, db)
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "m_cat"))
async def manage_category(call: CallbackQuery, callback_data: AdminCB, state: FSMContext, db: Database) -> None:
    await state.clear()
    await show_category_products(call, db, callback_data.id)
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "del_cat"))
async def delete_category_ask(call: CallbackQuery, callback_data: AdminCB, db: Database) -> None:
    category = await db.get_category(callback_data.id)
    if not category:
        await call.answer("Kategoriya topilmadi", show_alert=True)
        return
    count = len(await db.list_products(category["id"], only_available=False))
    await show(
        call,
        f"🗑 «{escape(category['name'])}» kategoriyasi va undagi {count} ta taom o'chiriladi.\n\n"
        "Ishonchingiz komilmi?",
        confirm_delete_kb("del_cat_ok", "m_cat", category["id"]),
    )
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "del_cat_ok"))
async def delete_category(call: CallbackQuery, callback_data: AdminCB, db: Database) -> None:
    await db.delete_category(callback_data.id)
    await call.answer("Kategoriya o'chirildi")
    await show_categories(call, db)


# ---------- taom qo'shish ----------


@router.callback_query(AdminCB.filter(F.action == "add_prod"))
async def add_product_start(call: CallbackQuery, db: Database) -> None:
    categories = await db.list_categories(only_with_products=False)
    if not categories:
        await call.answer("Avval kategoriya qo'shing", show_alert=True)
        return
    await show(call, "➕ Taom qaysi kategoriyaga qo'shiladi?", admin_categories_kb(categories, action="add_prod_cat"))
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "add_prod_cat"))
async def add_product_category(call: CallbackQuery, callback_data: AdminCB, state: FSMContext, db: Database) -> None:
    category = await db.get_category(callback_data.id)
    if not category:
        await call.answer("Kategoriya topilmadi", show_alert=True)
        return
    await state.clear()
    await state.set_state(AddProduct.name)
    await state.update_data(category_id=category["id"])
    await call.message.answer(
        f"📂 {escape(category['name'])}\n\n1/4. Taom nomini yozing:", reply_markup=cancel_kb()
    )
    await call.answer()


@router.message(AddProduct.name, F.text)
async def add_product_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text.strip()[:60])
    await state.set_state(AddProduct.description)
    await message.answer(
        "2/4. Taom tavsifini yozing (tarkibi, hajmi) yoki o'tkazib yuboring:",
        reply_markup=skip_cancel_kb(),
    )


@router.message(AddProduct.description, F.text)
async def add_product_description(message: Message, state: FSMContext) -> None:
    description = "" if message.text == BTN_SKIP else message.text.strip()[:500]
    await state.update_data(description=description)
    await state.set_state(AddProduct.price)
    await message.answer(f"3/4. 💰 Narxini yozing ({COUNTRY.currency}), faqat raqam bilan.\n<i>Masalan: {COUNTRY.price_example}</i>", reply_markup=cancel_kb())


@router.message(AddProduct.price, F.text)
async def add_product_price(message: Message, state: FSMContext) -> None:
    price = parse_price(message.text)
    if price is None:
        await message.answer(f"❗️ Narx noto'g'ri. Faqat raqam yozing, masalan: <b>{COUNTRY.price_example}</b>")
        return
    await state.update_data(price=price)
    await state.set_state(AddProduct.photo)
    await message.answer("4/4. 📷 Taom rasmini yuboring yoki o'tkazib yuboring:", reply_markup=skip_cancel_kb())


@router.message(AddProduct.photo, F.photo)
async def add_product_photo(message: Message, state: FSMContext, db: Database) -> None:
    await finish_add_product(message, state, db, photo=message.photo[-1].file_id)


@router.message(AddProduct.photo, F.text == BTN_SKIP)
async def add_product_no_photo(message: Message, state: FSMContext, db: Database) -> None:
    await finish_add_product(message, state, db, photo=None)


@router.message(AddProduct.photo)
async def add_product_photo_invalid(message: Message) -> None:
    await message.answer("Iltimos, rasm yuboring yoki «⏭ O'tkazib yuborish» ni bosing.")


async def finish_add_product(message: Message, state: FSMContext, db: Database, photo: str | None) -> None:
    data = await state.get_data()
    await state.clear()
    category = await db.get_category(data["category_id"])
    if not category:
        await message.answer("❗️ Kategoriya o'chirilgan. Taom saqlanmadi.", reply_markup=main_kb(True))
        return
    product_id = await db.add_product(category["id"], data["name"], data["description"], data["price"], photo)
    product = await db.get_product(product_id)
    await message.answer("✅ Taom menyuga qo'shildi!", reply_markup=main_kb(True))
    text = admin_product_text(product, category["name"])
    if photo:
        await message.answer_photo(photo, caption=text, reply_markup=admin_product_kb(product))
    else:
        await message.answer(text, reply_markup=admin_product_kb(product))


# ---------- taomni boshqarish ----------


@router.callback_query(AdminCB.filter(F.action == "m_prod"))
async def manage_product(call: CallbackQuery, callback_data: AdminCB, state: FSMContext, db: Database) -> None:
    await state.clear()
    await show_product_card(call, db, callback_data.id)
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "toggle"))
async def toggle_product(call: CallbackQuery, callback_data: AdminCB, db: Database) -> None:
    await db.toggle_product(callback_data.id)
    product = await db.get_product(callback_data.id)
    if not product:
        await call.answer("Taom topilmadi", show_alert=True)
        return
    await call.answer("Menyuga qaytarildi" if product["is_available"] else "Menyudan yashirildi")
    await show_product_card(call, db, product["id"])


@router.callback_query(AdminCB.filter(F.action == "price"))
async def edit_price_start(call: CallbackQuery, callback_data: AdminCB, state: FSMContext, db: Database) -> None:
    product = await db.get_product(callback_data.id)
    if not product:
        await call.answer("Taom topilmadi", show_alert=True)
        return
    await state.set_state(EditPrice.price)
    await state.update_data(product_id=product["id"])
    await call.message.answer(
        f"«{escape(product['name'])}» — hozirgi narxi: {fmt_price(product['price'])}\n\n"
        "Yangi narxni yozing:",
        reply_markup=cancel_kb(),
    )
    await call.answer()


@router.message(EditPrice.price, F.text)
async def edit_price_finish(message: Message, state: FSMContext, db: Database) -> None:
    price = parse_price(message.text)
    if price is None:
        await message.answer(f"❗️ Narx noto'g'ri. Faqat raqam yozing, masalan: <b>{COUNTRY.price_example}</b>")
        return
    data = await state.get_data()
    await state.clear()
    product = await db.get_product(data["product_id"])
    if not product:
        await message.answer("Taom topilmadi.", reply_markup=main_kb(True))
        return
    await db.update_product_price(product["id"], price)
    await message.answer(
        f"✅ «{escape(product['name'])}» narxi {fmt_price(price)} qilib o'zgartirildi.",
        reply_markup=main_kb(True),
    )
    await message.answer(PANEL_TEXT, reply_markup=admin_panel_kb())


@router.callback_query(AdminCB.filter(F.action == "del_prod"))
async def delete_product_ask(call: CallbackQuery, callback_data: AdminCB, db: Database) -> None:
    product = await db.get_product(callback_data.id)
    if not product:
        await call.answer("Taom topilmadi", show_alert=True)
        return
    await show(
        call,
        f"🗑 «{escape(product['name'])}» menyudan butunlay o'chirilsinmi?\n\n"
        "<i>Vaqtincha olib qo'ymoqchi bo'lsangiz, «🚫 Menyudan yashirish» dan foydalaning.</i>",
        confirm_delete_kb("del_prod_ok", "m_prod", product["id"]),
    )
    await call.answer()


@router.callback_query(AdminCB.filter(F.action == "del_prod_ok"))
async def delete_product(call: CallbackQuery, callback_data: AdminCB, db: Database) -> None:
    product = await db.get_product(callback_data.id)
    if not product:
        await call.answer("Taom topilmadi", show_alert=True)
        return
    await db.delete_product(product["id"])
    await call.answer("Taom o'chirildi")
    await show_category_products(call, db, product["category_id"])


# ---------- xabar tarqatish ----------


@router.callback_query(AdminCB.filter(F.action == "broadcast"))
async def broadcast_start(call: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(Broadcast.message)
    await call.message.answer(
        "📢 Barcha foydalanuvchilarga yuboriladigan xabarni yuboring.\n"
        "Matn, rasm, video — istalgan turdagi xabar bo'lishi mumkin.",
        reply_markup=cancel_kb(),
    )
    await call.answer()


@router.message(Broadcast.message)
async def broadcast_preview(message: Message, state: FSMContext, db: Database) -> None:
    await state.update_data(chat_id=message.chat.id, message_id=message.message_id)
    await state.set_state(Broadcast.confirm)
    users = await db.count_users()
    await message.answer("👆 Xabar shu ko'rinishda yuboriladi.", reply_markup=main_kb(True))
    await message.answer(f"{users} ta foydalanuvchiga yuborilsinmi?", reply_markup=broadcast_confirm_kb())


@router.callback_query(Broadcast.confirm, AdminCB.filter(F.action == "bc_send"))
async def broadcast_send(call: CallbackQuery, state: FSMContext, bot: Bot, db: Database) -> None:
    data = await state.get_data()
    await state.clear()
    await show(call, "⏳ Yuborilmoqda...")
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
    await show(
        call,
        f"✅ Xabar tarqatildi.\n\nYuborildi: {sent} ta\nYetib bormadi: {failed} ta (botni bloklaganlar)",
        back_kb(),
    )


@router.callback_query(AdminCB.filter(F.action == "bc_send"))
async def broadcast_expired(call: CallbackQuery) -> None:
    await call.answer("Bu xabar allaqachon yuborilgan yoki bekor qilingan", show_alert=True)
