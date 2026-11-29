"""Buyurtma holatlari, matnlari va xodimlarga/mijozga xabar yuborish.

Buyurtma xodimlarga mijoz buyurtma bergan tilda keladi (ruscha yoki qozoqcha).
Kartadagi 🇷🇺 / 🇰🇿 / 🇺🇿 tugmalari bilan kassir uni boshqa tilga o'gira oladi.
Mijozga xabarlar u tanlagan tilda yuboriladi.
"""

from __future__ import annotations

import html
import logging
import re
from datetime import datetime, timedelta
from typing import Any, Mapping

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest
from aiogram.types import InlineKeyboardMarkup, InputFile, Message, ReplyParameters
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.callbacks import StaffCB, TranslateCB
from app.config import Config
from app.country import COUNTRY
from app.db import Database
from app.keyboards import i_paid_kb, pay_choice_kb
from app.payments import ON_RECEIPT, PREPAID, REMOTE_METHODS, bank_title, enabled_methods, load_settings, payment_title
from app.texts import DEFAULT_LANG, LANG_CODES, LANGUAGES, TRANSLATE_LABELS, localized, t
from app.utils import escape, fmt_price, user_link

logger = logging.getLogger(__name__)

DELIVERY, PICKUP, DINE_IN = "delivery", "pickup", "dinein"  # dinein — kafeda o'tirib yeyish
ARRIVAL_CHOICES = (0, 15, 30, 60)  # kafeda yeyish: necha daqiqada keladi (0 — allaqachon kafeda)
TYPE_TITLES = {DELIVERY: "type_delivery", PICKUP: "type_pickup", DINE_IN: "type_dinein"}
NEW, COOKING, READY, DELIVERING, DONE, CANCELLED = (
    "new",
    "cooking",
    "ready",
    "delivering",
    "done",
    "cancelled",
)
AWAITING_PAYMENT = "awaiting_payment"  # oldindan to'lov kutilmoqda — hali tayyorlanmaydi
INVOICE_SENT = "invoice"  # xodim tugmasi: udalyonka hisobi yuborildi (holat emas)
CASH_REFUSED = "nocash"  # xodim tugmasi: bu buyurtma uchun naqd qabul qilinmaydi (holat emas)
CUSTOMER_CANCELLABLE = (NEW, AWAITING_PAYMENT)


def next_statuses(order: Mapping[str, Any]) -> list[str]:
    status = order["status"]
    if status in (NEW, AWAITING_PAYMENT):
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


def status_title(status: str, lang: str) -> str:
    return t(f"st_{status}", lang)


def order_lang(order: Mapping[str, Any]) -> str:
    """Mijoz buyurtma bergan til — xodimlarga karta shu tilda boradi."""
    return order.get("lang") or DEFAULT_LANG


async def chat_lang(db: Database, chat_id: int) -> str:
    """Shaxsiy chat uchun foydalanuvchi tanlagan til, guruh uchun standart til."""
    if chat_id > 0:
        return await db.get_user_lang(chat_id) or DEFAULT_LANG
    return DEFAULT_LANG


# ---------- matnlar ----------


def items_text(items: list[Mapping[str, Any]], lang: str) -> str:
    return "\n".join(
        f"{i}. {escape(localized(item, 'name', lang))} × {item['quantity']} = "
        f"{fmt_price(item['price'] * item['quantity'])}"
        for i, item in enumerate(items, 1)
    )


def arrival_text(order: Mapping[str, Any], lang: str) -> str:
    """ "уже в кафе" yoki "через 30 мин (~13:45)" — vaqt buyurtma berilgan paytdan hisoblanadi."""
    minutes = int(order.get("arrive_in") or 0)
    if not minutes:
        return t("arrive_here", lang)
    clock = ""
    try:
        clock = (datetime.strptime(order["created_at"][:16], "%Y-%m-%d %H:%M") + timedelta(minutes=minutes)).strftime(
            "%H:%M"
        )
    except (KeyError, TypeError, ValueError):  # hali yaratilmagan buyurtma (tasdiqlashdan oldingi ko'rinish)
        pass
    return t("arrive_in", lang, n=minutes) + (f" (~{clock})" if clock else "")


