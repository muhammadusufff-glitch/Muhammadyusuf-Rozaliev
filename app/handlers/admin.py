"""Admin panel: statistika, menyuni boshqarish, faol buyurtmalar, xabar tarqatish."""

import asyncio
import logging
from typing import Any, Mapping

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError, TelegramBadRequest, TelegramRetryAfter
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, InputMediaPhoto, Message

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
    payment_settings_kb,
    skip_cancel_kb,
)
from app.orders import order_total, send_order_card, status_title
from app.payments import load_settings
from app.states import AddCategory, AddProduct, Broadcast, EditProduct, PaymentSetting, RenameCategory, TableQR
from app.table_qr import table_qr_png
from app.texts import DEFAULT_LANG, FLAGS, LANG_CODES, LANGUAGES, field_for, localized, t, variants
from app.utils import escape, fmt_price, normalize_phone, now_local, parse_price, show

logger = logging.getLogger(__name__)

router = Router(name="admin")
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())

SKIP = variants("btn_skip")


def translation_langs() -> list[str]:
    """Yangi taom/kategoriya qo'shishda qaysi tillardagi nomini so'rash kerak (asosiy tildan tashqari)."""
    return [code for code in COUNTRY.languages if code != DEFAULT_LANG]


def names_block(row: Mapping[str, Any], field: str) -> list[str]:
    """Nom/tavsifni har bir tilda ko'rsatadi: 🇷🇺 ... / 🇰🇿 ... / 🇺🇿 ..."""
    return [f"{FLAGS[code]} {escape(row.get(field_for(field, code)) or '—')}" for code in LANG_CODES]


def admin_product_text(product: Mapping[str, Any], category_name: str, lang: str) -> str:
    lines = [f"<b>{escape(product['name'])}</b>", "", *names_block(product, "name")]
    if any(product.get(field_for("description", code)) for code in LANG_CODES):
        lines += ["", *[f"📝 {line}" for line in names_block(product, "description")]]
    status = t("prod_in_menu" if product["is_available"] else "prod_hidden", lang)
    lines += [
        "",
        t("prod_card_cat", lang, v=escape(category_name)),
        t("price_line", lang, price=fmt_price(product["price"])),
        f"📌 {status}",
        "",
        f"<i>{t('adm_edit_hint', lang)}</i>",
    ]
    return "\n".join(lines)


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
    text = f"📂 <b>{escape(category['name'])}</b>\n" + "\n".join(names_block(category, "name")) + "\n\n"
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
    await state.update_data(name=message.text.strip()[:40], translations={}, queue=translation_langs())
    await next_category_step(message, state, db, lang)


