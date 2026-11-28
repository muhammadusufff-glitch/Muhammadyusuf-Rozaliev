"""Buyurtma berish: yetkazish turi → manzil → telefon → to'lov → izoh → tasdiqlash."""
from typing import Any

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from app.callbacks import CartCB
from app.config import Config
from app.country import COUNTRY
from app.db import Database
from app.keyboards import (
    BTN_CARD,
    BTN_CASH,
    BTN_CONFIRM,
    BTN_DELIVERY,
    BTN_PICKUP,
    BTN_SKIP,
    confirm_kb,
    delivery_type_kb,
    location_kb,
    main_kb,
    payment_kb,
    phone_kb,
    skip_cancel_kb,
)
from app.orders import DELIVERY, PICKUP, order_details_text, send_order_to_staff
from app.states import Checkout
from app.utils import fmt_price, is_open_now, normalize_phone, now_str

router = Router(name="checkout")


async def available_cart(db: Database, user_id: int) -> tuple[list[dict[str, Any]], int]:
    items = [item for item in await db.get_cart(user_id) if item["is_available"]]
    return items, sum(item["price"] * item["quantity"] for item in items)


def closed_text(config: Config) -> str:
    return f"😴 Kechirasiz, hozir ishlamayapmiz.\nIsh vaqtimiz: {config.work_hours_text}"


# ---------- 1. Boshlash ----------


@router.callback_query(CartCB.filter(F.action == "checkout"))
async def start_checkout(call: CallbackQuery, state: FSMContext, db: Database, config: Config) -> None:
    if not is_open_now(config):
        await call.answer(closed_text(config), show_alert=True)
        return
    items, total = await available_cart(db, call.from_user.id)
    if not items:
        await call.answer("Savatda buyurtma qilish mumkin bo'lgan taom yo'q", show_alert=True)
        return
    if total < config.min_order_amount:
        await call.answer(
            f"Minimal buyurtma summasi — {fmt_price(config.min_order_amount)}.\n"
            f"Savatda: {fmt_price(total)}",
            show_alert=True,
        )
        return

    await state.clear()
    await state.set_state(Checkout.delivery_type)
    await call.message.answer("🚚 Buyurtmani qanday olmoqchisiz?", reply_markup=delivery_type_kb())
    await call.answer()


# ---------- 2. Yetkazish turi ----------


@router.message(Checkout.delivery_type, F.text == BTN_DELIVERY)
async def choose_delivery(message: Message, state: FSMContext, config: Config) -> None:
    await state.update_data(delivery_type=DELIVERY)
    await state.set_state(Checkout.address)
    price = fmt_price(config.delivery_price) if config.delivery_price else "bepul"
    await message.answer(
        f"📍 Yetkazib berish manzilini yuboring (yetkazish narxi: {price}).\n\n"
        "«📍 Joylashuvni yuborish» tugmasini bosing yoki manzilni yozing.\n"
        "<i>Masalan: Navoiy ko'chasi, 12-uy, 34-xonadon</i>",
        reply_markup=location_kb(),
    )


@router.message(Checkout.delivery_type, F.text == BTN_PICKUP)
async def choose_pickup(message: Message, state: FSMContext, db: Database) -> None:
    await state.update_data(delivery_type=PICKUP, address=None, latitude=None, longitude=None)
    await ask_phone(message, state, db)


@router.message(Checkout.delivery_type)
async def delivery_type_invalid(message: Message) -> None:
    await message.answer("Iltimos, quyidagi tugmalardan birini tanlang 👇", reply_markup=delivery_type_kb())


# ---------- 3. Manzil ----------


@router.message(Checkout.address, F.location)
async def address_location(message: Message, state: FSMContext, db: Database) -> None:
    await state.update_data(
        latitude=message.location.latitude, longitude=message.location.longitude, address=None
    )
    await ask_phone(message, state, db)


@router.message(Checkout.address, F.text)
async def address_text(message: Message, state: FSMContext, db: Database) -> None:
    address = message.text.strip()
    if len(address) < 5:
        await message.answer("Manzil juda qisqa. Iltimos, to'liqroq yozing yoki joylashuvni yuboring.")
        return
    await state.update_data(address=address[:300], latitude=None, longitude=None)
    await ask_phone(message, state, db)


@router.message(Checkout.address)
async def address_invalid(message: Message) -> None:
    await message.answer("Iltimos, joylashuvni yuboring yoki manzilni matn ko'rinishida yozing.", reply_markup=location_kb())


# ---------- 4. Telefon ----------


async def ask_phone(message: Message, state: FSMContext, db: Database) -> None:
    user = await db.get_user(message.from_user.id)
    await state.set_state(Checkout.phone)
    await message.answer(
        "📱 Telefon raqamingizni yuboring.\n\n"
        f"«📱 Raqamni yuborish» tugmasini bosing yoki yozing.\n<i>Masalan: {COUNTRY.phone_example}</i>",
        reply_markup=phone_kb(user["phone"] if user else None),
    )


