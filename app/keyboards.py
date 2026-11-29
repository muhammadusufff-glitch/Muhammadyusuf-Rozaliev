"""Bot klaviaturalari (pastki tugmalar va inline tugmalar). Har biri `lang` tilida chiziladi."""
from __future__ import annotations

from typing import Any, Mapping

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from app.callbacks import AdminCB, CartCB, LangCB, MenuCB, MyOrderCB, PayChoiceCB
from app.country import COUNTRY
from app.payments import TITLE_KEYS, expand_remote, payment_buttons
from app.texts import FLAGS, LANG_CODES, LANGUAGES, language_choices, localized, t
from app.utils import fmt_price, short

# ---------- pastki (reply) klaviaturalar ----------


def main_kb(lang: str, is_admin: bool = False) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    for key in ("btn_menu", "btn_cart", "btn_orders", "btn_about", "btn_contact", "btn_lang"):
        builder.button(text=t(key, lang))
    sizes = [1, 2, 2, 1]
    if is_admin:
        builder.button(text=t("btn_admin", lang))
        sizes = [1, 2, 2, 2]
    builder.adjust(*sizes)
    return builder.as_markup(resize_keyboard=True, input_field_placeholder=t("ph_main", lang))


def _reply(rows: list[list[KeyboardButton]], placeholder: str | None = None) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, input_field_placeholder=placeholder)


def _btn(key: str, lang: str, **kwargs: Any) -> KeyboardButton:
    return KeyboardButton(text=t(key, lang), **kwargs)


def cancel_kb(lang: str) -> ReplyKeyboardMarkup:
    return _reply([[_btn("btn_cancel", lang)]])


def skip_cancel_kb(lang: str) -> ReplyKeyboardMarkup:
    return _reply([[_btn("btn_skip", lang)], [_btn("btn_cancel", lang)]])


def delivery_type_kb(lang: str) -> ReplyKeyboardMarkup:
    return _reply(
        [[_btn("btn_delivery", lang), _btn("btn_pickup", lang)], [_btn("btn_dinein", lang)], [_btn("btn_cancel", lang)]]
    )


def arrival_kb(lang: str) -> ReplyKeyboardMarkup:
    """Kafeda yeyish: qachon keladi."""
    return _reply(
        [
            [_btn("btn_here", lang)],
            [_btn("btn_in_15", lang), _btn("btn_in_30", lang), _btn("btn_in_60", lang)],
            [_btn("btn_cancel", lang)],
        ]
    )


def location_kb(lang: str) -> ReplyKeyboardMarkup:
    return _reply(
        [[_btn("btn_location", lang, request_location=True)], [_btn("btn_cancel", lang)]],
        placeholder=t("ph_address", lang),
    )


def phone_kb(lang: str, saved_phone: str | None = None) -> ReplyKeyboardMarkup:
    rows = [[_btn("btn_phone", lang, request_contact=True)]]
    if saved_phone:
        rows.insert(0, [KeyboardButton(text=saved_phone)])
    rows.append([_btn("btn_cancel", lang)])
    return _reply(rows, placeholder=COUNTRY.phone_example)


def payment_kb(lang: str, methods: list[str]) -> ReplyKeyboardMarkup:
    """To'lov usullari — faqat admin sozlagan (yoqilgan) usullar."""
    rows = [[KeyboardButton(text=t(key, lang))] for key in payment_buttons(methods)]
    rows.append([_btn("btn_cancel", lang)])
    return _reply(rows)


def remote_bank_kb(lang: str) -> ReplyKeyboardMarkup:
    """Udalyonka: hisob qaysi bankdan yuborilsin — Kaspi yoki Halyk (Народный)."""
    return _reply([[_btn("bank_kaspi", lang), _btn("bank_halyk", lang)], [_btn("btn_cancel", lang)]])


def pay_choice_kb(order_id: int, methods: list[str], lang: str) -> InlineKeyboardMarkup:
    """Naqd qabul qilinmaganda: onlayn to'lov usullari (udalyonka — Kaspi va Halyk alohida)."""
    builder = InlineKeyboardBuilder()
    for method in expand_remote(methods):
        builder.button(text=t(TITLE_KEYS[method], lang), callback_data=PayChoiceCB(order_id=order_id, method=method))
    builder.adjust(1)
    return builder.as_markup()


def i_paid_kb(order_id: int, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("ib_i_paid", lang), callback_data=MyOrderCB(action="paid", order_id=order_id))
    return builder.as_markup()


def confirm_kb(lang: str) -> ReplyKeyboardMarkup:
    return _reply([[_btn("btn_confirm", lang)], [_btn("btn_cancel", lang)]])


def language_kb(is_admin: bool = False) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for code in language_choices(is_admin):
        builder.button(text=LANGUAGES[code], callback_data=LangCB(code=code))
    builder.adjust(1)
    return builder.as_markup()


