"""Bot klaviaturalari (pastki tugmalar va inline tugmalar)."""
from __future__ import annotations

from typing import Any, Mapping

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from app.callbacks import AdminCB, CartCB, MenuCB, MyOrderCB
from app.country import COUNTRY
from app.utils import fmt_price, short

# ---------- pastki menyu tugmalari ----------
BTN_MENU = "🍽 Menyu"
BTN_CART = "🛒 Savat"
BTN_ORDERS = "📦 Buyurtmalarim"
BTN_ABOUT = "ℹ️ Biz haqimizda"
BTN_CONTACT = "📞 Aloqa"
BTN_ADMIN = "⚙️ Admin panel"

BTN_CANCEL = "❌ Bekor qilish"
BTN_SKIP = "⏭ O'tkazib yuborish"
BTN_DELIVERY = "🚚 Yetkazib berish"
BTN_PICKUP = "🏃 Olib ketish"
BTN_LOCATION = "📍 Joylashuvni yuborish"
BTN_PHONE = "📱 Raqamni yuborish"
BTN_CASH = "💵 Naqd pul"
BTN_CARD = "💳 Karta orqali"
BTN_CONFIRM = "✅ Tasdiqlash"


def main_kb(is_admin: bool = False) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text=BTN_MENU)
    builder.button(text=BTN_CART)
    builder.button(text=BTN_ORDERS)
    builder.button(text=BTN_ABOUT)
    builder.button(text=BTN_CONTACT)
    sizes = [1, 2, 2]
    if is_admin:
        builder.button(text=BTN_ADMIN)
        sizes.append(1)
    builder.adjust(*sizes)
    return builder.as_markup(resize_keyboard=True, input_field_placeholder="Bo'limni tanlang")


def _reply(rows: list[list[KeyboardButton]], placeholder: str | None = None) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, input_field_placeholder=placeholder)


def cancel_kb() -> ReplyKeyboardMarkup:
    return _reply([[KeyboardButton(text=BTN_CANCEL)]])


def skip_cancel_kb() -> ReplyKeyboardMarkup:
    return _reply([[KeyboardButton(text=BTN_SKIP)], [KeyboardButton(text=BTN_CANCEL)]])


def delivery_type_kb() -> ReplyKeyboardMarkup:
    return _reply(
        [
            [KeyboardButton(text=BTN_DELIVERY), KeyboardButton(text=BTN_PICKUP)],
            [KeyboardButton(text=BTN_CANCEL)],
        ]
    )


def location_kb() -> ReplyKeyboardMarkup:
    return _reply(
        [
            [KeyboardButton(text=BTN_LOCATION, request_location=True)],
            [KeyboardButton(text=BTN_CANCEL)],
        ],
        placeholder="Yoki manzilni yozing",
    )


def phone_kb(saved_phone: str | None = None) -> ReplyKeyboardMarkup:
    rows = [[KeyboardButton(text=BTN_PHONE, request_contact=True)]]
    if saved_phone:
        rows.insert(0, [KeyboardButton(text=saved_phone)])
    rows.append([KeyboardButton(text=BTN_CANCEL)])
    return _reply(rows, placeholder=COUNTRY.phone_example)


def payment_kb() -> ReplyKeyboardMarkup:
    return _reply(
        [
            [KeyboardButton(text=BTN_CASH), KeyboardButton(text=BTN_CARD)],
            [KeyboardButton(text=BTN_CANCEL)],
        ]
    )


def confirm_kb() -> ReplyKeyboardMarkup:
    return _reply([[KeyboardButton(text=BTN_CONFIRM)], [KeyboardButton(text=BTN_CANCEL)]])


# ---------- menyu ----------


def _cart_button() -> InlineKeyboardButton:
    return InlineKeyboardButton(text="🛒 Savat", callback_data=CartCB(action="show").pack())


