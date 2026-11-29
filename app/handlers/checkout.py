"""Buyurtma berish: turi (yetkazish / olib ketish / kafeda) → manzil yoki kelish vaqti → telefon → to'lov → izoh → tasdiqlash."""

import logging
import re
from typing import Any

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.callbacks import CartCB
from app.config import Config
from app.country import COUNTRY
from app.db import Database
from app.keyboards import (
    arrival_kb,
    confirm_kb,
    delivery_type_kb,
    location_kb,
    main_kb,
    payment_kb,
    phone_kb,
    remote_bank_kb,
    skip_cancel_kb,
)
from app.orders import (
    AWAITING_PAYMENT,
    DELIVERY,
    DINE_IN,
    NEW,
    PICKUP,
    order_details_text,
    send_order_to_staff,
)
from app.payments import (
    NEEDS_RECEIPT,
    ON_RECEIPT,
    PREPAID,
    REMOTE,
    REMOTE_METHODS,
    REMOTE_OF_BANK,
    TITLE_KEYS,
    bank_title,
    enabled_methods,
    load_settings,
    method_from_text,
    payment_instructions,
)
from app.states import Checkout, PaymentReceipt
from app.texts import t, variants
from app.utils import fmt_price, is_open_now, normalize_phone, now_str, work_hours_text

router = Router(name="checkout")
TABLE_RE = re.compile(r"[0-9A-Za-zА-Яа-яЁёӘәҒғҚқҢңӨөҰұҮүҺһІі-]{1,8}")
logger = logging.getLogger(__name__)


async def available_cart(db: Database, user_id: int) -> tuple[list[dict[str, Any]], int]:
    items = [item for item in await db.get_cart(user_id) if item["is_available"]]
    return items, sum(item["price"] * item["quantity"] for item in items)


# ---------- 1. Boshlash ----------


@router.callback_query(CartCB.filter(F.action == "checkout"))
async def start_checkout(
    call: CallbackQuery, state: FSMContext, bot: Bot, db: Database, config: Config, lang: str
) -> None:
    items, total = await available_cart(db, call.from_user.id)
    if not items:
        await call.answer(t("nothing_to_order", lang), show_alert=True)
        return
    if total < config.min_order_amount:
        await call.answer(
            t("min_order", lang, min=fmt_price(config.min_order_amount), total=fmt_price(total)),
            show_alert=True,
        )
        return

    await state.clear()
    await state.set_state(Checkout.delivery_type)
    await bot.send_message(call.from_user.id, t("ask_delivery_type", lang), reply_markup=delivery_type_kb(lang))
    if is_open_now(config):
        await call.answer()
    else:  # kafe yopiq — buyurtma baribir qabul qilinadi, mijozni oldindan ogohlantiramiz
        await call.answer(t("closed_notice", lang, hours=work_hours_text(config, lang)), show_alert=True)


# ---------- 2. Yetkazish turi ----------


@router.message(Checkout.delivery_type, F.text.in_(variants("btn_delivery")))
async def choose_delivery(message: Message, state: FSMContext, config: Config, lang: str) -> None:
    await state.update_data(delivery_type=DELIVERY)
    await state.set_state(Checkout.address)
    price = fmt_price(config.delivery_price) if config.delivery_price else t("free", lang)
    await message.answer(t("ask_address", lang, price=price), reply_markup=location_kb(lang))