# ---------- menyu ----------


def _inline(text: str, callback_data: Any) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=callback_data.pack())


def categories_kb(categories: list[Mapping[str, Any]], lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in categories:
        builder.button(
            text=localized(category, "name", lang), callback_data=MenuCB(action="cat", cid=category["id"])
        )
    builder.adjust(2)
    builder.row(_inline(t("btn_cart", lang), CartCB(action="show")))
    return builder.as_markup()


def products_kb(products: list[Mapping[str, Any]], category_id: int, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for product in products:
        builder.button(
            text=f"{localized(product, 'name', lang)} · {fmt_price(product['price'])}",
            callback_data=MenuCB(action="prod", cid=category_id, pid=product["id"]),
        )
    builder.adjust(1)
    builder.row(
        _inline(t("ib_back", lang), MenuCB(action="cats")),
        _inline(t("btn_cart", lang), CartCB(action="show")),
    )
    return builder.as_markup()


def product_kb(product_id: int, category_id: int, qty: int, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="➖", callback_data=MenuCB(action="qty", cid=category_id, pid=product_id, qty=qty - 1))
    builder.button(text=t("ib_qty", lang, qty=qty), callback_data=MenuCB(action="noop"))
    builder.button(text="➕", callback_data=MenuCB(action="qty", cid=category_id, pid=product_id, qty=qty + 1))
    builder.button(
        text=t("ib_add_to_cart", lang),
        callback_data=MenuCB(action="add", cid=category_id, pid=product_id, qty=qty),
    )
    builder.button(text=t("ib_back", lang), callback_data=MenuCB(action="cat", cid=category_id))
    builder.adjust(3, 1, 1)
    return builder.as_markup()


def after_add_kb(products: list[Mapping[str, Any]], category_id: int, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("ib_checkout", lang), callback_data=CartCB(action="checkout"))
    builder.attach(InlineKeyboardBuilder.from_markup(products_kb(products, category_id, lang)))
    return builder.as_markup()


# ---------- savat ----------


def cart_kb(items: list[Mapping[str, Any]], lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in items:
        builder.button(text="➖", callback_data=CartCB(action="dec", pid=item["product_id"]))
        builder.button(
            text=f"{short(localized(item, 'name', lang), 18)} × {item['quantity']}",
            callback_data=CartCB(action="noop"),
        )
        builder.button(text="➕", callback_data=CartCB(action="inc", pid=item["product_id"]))
    builder.button(text=t("ib_clear", lang), callback_data=CartCB(action="clear"))
    builder.button(text=t("btn_menu", lang), callback_data=MenuCB(action="cats"))
    builder.button(text=t("ib_checkout", lang), callback_data=CartCB(action="checkout"))
    builder.adjust(*([3] * len(items)), 2, 1)
    return builder.as_markup()


def empty_cart_kb(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("ib_open_menu", lang), callback_data=MenuCB(action="cats"))
    return builder.as_markup()


# ---------- mijoz buyurtmalari va aloqa ----------


def my_orders_kb(
    cancellable: list[Mapping[str, Any]], lang: str, unpaid: list[Mapping[str, Any]] | None = None
) -> InlineKeyboardMarkup | None:
    if not cancellable and not unpaid:
        return None
    builder = InlineKeyboardBuilder()
    for order in unpaid or []:  # to'lanmagan buyurtma: ko'rsatmani qayta olish va chek yuborish
        builder.button(
            text=t("ib_pay_order", lang, id=order["id"]),
            callback_data=MyOrderCB(action="pay", order_id=order["id"]),
        )
    for order in cancellable:
        builder.button(
            text=t("ib_cancel_order", lang, id=order["id"]),
            callback_data=MyOrderCB(action="cancel", order_id=order["id"]),
        )
    builder.adjust(1)
    return builder.as_markup()


def feedback_kb(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("ib_feedback", lang), callback_data="feedback")
    return builder.as_markup()


# ---------- admin panel ----------


def admin_panel_kb(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, action in (
        ("adm_stats", "stats"),
        ("adm_orders", "orders"),
        ("adm_menu", "products"),
        ("adm_add_prod", "add_prod"),
        ("adm_add_cat", "add_cat"),
        ("adm_broadcast", "broadcast"),
        ("adm_payments", "payments"),
        ("adm_tables", "tables"),
    ):
        builder.button(text=t(key, lang), callback_data=AdminCB(action=action))
    builder.adjust(2, 1, 2, 1, 1, 1)
    return builder.as_markup()


def back_kb(lang: str, action: str = "panel", item_id: int = 0) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("ib_back", lang), callback_data=AdminCB(action=action, id=item_id))
    return builder.as_markup()


def admin_categories_kb(categories: list[Mapping[str, Any]], action: str, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for category in categories:
        title = category["name"]
        if "products_count" in category:
            title += f" ({category['products_count']})"
        builder.button(text=title, callback_data=AdminCB(action=action, id=category["id"]))
    builder.button(text=t("adm_add_cat", lang), callback_data=AdminCB(action="add_cat"))
    builder.button(text=t("ib_back", lang), callback_data=AdminCB(action="panel"))
    builder.adjust(*([1] * len(categories)), 1, 1)
    return builder.as_markup()


def admin_products_kb(products: list[Mapping[str, Any]], category_id: int, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for product in products:
        mark = "" if product["is_available"] else "🚫 "
        builder.button(
            text=f"{mark}{product['name']} · {fmt_price(product['price'])}",
            callback_data=AdminCB(action="m_prod", id=product["id"]),
        )
    builder.button(text=t("adm_add_prod", lang), callback_data=AdminCB(action="add_prod_cat", id=category_id))
    for code in LANG_CODES:
        builder.button(
            text=f"{t('adm_rename', lang)} {FLAGS[code]}", callback_data=AdminCB(action=f"ren_cat_{code}", id=category_id)
        )
    builder.button(text=t("adm_del_cat", lang), callback_data=AdminCB(action="del_cat", id=category_id))
    builder.button(text=t("ib_back", lang), callback_data=AdminCB(action="products"))
    builder.adjust(*([1] * len(products)), 1, len(LANG_CODES), 1, 1)
    return builder.as_markup()


def admin_product_kb(product: Mapping[str, Any], lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    pid = product["id"]
    builder.button(
        text=t("adm_hide" if product["is_available"] else "adm_show", lang),
        callback_data=AdminCB(action="toggle", id=pid),
    )
    builder.button(text=t("adm_price", lang), callback_data=AdminCB(action="e_price", id=pid))
    builder.button(text=t("adm_photo", lang), callback_data=AdminCB(action="e_photo", id=pid))
    for code in LANG_CODES:  # nomini har bir tilda o'zgartirish
        builder.button(text=f"✏️ {FLAGS[code]}", callback_data=AdminCB(action=f"e_name_{code}", id=pid))
    for code in LANG_CODES:  # tavsifini har bir tilda o'zgartirish
        builder.button(text=f"📝 {FLAGS[code]}", callback_data=AdminCB(action=f"e_description_{code}", id=pid))
    builder.button(text=t("adm_delete", lang), callback_data=AdminCB(action="del_prod", id=pid))
    builder.button(text=t("ib_back", lang), callback_data=AdminCB(action="m_cat", id=product["category_id"]))
    builder.adjust(1, 2, len(LANG_CODES), len(LANG_CODES), 1, 1)
    return builder.as_markup()


def confirm_delete_kb(ok_action: str, back_action: str, item_id: int, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("adm_yes_delete", lang), callback_data=AdminCB(action=ok_action, id=item_id))
    builder.button(text=t("adm_no", lang), callback_data=AdminCB(action=back_action, id=item_id))
    builder.adjust(1)
    return builder.as_markup()


def active_orders_kb(orders: list[Mapping[str, Any]], lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for order in orders[:30]:
        builder.button(
            text=f"№{order['id']} — {t('st_' + order['status'], lang)}",
            callback_data=AdminCB(action="order", id=order["id"]),
        )
    builder.button(text=t("ib_back", lang), callback_data=AdminCB(action="panel"))
    builder.adjust(1)
    return builder.as_markup()


def broadcast_confirm_kb(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=t("adm_send", lang), callback_data=AdminCB(action="bc_send"))
    builder.button(text=t("btn_cancel", lang), callback_data=AdminCB(action="panel"))
    builder.adjust(2)
    return builder.as_markup()


def payment_settings_kb(settings: Mapping[str, str], lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text=f"🔴 Kaspi · {t('set_phone', lang)}", callback_data=AdminCB(action="pay_set_kaspi_phone"))
    builder.button(text=f"🔴 Kaspi · {t('set_name', lang)}", callback_data=AdminCB(action="pay_set_kaspi_name"))
    builder.button(text=f"🟢 Halyk · {t('set_phone', lang)}", callback_data=AdminCB(action="pay_set_halyk_phone"))
    builder.button(text=f"🟢 Halyk · {t('set_name', lang)}", callback_data=AdminCB(action="pay_set_halyk_name"))
    on, off = t("set_on", lang), t("set_off", lang)
    builder.button(
        text=f"{t('pay_remote', lang)}: {on if settings['remote_enabled'] == '1' else off}",
        callback_data=AdminCB(action="pay_tg_remote_enabled"),
    )
    cash = t("set_cash_yes" if settings["on_receipt_enabled"] == "1" else "set_cash_no", lang)
    builder.button(text=f"💵 {cash}", callback_data=AdminCB(action="pay_tg_on_receipt_enabled"))
    builder.button(text=t("ib_back", lang), callback_data=AdminCB(action="panel"))
    builder.adjust(2, 2, 1, 1, 1)
    return builder.as_markup()