def order_details_text(
    order: Mapping[str, Any], items: list[Mapping[str, Any]], lang: str, for_staff: bool = False
) -> str:
    is_delivery = order["delivery_type"] == DELIVERY
    lines = [t("od_type", lang, v=t(TYPE_TITLES.get(order["delivery_type"], "type_pickup"), lang))]
    if order["delivery_type"] == DINE_IN:
        if order.get("table_no"):
            lines.append(t("od_table", lang, v=escape(str(order["table_no"]))))
        if order.get("arrive_in") is not None:
            lines.append(t("od_arrival", lang, v=arrival_text(order, lang)))
    if is_delivery:
        if order.get("address"):
            lines.append(t("about_address", lang, v=escape(order["address"])))
        if order.get("latitude") is not None:
            lat, lon = order["latitude"], order["longitude"]
            if for_staff:
                links = (
                    f'<a href="https://maps.google.com/?q={lat},{lon}">Google</a> | '
                    f'<a href="https://{COUNTRY.yandex_domain}/maps/?pt={lon},{lat}&amp;z=17&amp;l=map">Yandex</a> | '
                    f'<a href="https://2gis.kz/geo/{lon},{lat}">2GIS</a>'
                )
                lines.append(t("od_map", lang, v=links))
            else:
                lines.append(t("od_location_sent", lang))
    lines.append(t("about_phone", lang, v=escape(order["phone"])))
    payment = payment_title(order["payment"], lang)
    if for_staff and order["payment"] in PREPAID:
        payment += " — " + t("od_pay_done" if order.get("paid") else "od_pay_wait", lang)
    lines.append(t("od_payment", lang, v=payment))
    if for_staff and order["payment"] in REMOTE_METHODS and order.get("payment_phone"):
        bank = bank_title(order["payment"], lang)
        lines.append(t("od_remote_phone", lang, bank=bank, v=escape(order["payment_phone"])))
        if not order.get("paid"):
            lines.append(t("od_invoice_sent" if order.get("invoice_sent") else "od_invoice_wait", lang))
    if for_staff and order["payment"] == ON_RECEIPT and order.get("status") == AWAITING_PAYMENT:
        lines.append(t("od_cash_refused", lang))
    if for_staff and order.get("receipt_file_id"):
        lines.append(t("od_receipt", lang))
    if order.get("comment"):
        lines.append(t("od_comment", lang, v=escape(order["comment"])))
    lines += ["", t("od_items", lang), items_text(items, lang), ""]
    lines.append(t("od_items_total", lang, v=fmt_price(order["items_total"])))
    if is_delivery:
        lines.append(t("od_delivery", lang, v=fmt_price(order["delivery_price"])))
    lines.append(t("total", lang, v=fmt_price(order_total(order))))
    return "\n".join(lines)


def is_web_order(order: Mapping[str, Any]) -> bool:
    """Buyurtma saytdan kelganmi (mijozning Telegram akkaunti yo'q)."""
    return order.get("source") == "web"


def staff_order_text(order: Mapping[str, Any], items: list[Mapping[str, Any]], lang: str) -> str:
    if is_web_order(order):
        customer = f"{escape(order['customer_name'])} · {t('staff_from_site', lang)}"
    else:
        customer = user_link(order["user_id"], order["customer_name"])
    if order.get("username"):
        customer += f" (@{escape(order['username'])})"
    return (
        f"{t('staff_order_title', lang, id=order['id'])}\n"
        + (f"{t('staff_after_hours', lang)}\n" if order.get("after_hours") else "")
        + f"🕒 {order['created_at'][:16]}\n"
        f"{t('staff_customer', lang, v=customer)}\n"
        f"{t('staff_customer_lang', lang, v=LANGUAGES[order_lang(order)])}\n"
        f"{order_details_text(order, items, lang, for_staff=True)}\n\n"
        f"{t('staff_status', lang, v=status_title(order['status'], lang))}"
    )