@router.message(Checkout.phone, F.contact)
async def phone_contact(message: Message, state: FSMContext, db: Database) -> None:
    phone = message.contact.phone_number
    await save_phone(message, state, db, phone if phone.startswith("+") else "+" + phone)


@router.message(Checkout.phone, F.text)
async def phone_text(message: Message, state: FSMContext, db: Database) -> None:
    phone = normalize_phone(message.text)
    if not phone:
        await message.answer(f"❗️ Raqam noto'g'ri ko'rinishda. Masalan: <b>{COUNTRY.phone_example}</b>")
        return
    await save_phone(message, state, db, phone)


@router.message(Checkout.phone)
async def phone_invalid(message: Message) -> None:
    await message.answer("Iltimos, telefon raqamingizni yuboring.")


async def save_phone(message: Message, state: FSMContext, db: Database, phone: str) -> None:
    user = message.from_user
    await db.upsert_user(user.id, user.full_name, user.username)
    await db.set_user_phone(user.id, phone)
    await state.update_data(phone=phone)
    await state.set_state(Checkout.payment)
    await message.answer("💳 To'lov usulini tanlang:", reply_markup=payment_kb())


# ---------- 5. To'lov ----------


@router.message(Checkout.payment, F.text.in_({BTN_CASH, BTN_CARD}))
async def choose_payment(message: Message, state: FSMContext) -> None:
    await state.update_data(payment="cash" if message.text == BTN_CASH else "card")
    await state.set_state(Checkout.comment)
    await message.answer(
        "💬 Buyurtmaga izoh qoldirasizmi?\n<i>Masalan: «piyozsiz», «domofon 25», «qaytimga 100 000»</i>\n\n"
        "Yozing yoki «⏭ O'tkazib yuborish» tugmasini bosing.",
        reply_markup=skip_cancel_kb(),
    )


@router.message(Checkout.payment)
async def payment_invalid(message: Message) -> None:
    await message.answer("Iltimos, to'lov usulini tanlang 👇", reply_markup=payment_kb())


# ---------- 6. Izoh ----------


@router.message(Checkout.comment, F.text)
async def leave_comment(message: Message, state: FSMContext, db: Database, config: Config) -> None:
    comment = None if message.text == BTN_SKIP else message.text.strip()[:500]
    await state.update_data(comment=comment)

    items, items_total = await available_cart(db, message.from_user.id)
    if not items:
        await state.clear()
        await message.answer(
            "🛒 Savatingiz bo'sh qoldi. Iltimos, menyudan taom tanlang.",
            reply_markup=main_kb(message.from_user.id in config.admin_ids),
        )
        return

    data = await state.get_data()
    preview = {
        **data,
        "items_total": items_total,
        "delivery_price": config.delivery_price if data["delivery_type"] == DELIVERY else 0,
    }
    await state.set_state(Checkout.confirm)
    await message.answer(
        "📝 <b>Buyurtmangizni tekshiring:</b>\n\n" + order_details_text(preview, items),
        reply_markup=confirm_kb(),
    )


@router.message(Checkout.comment)
async def comment_invalid(message: Message) -> None:
    await message.answer("Izohni matn ko'rinishida yozing yoki «⏭ O'tkazib yuborish» ni bosing.")


# ---------- 7. Tasdiqlash ----------


@router.message(Checkout.confirm, F.text == BTN_CONFIRM)
async def confirm_order(message: Message, state: FSMContext, bot: Bot, db: Database, config: Config) -> None:
    data = await state.get_data()
    await state.clear()  # ikki marta bosilsa, ikkinchi buyurtma yaratilmasin
    user = message.from_user
    keyboard = main_kb(user.id in config.admin_ids)

    if not is_open_now(config):
        await message.answer(closed_text(config), reply_markup=keyboard)
        return
    items, items_total = await available_cart(db, user.id)
    if not items:
        await message.answer("🛒 Savatingiz bo'sh. Iltimos, menyudan taom tanlang.", reply_markup=keyboard)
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
            "comment": data.get("comment"),
            "items_total": items_total,
            "delivery_price": config.delivery_price if data["delivery_type"] == DELIVERY else 0,
            "created_at": now_str(config),
        },
        items,
    )
    await message.answer(
        f"🎉 <b>Buyurtmangiz qabul qilindi!</b>\n\n"
        f"Buyurtma raqami: <b>№{order_id}</b>\n"
        "Tez orada operatorimiz buyurtmani tasdiqlaydi. "
        "Holat o'zgarganda sizga xabar beramiz 🔔",
        reply_markup=keyboard,
    )
    await send_order_to_staff(bot, db, config, order_id)


@router.message(Checkout.confirm)
async def confirm_invalid(message: Message) -> None:
    await message.answer("Buyurtmani tasdiqlang yoki bekor qiling 👇", reply_markup=confirm_kb())