@router.message(Checkout.delivery_type, F.text.in_(variants("btn_pickup")))
async def choose_pickup(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    await state.update_data(delivery_type=PICKUP, address=None, latitude=None, longitude=None)
    await ask_phone(message, state, db, lang)


@router.message(Checkout.delivery_type, F.text.in_(variants("btn_dinein")))
async def choose_dine_in(message: Message, state: FSMContext, lang: str) -> None:
    """Kafeda o'tirib yeyish: yo'lda kelayotgan mijoz oldindan buyurtma beradi."""
    await state.update_data(delivery_type=DINE_IN, address=None, latitude=None, longitude=None, table_no=None)
    await state.set_state(Checkout.arrival)
    await message.answer(t("ask_arrival", lang), reply_markup=arrival_kb(lang))


ARRIVAL_BUTTONS = {"btn_here": 0, "btn_in_15": 15, "btn_in_30": 30, "btn_in_60": 60}


@router.message(Checkout.arrival, F.text.in_(variants(*ARRIVAL_BUTTONS)))
async def choose_arrival(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    minutes = next(value for key, value in ARRIVAL_BUTTONS.items() if message.text in variants(key))
    await state.update_data(arrive_in=minutes)
    if minutes == 0:  # allaqachon kafeda — qaysi stolda o'tirganini so'raymiz
        await state.set_state(Checkout.table)
        await message.answer(t("ask_table", lang), reply_markup=skip_cancel_kb(lang))
        return
    await ask_phone(message, state, db, lang)


@router.message(Checkout.arrival)
async def arrival_invalid(message: Message, lang: str) -> None:
    await message.answer(t("choose_button", lang), reply_markup=arrival_kb(lang))


@router.message(Checkout.table, F.text)
async def choose_table(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    if message.text in variants("btn_skip"):
        table = None
    else:
        table = message.text.strip().lstrip("№#").strip()
        if not TABLE_RE.fullmatch(table):
            await message.answer(t("table_bad", lang))
            return
    await state.update_data(table_no=table)
    await ask_phone(message, state, db, lang)


@router.message(Checkout.table)
async def table_invalid(message: Message, lang: str) -> None:
    await message.answer(t("table_bad", lang))


@router.message(Checkout.delivery_type)
async def delivery_type_invalid(message: Message, lang: str) -> None:
    await message.answer(t("choose_button", lang), reply_markup=delivery_type_kb(lang))


# ---------- 3. Manzil ----------


@router.message(Checkout.address, F.location)
async def address_location(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    await state.update_data(latitude=message.location.latitude, longitude=message.location.longitude, address=None)
    await ask_phone(message, state, db, lang)


@router.message(Checkout.address, F.text)
async def address_text(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    address = message.text.strip()
    if len(address) < 5:
        await message.answer(t("address_short", lang))
        return
    await state.update_data(address=address[:300], latitude=None, longitude=None)
    await ask_phone(message, state, db, lang)


@router.message(Checkout.address)
async def address_invalid(message: Message, lang: str) -> None:
    await message.answer(t("address_invalid", lang), reply_markup=location_kb(lang))


# ---------- 4. Telefon ----------


async def ask_phone(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    user = await db.get_user(message.from_user.id)
    await state.set_state(Checkout.phone)
    await message.answer(
        t("ask_phone", lang, example=COUNTRY.phone_example),
        reply_markup=phone_kb(lang, user["phone"] if user else None),
    )


@router.message(Checkout.phone, F.contact)
async def phone_contact(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    phone = message.contact.phone_number
    await save_phone(message, state, db, phone if phone.startswith("+") else "+" + phone, lang)


@router.message(Checkout.phone, F.text)
async def phone_text(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    phone = normalize_phone(message.text)
    if not phone:
        await message.answer(t("phone_bad", lang, example=COUNTRY.phone_example))
        return
    await save_phone(message, state, db, phone, lang)


@router.message(Checkout.phone)
async def phone_invalid(message: Message, lang: str) -> None:
    await message.answer(t("phone_invalid", lang))


async def save_phone(message: Message, state: FSMContext, db: Database, phone: str, lang: str) -> None:
    user = message.from_user
    await db.upsert_user(user.id, user.full_name, user.username)
    await db.set_user_phone(user.id, phone)
    await state.update_data(phone=phone)
    await state.set_state(Checkout.payment)
    methods = enabled_methods(await load_settings(db))
    text = t("ask_payment", lang)
    if ON_RECEIPT not in methods:  # admin naqd pulni o'chirib qo'ygan
        text += "\n\n" + t("cash_off_note", lang)
    await message.answer(text, reply_markup=payment_kb(lang, methods))


# ---------- 5. To'lov ----------


@router.message(Checkout.payment, F.text.in_(variants(*TITLE_KEYS.values())))
async def choose_payment(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    methods = enabled_methods(await load_settings(db))
    method = method_from_text(message.text)
    if method not in methods:  # admin bu usulni o'chirib qo'ygan (yoki eski tugma bosildi)
        await message.answer(t("payment_invalid", lang), reply_markup=payment_kb(lang, methods))
        return
    if method in REMOTE_METHODS:  # udalyonka: avval bank, keyin hisob yuboriladigan raqam
        await state.set_state(Checkout.remote_bank)
        await message.answer(t("ask_remote_bank", lang), reply_markup=remote_bank_kb(lang))
        return
    await state.update_data(payment=method, payment_phone=None)
    await ask_comment(message, state, lang)


@router.message(Checkout.remote_bank, F.text.in_(variants("bank_kaspi", "bank_halyk")))
async def choose_remote_bank(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    bank = "kaspi" if message.text in variants("bank_kaspi") else "halyk"
    methods = enabled_methods(await load_settings(db))
    if REMOTE not in methods:  # admin udalyonkani shu orada o'chirib qo'ydi
        await state.set_state(Checkout.payment)
        await message.answer(t("payment_invalid", lang), reply_markup=payment_kb(lang, methods))
        return
    await ask_remote_phone(message, state, REMOTE_OF_BANK[bank], lang)


@router.message(Checkout.remote_bank)
async def remote_bank_invalid(message: Message, lang: str) -> None:
    await message.answer(t("choose_button", lang), reply_markup=remote_bank_kb(lang))


async def ask_remote_phone(message: Message, state: FSMContext, method: str, lang: str) -> None:
    """Udalyonka: hisob (счёт) yuboriladigan raqamni so'raymiz."""
    await state.update_data(payment=method, payment_phone=None)
    data = await state.get_data()
    await state.set_state(Checkout.remote_phone)
    await message.answer(
        t("ask_remote_phone", lang, bank=bank_title(method, lang)), reply_markup=phone_kb(lang, data.get("phone"))
    )


@router.message(Checkout.payment)
async def payment_invalid(message: Message, db: Database, lang: str) -> None:
    methods = enabled_methods(await load_settings(db))
    await message.answer(t("payment_invalid", lang), reply_markup=payment_kb(lang, methods))


@router.message(Checkout.remote_phone, F.contact)
async def remote_phone_contact(message: Message, state: FSMContext, lang: str) -> None:
    phone = message.contact.phone_number
    await state.update_data(payment_phone=phone if phone.startswith("+") else "+" + phone)
    await ask_comment(message, state, lang)


@router.message(Checkout.remote_phone, F.text)
async def remote_phone_text(message: Message, state: FSMContext, lang: str) -> None:
    phone = normalize_phone(message.text)
    if not phone:
        await message.answer(t("phone_bad", lang, example=COUNTRY.phone_example))
        return
    await state.update_data(payment_phone=phone)
    await ask_comment(message, state, lang)


@router.message(Checkout.remote_phone)
async def remote_phone_invalid(message: Message, lang: str) -> None:
    await message.answer(t("phone_invalid", lang))


async def ask_comment(message: Message, state: FSMContext, lang: str) -> None:
    await state.set_state(Checkout.comment)
    await message.answer(t("ask_comment", lang), reply_markup=skip_cancel_kb(lang))


# ---------- 6. Izoh ----------


@router.message(Checkout.comment, F.text)
async def leave_comment(message: Message, state: FSMContext, db: Database, config: Config, lang: str) -> None:
    comment = None if message.text in variants("btn_skip") else message.text.strip()[:500]
    await state.update_data(comment=comment)

    items, items_total = await available_cart(db, message.from_user.id)
    if not items:
        await state.clear()
        await message.answer(
            t("cart_became_empty", lang),
            reply_markup=main_kb(lang, message.from_user.id in config.admin_ids),
        )
        return

    data = await state.get_data()
    preview = {
        **data,
        "items_total": items_total,
        "delivery_price": config.delivery_price if data["delivery_type"] == DELIVERY else 0,
    }
    await state.set_state(Checkout.confirm)
    text = t("check_order", lang) + "\n\n" + order_details_text(preview, items, lang)
    if data["payment"] in PREPAID:
        text += "\n\n" + t("prepay_note", lang)
    await message.answer(text, reply_markup=confirm_kb(lang))


@router.message(Checkout.comment)
async def comment_invalid(message: Message, lang: str) -> None:
    await message.answer(t("comment_invalid", lang))


# ---------- 7. Tasdiqlash ----------


@router.message(Checkout.confirm, F.text.in_(variants("btn_confirm")))
async def confirm_order(message: Message, state: FSMContext, bot: Bot, db: Database, config: Config, lang: str) -> None:
    data = await state.get_data()
    await state.clear()  # ikki marta bosilsa, ikkinchi buyurtma yaratilmasin
    user = message.from_user
    keyboard = main_kb(lang, user.id in config.admin_ids)

    after_hours = not is_open_now(config)
    items, items_total = await available_cart(db, user.id)
    if not items:
        await message.answer(t("cart_became_empty", lang), reply_markup=keyboard)
        return

    order_id = await db.create_order(
        {
            "user_id": user.id,
            "customer_name": user.full_name,
            "username": user.username,
            "delivery_type": data["delivery_type"],
            "address": data.get("address"),
            "latitude": data.get("latitude"),
            "longitude": data.get("longitude"),
            "phone": data["phone"],
            "payment": data["payment"],
            "payment_phone": data.get("payment_phone"),
            "table_no": data.get("table_no") if data["delivery_type"] == DINE_IN else None,
            "arrive_in": data.get("arrive_in") if data["delivery_type"] == DINE_IN else None,
            # oldindan to'lanadigan buyurtma to'lov tasdiqlanmaguncha tayyorlanmaydi
            "status": AWAITING_PAYMENT if data["payment"] in PREPAID else NEW,
            "comment": data.get("comment"),
            "items_total": items_total,
            "delivery_price": config.delivery_price if data["delivery_type"] == DELIVERY else 0,
            "lang": lang,  # xodimlarga buyurtma shu tilda boradi
            "after_hours": after_hours,
            "created_at": now_str(config),
        },
        items,
    )
    logger.info(
        "🆕 Yangi buyurtma №%s (mijoz %s, til: %s%s)",
        order_id,
        user.id,
        lang,
        ", kafe yopiq vaqtda" if after_hours else "",
    )
    if after_hours:  # mijozga avtomatik: kafe yopiq, uzr
        text = t("order_accepted_closed", lang, id=order_id, hours=work_hours_text(config, lang))
    else:
        text = t("order_accepted", lang, id=order_id)
    await message.answer(text, reply_markup=keyboard)
    if data["payment"] in PREPAID:  # to'lov ko'rsatmasi: raqam / QR / Kaspi hisob
        order = await db.get_order(order_id)
        instructions, photo = payment_instructions(order, await load_settings(db), lang)
        if photo:
            await message.answer_photo(photo, caption=instructions)
        else:
            await message.answer(instructions)
        if data["payment"] in NEEDS_RECEIPT:  # endi mijoz chek skrinshotini yuboradi
            await state.set_state(PaymentReceipt.waiting)
            await state.update_data(order_id=order_id)
    await send_order_to_staff(bot, db, config, order_id)


@router.message(Checkout.confirm)
async def confirm_invalid(message: Message, lang: str) -> None:
    await message.answer(t("confirm_invalid", lang), reply_markup=confirm_kb(lang))