def customer_status_text(order: Mapping[str, Any], config: Config, lang: str) -> str | None:
    status, order_id = order["status"], order["id"]
    if status == COOKING:
        if order["payment"] == ON_RECEIPT:
            return t("n_cash_cooking", lang, id=order_id)  # naqd qabul qilindi — tayyorlanmoqda
        if order.get("paid") and order["payment"] in PREPAID:
            return t("n_paid_cooking", lang, id=order_id)  # to'lov tasdiqlandi — tayyorlash boshlandi
        return t("n_cooking", lang, id=order_id)
    if status == READY:
        if order["delivery_type"] == DINE_IN:
            return t("n_ready_dinein", lang, id=order_id)
        if order["delivery_type"] == PICKUP:
            return t("n_ready_pickup", lang, id=order_id, address=escape(config.cafe_address))
        return t("n_ready_delivery", lang, id=order_id)
    if status == DELIVERING:
        return t("n_delivering", lang, id=order_id)
    if status == DONE:
        return t("n_done", lang, id=order_id)
    if status == CANCELLED:
        return t("n_cancelled", lang, id=order_id, phone=escape(config.cafe_phone))
    return None


# ---------- xodim tugmalari ----------


def staff_order_kb(order: Mapping[str, Any], lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    statuses = next_statuses(order)
    actions = []  # (matn kaliti, tugma qiymati)
    awaiting = order["status"] == AWAITING_PAYMENT
    if awaiting and order["payment"] in REMOTE_METHODS and not order.get("invoice_sent"):
        actions.append(("act_invoice", INVOICE_SENT))  # udalyonka: avval hisob yuboriladi
    for status in statuses:
        key = f"act_{status}"
        if awaiting and status == COOKING:
            key = "act_paid"
        elif order["status"] == NEW and order["payment"] == ON_RECEIPT and status == COOKING:
            key = "act_cash_ok"
        actions.append((key, status))
        if key == "act_cash_ok" and order.get("source") != "web":  # saytdagi mijozga xabar yuborib bo'lmaydi
            actions.append(("act_cash_no", CASH_REFUSED))
    for key, status in actions:
        builder.button(text=t(key, lang), callback_data=StaffCB(order_id=order["id"], status=status))
    # Tarjima: kartani boshqa tilda ko'rsatish
    others = [code for code in LANG_CODES if code != lang]
    for code in others:
        builder.button(text=TRANSLATE_LABELS[code], callback_data=TranslateCB(order_id=order["id"], lang=code))
    builder.adjust(*([2] * ((len(actions) + 1) // 2)), len(others))
    return builder.as_markup()


def staff_cancel_confirm_kb(order_id: int, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text=t("act_cancel_confirm", lang),
        callback_data=StaffCB(order_id=order_id, status=CANCELLED, confirmed=True),
    )
    builder.button(text=t("adm_no", lang), callback_data=StaffCB(order_id=order_id, status="back"))
    return builder.as_markup()


# ---------- yuborish ----------


def _plain(text: str) -> str:
    """HTML belgilarisiz oddiy matn (Telegram HTML'ni qabul qilmasa, zaxira variant)."""
    return html.unescape(re.sub(r"<[^>]+>", "", text))


async def _send_card(bot: Bot, chat_id: int, text: str, markup: InlineKeyboardMarkup) -> Message:
    try:
        return await bot.send_message(chat_id, text, reply_markup=markup)
    except TelegramBadRequest as exc:
        if "parse" not in str(exc).lower() and "entit" not in str(exc).lower():
            raise
        logger.warning("Buyurtma kartasi HTML xatosi (%s) — oddiy matn bilan yuborilmoqda", exc)
        return await bot.send_message(chat_id, _plain(text), reply_markup=markup, parse_mode=None)


async def _edit_card(bot: Bot, chat_id: int, message_id: int, text: str, markup: InlineKeyboardMarkup) -> None:
    try:
        await bot.edit_message_text(text=text, chat_id=chat_id, message_id=message_id, reply_markup=markup)
    except TelegramBadRequest as exc:
        error = str(exc).lower()
        if "message is not modified" in error:
            return
        if "parse" in error or "entit" in error:
            await bot.edit_message_text(
                text=_plain(text), chat_id=chat_id, message_id=message_id, reply_markup=markup, parse_mode=None
            )
            return
        raise


async def send_order_card(bot: Bot, db: Database, chat_id: int, order_id: int) -> bool:
    """Buyurtma kartasini (holat va tarjima tugmalari bilan) mijoz tilida bitta chatga yuboradi."""
    order = await db.get_order(order_id)
    if not order:
        return False
    items = await db.get_order_items(order_id)
    lang = order_lang(order)
    try:
        message = await _send_card(bot, chat_id, staff_order_text(order, items, lang), staff_order_kb(order, lang))
    except TelegramAPIError as exc:
        logger.error(
            "❌ Buyurtma №%s chat %s ga YETIB BORMADI: %s (Admin botga /start bosganmi? ADMIN_IDS to'g'ri yozilganmi?)",
            order_id,
            chat_id,
            exc,
        )
        return False
    await db.add_order_message(order_id, chat_id, message.message_id, lang)
    logger.info("✅ Buyurtma №%s chat %s ga yuborildi", order_id, chat_id)
    if order["latitude"] is not None and order["status"] not in (DONE, CANCELLED):
        try:
            await bot.send_location(
                chat_id,
                latitude=order["latitude"],
                longitude=order["longitude"],
                reply_parameters=ReplyParameters(message_id=message.message_id),
            )
        except TelegramAPIError as exc:
            logger.warning("Buyurtma №%s lokatsiyasini yuborib bo'lmadi: %s", order_id, exc)
    return True


async def send_order_to_staff(bot: Bot, db: Database, config: Config, order_id: int) -> int:
    """Yangi buyurtmani xodimlarga yuboradi. Nechta chatga yetib borganini qaytaradi."""
    if not config.staff_chat_ids:
        logger.error(
            "❌ ADMIN_IDS ham, ORDERS_CHAT_ID ham ko'rsatilmagan — buyurtma №%s hech kimga yuborilmadi", order_id
        )
        return 0
    delivered = 0
    for chat_id in config.staff_chat_ids:
        delivered += await send_order_card(bot, db, chat_id, order_id)
    return delivered


async def refresh_staff_messages(bot: Bot, db: Database, order_id: int) -> None:
    """Xodimlarga yuborilgan barcha buyurtma xabarlarini yangi holat bilan yangilaydi."""
    order = await db.get_order(order_id)
    if not order:
        return
    items = await db.get_order_items(order_id)
    for ref in await db.get_order_messages(order_id):
        lang = ref["lang"] or order_lang(order)
        try:
            await _edit_card(
                bot,
                ref["chat_id"],
                ref["message_id"],
                staff_order_text(order, items, lang),
                staff_order_kb(order, lang),
            )
        except TelegramAPIError as exc:
            logger.info("Buyurtma xabarini yangilab bo'lmadi: %s", exc)


async def notify_customer(bot: Bot, db: Database, config: Config, order: Mapping[str, Any]) -> None:
    if is_web_order(order):  # saytdagi mijoz holatni sahifada ko'radi
        return
    lang = await chat_lang(db, order["user_id"])
    text = customer_status_text(order, config, lang)
    if not text:
        return
    try:
        await bot.send_message(order["user_id"], text)
    except TelegramAPIError as exc:
        logger.info("Mijoz %s ga xabar yuborib bo'lmadi: %s", order["user_id"], exc)


async def translate_order_card(bot: Bot, db: Database, order_id: int, chat_id: int, message_id: int, lang: str) -> bool:
    """Kassir tugmani bosganda buyurtma kartasini boshqa tilga o'giradi."""
    order = await db.get_order(order_id)
    if not order:
        return False
    items = await db.get_order_items(order_id)
    await db.set_order_message_lang(order_id, chat_id, message_id, lang)
    try:
        await _edit_card(bot, chat_id, message_id, staff_order_text(order, items, lang), staff_order_kb(order, lang))
    except TelegramAPIError as exc:
        logger.info("Buyurtmani tarjima qilib bo'lmadi: %s", exc)
    return True


async def send_receipt_to_staff(
    bot: Bot, db: Database, config: Config, order: Mapping[str, Any], file_id: str | InputFile, is_photo: bool
) -> str | None:
    """Mijoz yuborgan to'lov chekini xodimlarga "✅ To'lov olindi" tugmasi bilan yuboradi.

    `file_id` — Telegram fayli yoki saytdan yuklangan fayl (InputFile). Telegram'dagi fayl id sini qaytaradi.
    """
    lang = order_lang(order)
    caption = t(
        "staff_receipt",
        lang,
        id=order["id"],
        method=payment_title(order["payment"], lang),
        total=fmt_price(order_total(order)),
    )
    builder = InlineKeyboardBuilder()
    if order["status"] == AWAITING_PAYMENT:
        builder.button(text=t("act_paid", lang), callback_data=StaffCB(order_id=order["id"], status=COOKING))
    markup = builder.as_markup() if order["status"] == AWAITING_PAYMENT else None
    sent_id = file_id if isinstance(file_id, str) else None
    for chat_id in config.staff_chat_ids:
        try:
            if is_photo:
                message = await bot.send_photo(chat_id, sent_id or file_id, caption=caption, reply_markup=markup)
                sent_id = sent_id or (message.photo[-1].file_id if message.photo else None)
            else:
                message = await bot.send_document(chat_id, sent_id or file_id, caption=caption, reply_markup=markup)
                sent_id = sent_id or (message.document.file_id if message.document else None)
            logger.info("🧾 Buyurtma №%s cheki chat %s ga yuborildi", order["id"], chat_id)
        except TelegramAPIError as exc:
            logger.error("❌ Buyurtma №%s chekini chat %s ga yuborib bo'lmadi: %s", order["id"], chat_id, exc)
    return sent_id


def _paid_button_kb(order: Mapping[str, Any], lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("act_paid", lang), callback_data=StaffCB(order_id=order["id"], status=COOKING))
    return builder.as_markup()


async def notify_invoice_sent(bot: Bot, db: Database, order: Mapping[str, Any]) -> None:
    """Admin "📤 Hisob yuborildi" ni bosganda mijozga: to'lang va chek yuboring / "✅ To'ladim"."""
    if is_web_order(order):  # saytdagi mijoz bu xabarni sahifada ko'radi
        return
    lang = await chat_lang(db, order["user_id"])
    text = t(
        "n_invoice_sent",
        lang,
        id=order["id"],
        bank=bank_title(order["payment"], lang),
        phone=escape(order.get("payment_phone") or order["phone"]),
        total=fmt_price(order_total(order)),
    )
    try:
        await bot.send_message(order["user_id"], text, reply_markup=i_paid_kb(order["id"], lang))
    except TelegramAPIError as exc:
        logger.info("Mijoz %s ga hisob haqida xabar yuborib bo'lmadi: %s", order["user_id"], exc)


async def ask_online_payment(bot: Bot, db: Database, order: Mapping[str, Any]) -> None:
    """Admin naqd pulni qabul qilmasa: mijozga uzr va onlayn to'lov usullari."""
    if is_web_order(order):
        return
    lang = await chat_lang(db, order["user_id"])
    methods = enabled_methods(await load_settings(db), online_only=True)
    text = t("n_cash_refused", lang, id=order["id"])
    if not methods:
        text += "\n\n📞 " + escape(order.get("phone") or "")
    try:
        await bot.send_message(
            order["user_id"], text, reply_markup=pay_choice_kb(order["id"], methods, lang) if methods else None
        )
    except TelegramAPIError as exc:
        logger.info("Mijoz %s ga xabar yuborib bo'lmadi: %s", order["user_id"], exc)


async def notify_staff_order(
    bot: Bot, config: Config, order: Mapping[str, Any], key: str, with_paid_button: bool = False
) -> None:
    """Xodimlarga buyurtma haqida qisqa xabar (mijoz to'laganini aytdi, to'lov usulini tanladi)."""
    lang = order_lang(order)
    text = t(
        key,
        lang,
        id=order["id"],
        method=payment_title(order["payment"], lang),
        total=fmt_price(order_total(order)),
    )
    markup = _paid_button_kb(order, lang) if with_paid_button and order["status"] == AWAITING_PAYMENT else None
    for chat_id in config.staff_chat_ids:
        try:
            await bot.send_message(chat_id, text, reply_markup=markup)
        except TelegramAPIError as exc:
            logger.warning("%s chatga xabar yuborib bo'lmadi: %s", chat_id, exc)


async def notify_staff(bot: Bot, config: Config, key: str, lang: str, **kwargs: Any) -> None:
    """Xodimlarga mijoz bilan bog'liq xabarni (fikr, bekor qilish) mijoz tilida yuboradi."""
    for chat_id in config.staff_chat_ids:
        try:
            await bot.send_message(chat_id, t(key, lang, **kwargs))
        except TelegramAPIError as exc:
            logger.warning("%s chatga xabar yuborib bo'lmadi: %s", chat_id, exc)
