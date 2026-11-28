"""Buyurtma holatlari, matnlari va xodimlarga/mijozga xabar yuborish."""
from __future__ import annotations

import logging
from typing import Any, Mapping

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.types import InlineKeyboardMarkup, ReplyParameters
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.callbacks import StaffCB
from app.config import Config
from app.country import COUNTRY
from app.db import Database
from app.utils import escape, fmt_price, user_link

logger = logging.getLogger(__name__)

DELIVERY, PICKUP = "delivery", "pickup"
NEW, COOKING, READY, DELIVERING, DONE, CANCELLED = (
    "new",
    "cooking",
    "ready",
    "delivering",
    "done",
    "cancelled",
)

STATUS_TITLES = {
    NEW: "🆕 Yangi",
    COOKING: "👨‍🍳 Tayyorlanmoqda",
    READY: "✅ Tayyor",
    DELIVERING: "🚚 Yo'lda",
    DONE: "🏁 Yakunlandi",
    CANCELLED: "❌ Bekor qilingan",
}

# Xodim tugmasidagi yozuvlar
ACTION_TITLES = {
    COOKING: "👨‍🍳 Qabul qilish",
    READY: "✅ Tayyor",
    DELIVERING: "🚚 Kuryerga berildi",
    DONE: "🏁 Yakunlash",
    CANCELLED: "❌ Bekor qilish",
}

PAYMENT_TITLES = {"cash": "💵 Naqd pul", "card": "💳 Karta orqali"}


def next_statuses(order: Mapping[str, Any]) -> list[str]:
    status = order["status"]
    if status == NEW:
        return [COOKING, CANCELLED]
    if status == COOKING:
        return [READY, CANCELLED]
    if status == READY:
        return [DELIVERING] if order["delivery_type"] == DELIVERY else [DONE]
    if status == DELIVERING:
        return [DONE]
    return []


def order_total(order: Mapping[str, Any]) -> int:
    return order["items_total"] + order["delivery_price"]


# ---------- matnlar ----------


def items_text(items: list[Mapping[str, Any]]) -> str:
    return "\n".join(
        f"{i}. {escape(item['name'])} × {item['quantity']} = {fmt_price(item['price'] * item['quantity'])}"
        for i, item in enumerate(items, 1)
    )


def order_details_text(order: Mapping[str, Any], items: list[Mapping[str, Any]], for_staff: bool = False) -> str:
    is_delivery = order["delivery_type"] == DELIVERY
    lines = [f"🚚 Turi: <b>{'Yetkazib berish' if is_delivery else 'Olib ketish'}</b>"]
    if is_delivery:
        if order.get("address"):
            lines.append(f"📍 Manzil: {escape(order['address'])}")
        if order.get("latitude") is not None:
            lat, lon = order["latitude"], order["longitude"]
            if for_staff:
                lines.append(
                    f'🗺 Xarita: <a href="https://maps.google.com/?q={lat},{lon}">Google</a> | '
                    f'<a href="https://{COUNTRY.yandex_domain}/maps/?pt={lon},{lat}&z=17&l=map">Yandex</a>'
                )
            else:
                lines.append("📍 Manzil: lokatsiya yuborildi")
    lines.append(f"📞 Telefon: {escape(order['phone'])}")
    lines.append(f"💳 To'lov: {PAYMENT_TITLES.get(order['payment'], order['payment'])}")
    if order.get("comment"):
        lines.append(f"💬 Izoh: {escape(order['comment'])}")
    lines += ["", "<b>🍽 Taomlar:</b>", items_text(items), ""]
    lines.append(f"Taomlar: {fmt_price(order['items_total'])}")
    if is_delivery:
        lines.append(f"Yetkazib berish: {fmt_price(order['delivery_price'])}")
    lines.append(f"💰 <b>Jami: {fmt_price(order_total(order))}</b>")
    return "\n".join(lines)


def staff_order_text(order: Mapping[str, Any], items: list[Mapping[str, Any]]) -> str:
    customer = user_link(order["user_id"], order["customer_name"])
    if order.get("username"):
        customer += f" (@{escape(order['username'])})"
    return (
        f"🧾 <b>Buyurtma №{order['id']}</b>\n"
        f"🕒 {order['created_at'][:16]}\n"
        f"👤 Mijoz: {customer}\n"
        f"{order_details_text(order, items, for_staff=True)}\n\n"
        f"📌 Holat: <b>{STATUS_TITLES.get(order['status'], order['status'])}</b>"
    )