@router.message(AddCategory.translation, F.text)
async def add_category_translation(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    data = await state.get_data()
    code, *rest = data["queue"]
    translations = dict(data["translations"])
    if message.text not in SKIP:
        translations[f"name_{code}"] = message.text.strip()[:40]
    await state.update_data(queue=rest, translations=translations)
    await next_category_step(message, state, db, lang)


async def next_category_step(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    data = await state.get_data()
    if data["queue"]:  # yana bir tildagi nomini so'raymiz
        await state.set_state(AddCategory.translation)
        await message.answer(
            t("ask_name_tr", lang, language=LANGUAGES[data["queue"][0]]), reply_markup=skip_cancel_kb(lang)
        )
        return
    await state.clear()
    await db.add_category(data["name"], data["translations"])
    await message.answer(t("cat_added", lang, name=escape(data["name"])), reply_markup=main_kb(lang, True))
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


@router.callback_query(AdminCB.filter(F.action.in_({f"ren_cat_{code}" for code in LANG_CODES})))
async def rename_category_start(
    call: CallbackQuery, callback_data: AdminCB, state: FSMContext, bot: Bot, db: Database, lang: str
) -> None:
    category = await db.get_category(callback_data.id)
    if not category:
        await call.answer(t("cat_not_found", lang), show_alert=True)
        return
    code = callback_data.action.removeprefix("ren_cat_")
    field = field_for("name", code)
    await state.set_state(RenameCategory.name)
    await state.update_data(category_id=category["id"], field=field)
    prompt = f"{LANGUAGES[code]}\n\n" + t("ask_cat_new_name", lang, name=escape(localized(category, "name", code)))
    keyboard = cancel_kb(lang) if field == "name" else skip_cancel_kb(lang)  # tarjimani o'chirish mumkin
    await bot.send_message(call.from_user.id, prompt, reply_markup=keyboard)
    await call.answer()


@router.message(RenameCategory.name, F.text)
async def rename_category_finish(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    data = await state.get_data()
    if data["field"] == "name" and message.text in SKIP:
        await message.answer(t("text_expected", lang))
        return
    await state.clear()
    value = None if message.text in SKIP else message.text.strip()[:40]
    await db.rename_category(data["category_id"], data["field"], value)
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
    await state.update_data(name=message.text.strip()[:60], translations={}, queue=translation_langs())
    await next_product_name_step(message, state, lang)


@router.message(AddProduct.translation, F.text)
async def add_product_translation(message: Message, state: FSMContext, lang: str) -> None:
    data = await state.get_data()
    code, *rest = data["queue"]
    translations = dict(data["translations"])
    if message.text not in SKIP:
        translations[f"name_{code}"] = message.text.strip()[:60]
    await state.update_data(queue=rest, translations=translations)
    await next_product_name_step(message, state, lang)


async def next_product_name_step(message: Message, state: FSMContext, lang: str) -> None:
    data = await state.get_data()
    if data["queue"]:
        await state.set_state(AddProduct.translation)
        await message.answer(
            t("ask_name_tr", lang, language=LANGUAGES[data["queue"][0]]), reply_markup=skip_cancel_kb(lang)
        )
        return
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


async def finish_add_product(message: Message, state: FSMContext, db: Database, lang: str, photo: str | None) -> None:
    data = await state.get_data()
    await state.clear()
    category = await db.get_category(data["category_id"])
    if not category:
        await message.answer(t("cat_gone", lang), reply_markup=main_kb(lang, True))
        return
    product_id = await db.add_product(
        category["id"], data["name"], data["description"], data["price"], photo, translations=data["translations"]
    )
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
    "photo": "ask_new_photo",
    "name": "ask_new_name",
    "description": "ask_new_desc",
}
# e_price, e_photo, e_name_ru, e_name_kk, e_name_uz, e_description_ru, ...
EDIT_ACTIONS = {"e_price", "e_photo"} | {f"e_{kind}_{code}" for kind in ("name", "description") for code in LANG_CODES}


def parse_edit_action(action: str) -> tuple[str, str | None]:
    """ "e_name_kk" -> ("name", "kk"); "e_price" -> ("price", None)"""
    rest = action.removeprefix("e_")
    if rest in ("price", "photo"):
        return rest, None
    kind, code = rest.rsplit("_", 1)
    return kind, code


@router.callback_query(AdminCB.filter(F.action.in_(EDIT_ACTIONS)))
async def edit_product_start(
    call: CallbackQuery, callback_data: AdminCB, state: FSMContext, bot: Bot, db: Database, lang: str
) -> None:
    product = await db.get_product(callback_data.id)
    if not product:
        await call.answer(t("prod_not_found", lang), show_alert=True)
        return
    kind, code = parse_edit_action(callback_data.action)
    field = field_for(kind, code) if code else kind
    await state.set_state(EditProduct.value)
    await state.update_data(product_id=product["id"], kind=kind, field=field)
    prompt = t(
        EDIT_PROMPTS[kind],
        lang,
        name=escape(localized(product, "name", code or lang)),
        price=fmt_price(product["price"]),
    )
    if code:
        prompt = f"{LANGUAGES[code]}\n\n{prompt}"
    can_skip = kind in ("photo", "description") or (kind == "name" and field != "name")
    await bot.send_message(
        call.from_user.id, prompt, reply_markup=skip_cancel_kb(lang) if can_skip else cancel_kb(lang)
    )
    await call.answer()


@router.message(EditProduct.value)
async def edit_product_finish(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    data = await state.get_data()
    kind, field, product_id = data["kind"], data["field"], data["product_id"]
    skipped = message.text in SKIP if message.text else False
    is_translation = field != kind  # name_kk, description_uz ...

    if kind == "price":
        value = parse_price(message.text or "")
        if value is None:
            await message.answer(t("price_bad", lang, example=COUNTRY.price_example))
            return
    elif kind == "photo":
        if message.photo:
            value = message.photo[-1].file_id
        elif skipped:
            value = None
        else:
            await message.answer(t("photo_invalid", lang))
            return
    else:  # name yoki description
        if not message.text or (skipped and kind == "name" and not is_translation):
            await message.answer(t("text_expected", lang))
            return
        limit = 60 if kind == "name" else 500
        if skipped:  # tarjimani yoki tavsifni olib tashlash
            value = None if is_translation else ""
        else:
            value = message.text.strip()[:limit]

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


# ---------- to'lov sozlamalari (perevod uchun Kaspi / Halyk raqami va ismi, udalyonka, naqd) ----------

PAY_FIELDS = {  # sozlama kaliti -> (turi, bank nomi matni)
    "kaspi_phone": ("phone", "bank_kaspi"),
    "kaspi_name": ("name", "bank_kaspi"),
    "halyk_phone": ("phone", "bank_halyk"),
    "halyk_name": ("name", "bank_halyk"),
}
PAY_TOGGLES = ("remote_enabled", "on_receipt_enabled")


def payment_settings_text(settings: Mapping[str, str], lang: str) -> str:
    not_filled = t("set_not_filled", lang)

    def account(bank: str) -> str:
        phone = settings[f"{bank}_phone"]
        if not phone:
            return f"  {t(f'bank_{bank}', lang)}: {not_filled}"
        return f"  {t(f'bank_{bank}', lang)}: <code>{escape(phone)}</code>, {escape(settings[f'{bank}_name'] or '—')}"

    remote = t("set_on" if settings["remote_enabled"] == "1" else "set_off", lang)
    cash = t("set_cash_yes" if settings["on_receipt_enabled"] == "1" else "set_cash_no", lang)
    return "\n".join(
        [
            t("pay_settings_title", lang),
            "",
            f"{t('pay_transfer_m', lang)} — {t('set_transfer_hint', lang)}",
            account("kaspi"),
            account("halyk"),
            "",
            f"{t('pay_remote', lang)}: {remote}",
            f"{t('pay_on_receipt', lang)}: {cash}",
        ]
    )


@router.callback_query(AdminCB.filter(F.action == "payments"))
async def payment_settings(call: CallbackQuery, state: FSMContext, db: Database, lang: str) -> None:
    await state.clear()
    settings = await load_settings(db)
    await show(call, payment_settings_text(settings, lang), payment_settings_kb(settings, lang))
    await call.answer()


@router.callback_query(AdminCB.filter(F.action.in_({f"pay_tg_{key}" for key in PAY_TOGGLES})))
async def toggle_payment_method(call: CallbackQuery, callback_data: AdminCB, db: Database, lang: str) -> None:
    key = callback_data.action.removeprefix("pay_tg_")
    settings = await load_settings(db)
    await db.set_setting(key, "0" if settings[key] == "1" else "1")
    settings = await load_settings(db)
    await show(call, payment_settings_text(settings, lang), payment_settings_kb(settings, lang))
    await call.answer(t("saved", lang))


@router.callback_query(AdminCB.filter(F.action.in_({f"pay_set_{key}" for key in PAY_FIELDS})))
async def edit_payment_start(
    call: CallbackQuery, callback_data: AdminCB, state: FSMContext, bot: Bot, lang: str
) -> None:
    key = callback_data.action.removeprefix("pay_set_")
    kind, title_key = PAY_FIELDS[key]
    await state.set_state(PaymentSetting.value)
    await state.update_data(key=key)
    method = t(title_key, lang)
    prompt = {
        "phone": t("ask_set_phone", lang, method=method, example=COUNTRY.phone_example),
        "name": t("ask_set_name", lang, method=method),
    }[kind]
    await bot.send_message(call.from_user.id, prompt, reply_markup=skip_cancel_kb(lang))
    await call.answer()


@router.message(PaymentSetting.value)
async def edit_payment_finish(message: Message, state: FSMContext, db: Database, lang: str) -> None:
    key = (await state.get_data())["key"]
    kind = PAY_FIELDS[key][0]
    skipped = message.text in SKIP if message.text else False
    if kind == "phone":
        value = "" if skipped else normalize_phone(message.text or "")
        if value is None:
            await message.answer(t("phone_bad", lang, example=COUNTRY.phone_example))
            return
    else:  # qabul qiluvchining ismi
        if not message.text:
            await message.answer(t("text_expected", lang))
            return
        value = "" if skipped else message.text.strip()[:60]
    await state.clear()
    await db.set_setting(key, value)  # bo'sh qiymat — bu usul mijozlarga ko'rinmaydi
    await message.answer(t("saved", lang), reply_markup=main_kb(lang, True))
    settings = await load_settings(db)
    await message.answer(payment_settings_text(settings, lang), reply_markup=payment_settings_kb(settings, lang))


# ---------- stol QR kodlari ----------

MAX_TABLES = 60


@router.callback_query(AdminCB.filter(F.action == "tables"))
async def tables_start(call: CallbackQuery, state: FSMContext, bot: Bot, config: Config, lang: str) -> None:
    await state.clear()
    await call.answer()
    if not config.site_url:  # Railway'da domen hali yaratilmagan
        await bot.send_message(call.from_user.id, t("tables_no_site", lang))
        return
    await state.set_state(TableQR.count)
    await bot.send_message(call.from_user.id, t("ask_tables", lang), reply_markup=cancel_kb(lang))


def _qr_batch(site_url: str, cafe_name: str, numbers: list[int]) -> list[bytes]:
    return [table_qr_png(site_url, str(n), cafe_name) for n in numbers]


@router.message(TableQR.count, F.text)
async def tables_make(message: Message, state: FSMContext, bot: Bot, config: Config, lang: str) -> None:
    raw = message.text.strip()
    if not raw.isdigit() or not 1 <= int(raw) <= MAX_TABLES:
        await message.answer(t("tables_bad", lang))
        return
    await state.clear()
    count = int(raw)
    await message.answer(t("tables_making", lang), reply_markup=main_kb(lang, True))
    try:
        for start in range(1, count + 1, 10):  # Telegram albomiga ko'pi bilan 10 ta rasm
            numbers = list(range(start, min(start + 10, count + 1)))
            images = await asyncio.to_thread(_qr_batch, config.site_url, config.cafe_name, numbers)
            media = [
                InputMediaPhoto(
                    media=BufferedInputFile(png, filename=f"stol_{n}.png"),
                    caption=t("qr_photo_caption", lang, n=n),
                )
                for n, png in zip(numbers, images)
            ]
            if len(media) == 1:
                await message.answer_photo(media[0].media, caption=media[0].caption)
            else:
                await bot.send_media_group(message.chat.id, media)
    except TelegramAPIError as exc:
        logger.error("Stol QR kodlarini yuborib bo'lmadi: %s", exc)
        await message.answer(t("tables_bad", lang))
        return
    await message.answer(t("tables_done", lang))


@router.message(TableQR.count)
async def tables_count_invalid(message: Message, lang: str) -> None:
    await message.answer(t("tables_bad", lang))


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