def categories_kb(categories: list[Mapping[str, Any]]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in categories:
        builder.button(text=category["name"], callback_data=MenuCB(action="cat", cid=category["id"]))
    builder.adjust(2)
    builder.row(_cart_button())
    return builder.as_markup()


def products_kb(products: list[Mapping[str, Any]], category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for product in products:
        builder.button(
            text=f"{product['name']} · {fmt_price(product['price'])}",
            callback_data=MenuCB(action="prod", cid=category_id, pid=product["id"]),
        )
    builder.adjust(1)
    builder.row(
        InlineKeyboardButton(text="⬅️ Orqaga", callback_data=MenuCB(action="cats").pack()),
        _cart_button(),
    )
    return builder.as_markup()


def product_kb(product_id: int, category_id: int, qty: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="➖", callback_data=MenuCB(action="qty", cid=category_id, pid=product_id, qty=qty - 1))
    builder.button(text=f"{qty} ta", callback_data=MenuCB(action="noop"))
    builder.button(text="➕", callback_data=MenuCB(action="qty", cid=category_id, pid=product_id, qty=qty + 1))
    builder.button(
        text="🛒 Savatga qo'shish",
        callback_data=MenuCB(action="add", cid=category_id, pid=product_id, qty=qty),
    )
    builder.button(text="⬅️ Orqaga", callback_data=MenuCB(action="cat", cid=category_id))
    builder.adjust(3, 1, 1)
    return builder.as_markup()


def after_add_kb(products: list[Mapping[str, Any]], category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Buyurtma berish", callback_data=CartCB(action="checkout"))
    builder.attach(InlineKeyboardBuilder.from_markup(products_kb(products, category_id)))
    return builder.as_markup()


# ---------- savat ----------


def cart_kb(items: list[Mapping[str, Any]]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in items:
        builder.button(text="➖", callback_data=CartCB(action="dec", pid=item["product_id"]))
        builder.button(
            text=f"{short(item['name'], 18)} × {item['quantity']}",
            callback_data=CartCB(action="noop"),
        )
        builder.button(text="➕", callback_data=CartCB(action="inc", pid=item["product_id"]))
    builder.button(text="🗑 Tozalash", callback_data=CartCB(action="clear"))
    builder.button(text="🍽 Menyu", callback_data=MenuCB(action="cats"))
    builder.button(text="✅ Buyurtma berish", callback_data=CartCB(action="checkout"))
    builder.adjust(*([3] * len(items)), 2, 1)
    return builder.as_markup()


def empty_cart_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🍽 Menyuni ochish", callback_data=MenuCB(action="cats"))
    return builder.as_markup()


# ---------- mijoz buyurtmalari va aloqa ----------


def my_orders_kb(cancellable: list[Mapping[str, Any]]) -> InlineKeyboardMarkup | None:
    if not cancellable:
        return None
    builder = InlineKeyboardBuilder()
    for order in cancellable:
        builder.button(
            text=f"❌ №{order['id']} ni bekor qilish",
            callback_data=MyOrderCB(action="cancel", order_id=order["id"]),
        )
    builder.adjust(1)
    return builder.as_markup()


def feedback_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✍️ Fikr-mulohaza yozish", callback_data="feedback")
    return builder.as_markup()


# ---------- admin panel ----------


def admin_panel_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Statistika", callback_data=AdminCB(action="stats"))
    builder.button(text="🧾 Faol buyurtmalar", callback_data=AdminCB(action="orders"))
    builder.button(text="📋 Menyuni boshqarish", callback_data=AdminCB(action="products"))
    builder.button(text="➕ Taom qo'shish", callback_data=AdminCB(action="add_prod"))
    builder.button(text="➕ Kategoriya qo'shish", callback_data=AdminCB(action="add_cat"))
    builder.button(text="📢 Xabar yuborish", callback_data=AdminCB(action="broadcast"))
    builder.adjust(2, 1, 2, 1)
    return builder.as_markup()


def back_kb(action: str = "panel", item_id: int = 0, text: str = "⬅️ Orqaga") -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=text, callback_data=AdminCB(action=action, id=item_id))
    return builder.as_markup()


def admin_categories_kb(categories: list[Mapping[str, Any]], action: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in categories:
        title = category["name"]
        if "products_count" in category:
            title += f" ({category['products_count']})"
        builder.button(text=title, callback_data=AdminCB(action=action, id=category["id"]))
    builder.button(text="➕ Kategoriya qo'shish", callback_data=AdminCB(action="add_cat"))
    builder.button(text="⬅️ Orqaga", callback_data=AdminCB(action="panel"))
    builder.adjust(*([1] * len(categories)), 1, 1)
    return builder.as_markup()


def admin_products_kb(products: list[Mapping[str, Any]], category_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for product in products:
        mark = "" if product["is_available"] else "🚫 "
        builder.button(
            text=f"{mark}{product['name']} · {fmt_price(product['price'])}",
            callback_data=AdminCB(action="m_prod", id=product["id"]),
        )
    builder.button(text="➕ Taom qo'shish", callback_data=AdminCB(action="add_prod_cat", id=category_id))
    builder.button(text="🗑 Kategoriyani o'chirish", callback_data=AdminCB(action="del_cat", id=category_id))
    builder.button(text="⬅️ Orqaga", callback_data=AdminCB(action="products"))
    builder.adjust(*([1] * len(products)), 1, 1, 1)
    return builder.as_markup()


def admin_product_kb(product: Mapping[str, Any]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    toggle = "🚫 Menyudan yashirish" if product["is_available"] else "✅ Menyuga qaytarish"
    builder.button(text=toggle, callback_data=AdminCB(action="toggle", id=product["id"]))
    builder.button(text="💰 Narxni o'zgartirish", callback_data=AdminCB(action="price", id=product["id"]))
    builder.button(text="🗑 O'chirish", callback_data=AdminCB(action="del_prod", id=product["id"]))
    builder.button(text="⬅️ Orqaga", callback_data=AdminCB(action="m_cat", id=product["category_id"]))
    builder.adjust(1)
    return builder.as_markup()


def confirm_delete_kb(ok_action: str, back_action: str, item_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="❗️ Ha, o'chirilsin", callback_data=AdminCB(action=ok_action, id=item_id))
    builder.button(text="⬅️ Yo'q", callback_data=AdminCB(action=back_action, id=item_id))
    builder.adjust(1)
    return builder.as_markup()


def active_orders_kb(orders: list[Mapping[str, Any]], status_titles: Mapping[str, str]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for order in orders[:30]:
        builder.button(
            text=f"№{order['id']} — {status_titles.get(order['status'], order['status'])}",
            callback_data=AdminCB(action="order", id=order["id"]),
        )
    builder.button(text="⬅️ Orqaga", callback_data=AdminCB(action="panel"))
    builder.adjust(1)
    return builder.as_markup()


def broadcast_confirm_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Yuborish", callback_data=AdminCB(action="bc_send"))
    builder.button(text="❌ Bekor qilish", callback_data=AdminCB(action="panel"))
    builder.adjust(2)
    return builder.as_markup()