def customer_status_text(order: Mapping[str, Any], config: Config) -> str | None:
    number = f"№{order['id']}"
    status = order["status"]
    if status == COOKING:
        return f"👨‍🍳 Buyurtmangiz {number} qabul qilindi va tayyorlanmoqda!"
    if status == READY:
        if order["delivery_type"] == PICKUP:
            return (
                f"✅ Buyurtmangiz {number} tayyor! Kafemizdan olib ketishingiz mumkin.\n"
                f"📍 {escape(config.cafe_address)}"
            )
        return f"✅ Buyurtmangiz {number} tayyor va tez orada kuryerga topshiriladi."
    if status == DELIVERING:
        return f"🚚 Buyurtmangiz {number} yo'lda! Kuryer tez orada yetib boradi."
    if status == DONE:
        return f"🏁 Buyurtmangiz {number} yakunlandi. Yoqimli ishtaha! 😋\nBizni tanlaganingiz uchun rahmat!"
    if status == CANCELLED:
        return (
            f"❌ Afsuski, buyurtmangiz {number} bekor qilindi.\n"
            f"Savollar bo'lsa, qo'ng'iroq qiling: {escape(config.cafe_phone)}"
        )
    return None


# ---------- xodim tugmalari ----------


def staff_order_kb(order: Mapping[str, Any]) -> InlineKeyboardMarkup | None:
    statuses = next_statuses(order)
    if not statuses:
        return None
    builder = InlineKeyboardBuilder()
    for status in statuses:
        builder.button(text=ACTION_TITLES[status], callback_data=StaffCB(order_id=order["id"], status=status))
    builder.adjust(2)
    return builder.as_markup()


def staff_cancel_confirm_kb(order_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="❗️ Ha, bekor qilinsin",
        callback_data=StaffCB(order_id=order_id, status=CANCELLED, confirmed=True),
    )
    builder.button(text="⬅️ Yo'q", callback_data=StaffCB(order_id=order_id, status="back"))
    return builder.as_markup()


# ---------- yuborish ----------


async def send_order_card(bot: Bot, db: Database, chat_id: int, order_id: int) -> bool:
    """Buyurtma kartasini (holat tugmalari bilan) bitta chatga yuboradi."""
    order = await db.get_order(order_id)
    if not order:
        return False
    items = await db.get_order_items(order_id)
    try:
        message = await bot.send_message(
            chat_id, staff_order_text(order, items), reply_markup=staff_order_kb(order)
        )
        await db.add_order_message(order_id, chat_id, message.message_id)
        if order["latitude"] is not None and order["status"] not in (DONE, CANCELLED):
            await bot.send_location(
                chat_id,
                latitude=order["latitude"],
                longitude=order["longitude"],
                reply_parameters=ReplyParameters(message_id=message.message_id),
            )
        return True
    except TelegramAPIError as exc:
        logger.warning("Buyurtma #%s ni %s chatga yuborib bo'lmadi: %s", order_id, chat_id, exc)
        return False


async def send_order_to_staff(bot: Bot, db: Database, config: Config, order_id: int) -> None:
    if not config.staff_chat_ids:
        logger.warning("ADMIN_IDS va ORDERS_CHAT_ID ko'rsatilmagan — buyurtma #%s hech kimga yuborilmadi", order_id)
        return
    for chat_id in config.staff_chat_ids:
        await send_order_card(bot, db, chat_id, order_id)


async def refresh_staff_messages(bot: Bot, db: Database, order_id: int) -> None:
    """Xodimlarga yuborilgan barcha buyurtma xabarlarini yangi holat bilan yangilaydi."""
    order = await db.get_order(order_id)
    if not order:
        return
    items = await db.get_order_items(order_id)
    text = staff_order_text(order, items)
    markup = staff_order_kb(order)
    for ref in await db.get_order_messages(order_id):
        try:
            await bot.edit_message_text(
                text=text, chat_id=ref["chat_id"], message_id=ref["message_id"], reply_markup=markup
            )
        except TelegramBadRequest as exc:
            if "message is not modified" not in str(exc):
                logger.info("Buyurtma xabarini yangilab bo'lmadi: %s", exc)
        except TelegramAPIError as exc:
            logger.info("Buyurtma xabarini yangilab bo'lmadi: %s", exc)


async def notify_customer(bot: Bot, config: Config, order: Mapping[str, Any]) -> None:
    text = customer_status_text(order, config)
    if not text:
        return
    try:
        await bot.send_message(order["user_id"], text)
    except TelegramAPIError as exc:
        logger.info("Mijoz %s ga xabar yuborib bo'lmadi: %s", order["user_id"], exc)


async def notify_staff(bot: Bot, config: Config, text: str) -> None:
    for chat_id in config.staff_chat_ids:
        try:
            await bot.send_message(chat_id, text)
        except TelegramAPIError as exc:
            logger.warning("%s chatga xabar yuborib bo'lmadi: %s", chat_id, exc)
