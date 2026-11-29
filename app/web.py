"""Kafe sayti: menyu, savat va buyurtma — bot bilan bitta bazada.

Sayt bot bilan birga ishga tushadi (python bot.py) va o'sha bazadan foydalanadi:
admin botda menyuni o'zgartirsa, saytda ham darhol o'zgaradi. Saytdan kelgan buyurtma
xodimlarga botdagi buyurtma kabi karta bo'lib keladi, holat tugmalari ham o'sha.
Mijoz buyurtma holatini sayt sahifasida kuzatib boradi.

To'lov usullari botdagi "💳 To'lov sozlamalari" dan olinadi (perevod, udalyonka, naqd).
Oldindan to'lanadigan buyurtma "to'lov kutilmoqda" holatida turadi: mijoz saytda kafe
raqamlarini ko'radi (yoki udalyonka hisobini kutadi), chek yuboradi yoki "To'ladim" ni bosadi,
xodim esa "✅ To'lov olindi — tayyorlash" ni bosadi.

Sahifa fayllari `web/` papkasida (index.html, style.css, app.js, rasmlar).
"""
from __future__ import annotations

import asyncio
import hashlib
import html
import json
import logging
import re
import secrets
import time
from collections import OrderedDict, defaultdict, deque
from pathlib import Path
from typing import Any

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from aiogram.types import BufferedInputFile
from aiohttp import ClientError, ClientSession, ClientTimeout, web

from app.config import Config
from app.country import COUNTRY
from app.db import MAX_QUANTITY, Database
from app.orders import (
    ARRIVAL_CHOICES,
    AWAITING_PAYMENT,
    DELIVERY,
    DINE_IN,
    NEW,
    PICKUP,
    notify_staff_order,
    order_total,
    refresh_staff_messages,
    send_order_to_staff,
    send_receipt_to_staff,
)
from app.payments import (
    BANKS,
    KASPI_QR,
    REMOTE,
    REMOTE_OF_BANK,
    ON_RECEIPT,
    PREPAID,
    REMOTE_METHODS,
    bank_title,
    enabled_methods,
    load_settings,
    payment_title,
    transfer_accounts,
)
from app.texts import DEFAULT_LANG, LANG_CODES, localized, t
from app.utils import is_open_now, normalize_phone, now_str

logger = logging.getLogger(__name__)

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
EMOJI_PREFIX = re.compile(r"^([^\w\s(«\"']+)\s+(.+)$")
TABLE_RE = re.compile(r"[0-9A-Za-zА-Яа-яЁёӘәҒғҚқҢңӨөҰұҮүҺһІі-]{1,8}")

# Bitta manzildan (IP) ko'pi bilan shuncha buyurtma, shuncha soniya ichida — spamdan himoya
ORDER_LIMIT, ORDER_WINDOW = 5, 600
MAX_ORDER_LINES = 50
PHOTO_CACHE_SIZE = 300
RECEIPT_MAX_BYTES = 10 * 1024 * 1024
RECEIPTS_PER_ORDER = 3
PAID_CLAIM_INTERVAL = 120  # "To'ladim" xabari xodimlarga shu soniyada ko'pi bilan bir marta boradi
PHOTO_TYPES = {"image/jpeg", "image/png", "image/webp"}
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"

DB_KEY = web.AppKey("db", Database)
CONFIG_KEY = web.AppKey("config", Config)
BOT_KEY = web.AppKey("bot", Bot)
STATE_KEY = web.AppKey("state", dict)


# ---------- yordamchilar ----------


def split_emoji(name: str) -> tuple[str, str]:
    """ "🌯 Донеры" -> ("🌯", "Донеры")"""
    match = EMOJI_PREFIX.match(name.strip())
    return (match.group(1), match.group(2)) if match else ("", name.strip())


def site_languages() -> list[str]:
    """Avval mamlakat tillari (KZ: ruscha, qozoqcha), keyin qolganlari."""
    return list(COUNTRY.languages) + [code for code in LANG_CODES if code not in COUNTRY.languages]


def file_version(file_id: str) -> str:
    return hashlib.sha1(file_id.encode()).hexdigest()[:10]


def client_ip(request: web.Request) -> str:
    # Railway va boshqa hostinglarda haqiqiy IP X-Forwarded-For sarlavhasida keladi
    forwarded = request.headers.get("X-Forwarded-For", "")
    return forwarded.split(",")[0].strip() or request.remote or "?"


def error(code: str, status: int = 400, **extra: Any) -> web.Response:
    return web.json_response({"error": code, **extra}, status=status)


def all_langs(func: Any) -> dict[str, str]:
    return {lang: func(lang) for lang in LANG_CODES}


def product_json(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "price": row["price"],
        "names": {lang: localized(row, "name", lang) for lang in LANG_CODES},
        "descriptions": {lang: localized(row, "description", lang) for lang in LANG_CODES},
        "photo": f"/api/photo/{row['id']}?v={file_version(row['photo'])}" if row.get("photo") else None,
    }


def payment_kind(method: str) -> str:
    if method in REMOTE_METHODS:
        return "remote"
    if method == KASPI_QR:
        return "qr"
    if method == ON_RECEIPT:
        return "cash"
    return "transfer"  # perevod (eski buyurtmalarda — Kaspi yoki Halyk o'tkazma)


def payment_json(method: str) -> dict[str, Any]:
    item = {
        "id": method,
        "kind": payment_kind(method),
        "prepaid": method in PREPAID,
        "titles": all_langs(lambda lang: payment_title(method, lang)),
    }
    if method in REMOTE_METHODS:  # udalyonka: mijoz bankni tanlaydi
        item["banks"] = [
            {"id": bank, "titles": all_langs(lambda lang, bank=bank: bank_title(bank, lang))} for bank in BANKS
        ]
    return item


async def telegram_file(app: web.Application, file_id: str) -> bytes | None:
    """Telegram'da saqlangan rasmni (taom rasmi, Kaspi QR) yuklab oladi va xotirada saqlaydi."""
    cache: OrderedDict[str, bytes] = app[STATE_KEY]["photos"]
    content = cache.get(file_id)
    if content is not None:
        cache.move_to_end(file_id)
        return content
    bot = app[BOT_KEY]
    try:
        file = await bot.get_file(file_id)
        buffer = await bot.download_file(file.file_path)
    except TelegramAPIError as exc:
        logger.warning("Rasmni Telegram'dan olib bo'lmadi: %s", exc)
        return None
    content = buffer.read()
    cache[file_id] = content
    while len(cache) > PHOTO_CACHE_SIZE:
        cache.popitem(last=False)
    return content


def image_response(content: bytes) -> web.Response:
    return web.Response(body=content, content_type="image/jpeg", headers={"Cache-Control": "public, max-age=86400"})


async def order_for_customer(request: web.Request) -> dict[str, Any] | None:
    """Saytdagi buyurtmani faqat to'g'ri kalit bilan qaytaradi."""
    try:
        order_id = int(request.match_info["order_id"])
    except ValueError:
        return None
    order = await request.app[DB_KEY].get_order(order_id)
    key = request.query.get("key", "")
    if not order or not order.get("web_key") or not secrets.compare_digest(order["web_key"], key):
        return None
    return order


# ---------- sahifa ----------


def base_url(request: web.Request) -> str:
    """Saytning to'liq manzili: SITE_URL / Railway domeni, bo'lmasa so'rov kelgan manzil."""
    config = request.app[CONFIG_KEY]
    if config.site_url:
        return config.site_url
    proto = request.headers.get("X-Forwarded-Proto", request.scheme).split(",")[0].strip()
    host = request.headers.get("X-Forwarded-Host", request.host).split(",")[0].strip()
    return f"{proto}://{host}"


def city_of(address: str) -> str:
    """ "Макинск, ул. ..." -> "Макинск" (manzil shahar nomi bilan boshlansa)."""
    first = re.split(r"[,;]", address or "", maxsplit=1)[0].strip()
    first = re.sub(r"^(г\.|город|қ\.|sh\.|shahri)\s*", "", first, flags=re.IGNORECASE).strip()
    if not first or first == "—" or any(ch.isdigit() for ch in first) or len(first) > 30 or "." in first:
        return ""
    return first


def json_ld(config: Config, url: str) -> str:
    """Google uchun kafe ma'lumotlari (schema.org Restaurant): nomi, manzili, telefoni, ish vaqti, menyusi."""
    data: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "Restaurant",
        "name": config.cafe_name,
        "url": f"{url}/",
        "image": f"{url}/static/img/share.jpg",
        "telephone": config.cafe_phone,
        "hasMenu": f"{url}/#menu",
        "acceptsReservations": False,
        "priceRange": COUNTRY.currency,
        "address": {"@type": "PostalAddress", "streetAddress": config.cafe_address, "addressCountry": COUNTRY.code},
    }
    city = city_of(config.cafe_address)
    if city:
        data["address"]["addressLocality"] = city
    if config.cafe_latitude is not None and config.cafe_longitude is not None:
        data["geo"] = {"@type": "GeoCoordinates", "latitude": config.cafe_latitude, "longitude": config.cafe_longitude}
    if config.always_open:
        data["openingHours"] = "Mo-Su 00:00-23:59"
    else:
        close = f"{config.close_time:%H:%M}"
        data["openingHours"] = f"Mo-Su {config.open_time:%H:%M}-{'23:59' if close == '00:00' else close}"
    # "</" — <script> ichida xavfsiz bo'lishi uchun
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


async def index(request: web.Request) -> web.Response:
    config = request.app[CONFIG_KEY]
    url = base_url(request)
    city = city_of(config.cafe_address)
    values = {"cafe": config.cafe_name, "city": f" · {city}" if city else "", "address": config.cafe_address,
              "phone": config.cafe_phone}
    # Google Search Console, Yandex Webmaster va Bing'da sayt egasi ekaningizni tasdiqlash kodlari
    verification = "".join(
        f'\n  <meta name="{name}" content="{html.escape(code)}">'
        for name, code in (
            ("google-site-verification", config.google_verification),
            ("yandex-verification", config.yandex_verification),
            ("msvalidate.01", config.bing_verification),
        )
        if code
    )
    page = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    for key, value in {
        "%TITLE%": html.escape(t("seo_title", DEFAULT_LANG, **values)),
        "%DESCRIPTION%": html.escape(t("seo_description", DEFAULT_LANG, **values)),
        "%BASE_URL%": html.escape(url),
        "%VERIFICATION%": verification,
        "%JSON_LD%": json_ld(config, url),
        "%CAFE_NAME%": html.escape(config.cafe_name),
        "%LANG%": DEFAULT_LANG,
    }.items():
        page = page.replace(key, value)
    return web.Response(text=page, content_type="text/html", headers={"Cache-Control": "no-cache"})


def indexnow_key(config: Config) -> str:
    """IndexNow kaliti (Bing, Yandex): bot tokenidan hosil qilinadi, token o'zi ochilmaydi."""
    return hashlib.sha256(f"indexnow:{config.bot_token}".encode()).hexdigest()[:32]


async def notify_search_engines(config: Config, delay: float = 30) -> None:
    """Bing, Yandex va boshqa IndexNow qidiruv tizimlariga sayt manzilini yuboradi.

    Har ishga tushganda (yangi deploy, menyu o'zgarishi) bir marta — shunda ular saytni tezroq topadi.
    Google IndexNow'ni qabul qilmaydi: u uchun Google Search Console'ga sitemap.xml yuboriladi.
    """
    url = config.site_url
    if not url.startswith("https://") or "localhost" in url:
        return
    await asyncio.sleep(delay)  # Railway saytni internetga ochib bo'lishi uchun
    key = indexnow_key(config)
    host = url.split("://", 1)[1].split("/", 1)[0]
    payload = {"host": host, "key": key, "keyLocation": f"{url}/{key}.txt", "urlList": [f"{url}/"]}
    try:
        async with ClientSession(timeout=ClientTimeout(total=20)) as session:
            async with session.post(INDEXNOW_ENDPOINT, json=payload) as response:
                logger.info("🔎 Qidiruv tizimlariga (IndexNow: Bing, Yandex) sayt yuborildi: %s", response.status)
    except (ClientError, asyncio.TimeoutError) as exc:
        logger.info("IndexNow'ga yuborib bo'lmadi: %s", exc)


async def robots(request: web.Request) -> web.Response:
    """Qidiruv tizimlariga (Google, Yandex): sahifani o'qish mumkin, API emas."""
    text = f"User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: {base_url(request)}/sitemap.xml\n"
    return web.Response(text=text, headers={"Cache-Control": "public, max-age=3600"})


async def sitemap(request: web.Request) -> web.Response:
    url = html.escape(base_url(request))
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{url}/</loc><changefreq>daily</changefreq><priority>1.0</priority></url>\n"
        "</urlset>\n"
    )
    return web.Response(text=xml, content_type="application/xml", headers={"Cache-Control": "public, max-age=3600"})


async def health(_: web.Request) -> web.Response:
    return web.Response(text="ok")


# ---------- API ----------


async def api_menu(request: web.Request) -> web.Response:
    """Kafe ma'lumotlari, to'lov usullari va menyu (barcha tillarda) — sayt shu bilan chiziladi."""
    db, config = request.app[DB_KEY], request.app[CONFIG_KEY]
    categories = []
    for category in await db.list_categories(only_with_products=True):
        products = await db.list_products(category["id"])
        if not products:
            continue
        emoji, _ = split_emoji(category["name"])
        categories.append(
            {
                "id": category["id"],
                "emoji": emoji,
                "names": {lang: split_emoji(localized(category, "name", lang))[1] for lang in LANG_CODES},
                "products": [product_json(row) for row in products],
            }
        )

    close = f"{config.close_time:%H:%M}" if config.close_time else None
    data = {
        "cafe": {
            "name": config.cafe_name,
            "phone": config.cafe_phone,
            "address": config.cafe_address,
            "latitude": config.cafe_latitude,
            "longitude": config.cafe_longitude,
            "open_time": None if config.always_open else f"{config.open_time:%H:%M}",
            "close_time": None if config.always_open else ("24:00" if close == "00:00" else close),
            "open_now": is_open_now(config),
            "bot_username": request.app[STATE_KEY].get("bot_username"),
        },
        "country": COUNTRY.code,
        "currency": COUNTRY.currency,
        "phone_example": COUNTRY.phone_example,
        "yandex_domain": COUNTRY.yandex_domain,
        "delivery_price": config.delivery_price,
        "min_order": config.min_order_amount,
        "payments": [payment_json(method) for method in enabled_methods(await load_settings(db))],
        "languages": site_languages(),
        "default_lang": DEFAULT_LANG,
        "categories": categories,
    }
    return web.json_response(data, headers={"Cache-Control": "no-cache"})


async def api_photo(request: web.Request) -> web.Response:
    """Taom rasmi Telegram'da saqlanadi (admin botga yuborgan) — shu yerdan saytga beramiz."""
    try:
        product_id = int(request.match_info["product_id"])
    except ValueError:
        raise web.HTTPNotFound() from None
    product = await request.app[DB_KEY].get_product(product_id)
    file_id = product and product.get("photo")
    content = await telegram_file(request.app, file_id) if file_id else None
    if content is None:
        raise web.HTTPNotFound()
    return image_response(content)


def _text(payload: dict[str, Any], key: str, limit: int) -> str:
    value = payload.get(key)
    return value.strip()[:limit] if isinstance(value, str) else ""


async def api_create_order(request: web.Request) -> web.Response:
    db, config, bot = request.app[DB_KEY], request.app[CONFIG_KEY], request.app[BOT_KEY]

    # Spamdan himoya: bitta IP dan qisqa vaqtda juda ko'p buyurtma kelmasin
    ip, moment = client_ip(request), time.monotonic()
    history: deque[float] = request.app[STATE_KEY]["orders_by_ip"][ip]
    while history and moment - history[0] > ORDER_WINDOW:
        history.popleft()
    if len(history) >= ORDER_LIMIT:
        return error("too_many", status=429)

    try:
        payload = await request.json()
    except (json.JSONDecodeError, UnicodeDecodeError):
        return error("bad_request")
    if not isinstance(payload, dict):
        return error("bad_request")

    # --- taomlar: narxni har doim bazadan olamiz, saytdan kelgan narxga ishonmaymiz ---
    lines = payload.get("items")
    if not isinstance(lines, list) or not lines or len(lines) > MAX_ORDER_LINES:
        return error("empty_cart")
    quantities: dict[int, int] = {}
    for line in lines:
        if not isinstance(line, dict):
            return error("bad_request")
        product_id, quantity = line.get("id"), line.get("qty")
        if not isinstance(product_id, int) or not isinstance(quantity, int) or quantity < 1:
            return error("bad_request")
        quantities[product_id] = min(quantities.get(product_id, 0) + quantity, MAX_QUANTITY)

    products = await db.get_products(quantities)
    unavailable = [pid for pid in quantities if pid not in products or not products[pid]["is_available"]]
    if unavailable:
        return error("unavailable", status=409, ids=unavailable)
    items = [
        {
            "product_id": pid,
            "name": products[pid]["name"],
            **{f"name_{code}": products[pid].get(f"name_{code}") for code in LANG_CODES},
            "price": products[pid]["price"],
            "quantity": quantity,
        }
        for pid, quantity in quantities.items()
    ]
    items_total = sum(item["price"] * item["quantity"] for item in items)
    if items_total < config.min_order_amount:
        return error("min_order", min=config.min_order_amount)

    # --- mijoz ma'lumotlari ---
    name = _text(payload, "name", 64)
    if len(name) < 2:
        return error("name")
    phone = normalize_phone(_text(payload, "phone", 32))
    if not phone:
        return error("phone")
    delivery_type = payload.get("delivery_type")
    if delivery_type not in (DELIVERY, PICKUP, DINE_IN):
        return error("bad_request")
    address = _text(payload, "address", 300) if delivery_type == DELIVERY else None
    if delivery_type == DELIVERY and len(address or "") < 5:
        return error("address")
    table_no = arrive_in = None
    if delivery_type == DINE_IN:  # kafeda yeyish: stol (QR dan yoki mijoz yozgan) va kelish vaqti
        table_no = _text(payload, "table", 12).lstrip("№#").strip() or None
        if table_no and not TABLE_RE.fullmatch(table_no):
            return error("table")
        arrive_in = 0 if table_no else payload.get("arrive_in")
        if arrive_in not in ARRIVAL_CHOICES:
            return error("arrival")

    # --- to'lov: faqat admin botda yoqib qo'ygan usullar ---
    payment = payload.get("payment")
    if payment not in enabled_methods(await load_settings(db)):
        return error("payment")
    payment_phone = None
    if payment == REMOTE:  # udalyonka: qaysi bankdan va qaysi raqamga hisob yuboriladi
        bank = payload.get("bank")
        if bank not in BANKS:
            return error("bank")
        payment = REMOTE_OF_BANK[bank]
        payment_phone = normalize_phone(_text(payload, "payment_phone", 32) or phone)
        if not payment_phone:
            return error("payment_phone")
    comment = _text(payload, "comment", 500) or None
    lang = payload.get("lang") if payload.get("lang") in LANG_CODES else DEFAULT_LANG

    after_hours = not is_open_now(config)
    web_key = secrets.token_urlsafe(16)
    order_id = await db.create_order(
        {
            "user_id": 0,
            "customer_name": name,
            "username": None,
            "delivery_type": delivery_type,
            "address": address,
            "latitude": None,
            "longitude": None,
            "phone": phone,
            "payment": payment,
            "payment_phone": payment_phone,
            "table_no": table_no,
            "arrive_in": arrive_in,
            # oldindan to'lanadigan buyurtma to'lov tasdiqlanmaguncha tayyorlanmaydi
            "status": AWAITING_PAYMENT if payment in PREPAID else NEW,
            "comment": comment,
            "items_total": items_total,
            "delivery_price": config.delivery_price if delivery_type == DELIVERY else 0,
            "lang": lang,  # xodimlarga buyurtma shu tilda boradi
            "after_hours": after_hours,
            "source": "web",
            "web_key": web_key,
            "created_at": now_str(config),
        },
        items,
    )
    history.append(moment)
    logger.info(
        "🌐 Saytdan yangi buyurtma №%s (til: %s, to'lov: %s%s%s)",
        order_id,
        lang,
        payment,
        f", stol {table_no}" if table_no else "",
        ", kafe yopiq vaqtda" if after_hours else "",
    )
    try:
        await send_order_to_staff(bot, db, config, order_id)
    except Exception:  # buyurtma bazada saqlangan — mijozga xato ko'rsatmaymiz
        logger.exception("Saytdagi buyurtma №%s ni xodimlarga yuborishda xato", order_id)

    order = await db.get_order(order_id)
    return web.json_response(
        {"id": order_id, "key": web_key, "total": order_total(order), "after_hours": after_hours}, status=201
    )


async def payment_info(request: web.Request, order: dict[str, Any]) -> dict[str, Any] | None:
    """To'lov kutilayotgan buyurtma uchun mijozga ko'rsatiladigan rekvizitlar."""
    if order["status"] != AWAITING_PAYMENT:
        return None
    method = order["payment"]
    kind = payment_kind(method)
    info: dict[str, Any] = {"kind": kind}
    if kind == "transfer":
        settings = await load_settings(request.app[DB_KEY])
        info["accounts"] = [
            {"bank_titles": all_langs(lambda lang, bank=bank: bank_title(bank, lang)), "phone": phone, "name": name}
            for bank, phone, name in transfer_accounts(settings, method)
        ]
    elif kind == "qr":
        info["qr"] = f"/api/orders/{order['id']}/qr?key={order['web_key']}"
    elif kind == "remote":
        info["bank_titles"] = all_langs(lambda lang: bank_title(method, lang))
        info["phone"] = order.get("payment_phone") or order["phone"]
    return info


async def api_order_status(request: web.Request) -> web.Response:
    """Saytdagi mijoz o'z buyurtmasi holatini ko'radi (faqat buyurtma kaliti bilan)."""
    order = await order_for_customer(request)
    if not order:
        return error("not_found", status=404)
    items = await request.app[DB_KEY].get_order_items(order["id"])
    method = order["payment"]
    return web.json_response(
        {
            "id": order["id"],
            "status": order["status"],
            "delivery_type": order["delivery_type"],
            "table": order.get("table_no"),
            "arrive_in": order.get("arrive_in"),
            "items_total": order["items_total"],
            "delivery_price": order["delivery_price"],
            "total": order_total(order),
            "after_hours": bool(order["after_hours"]),
            "created_at": order["created_at"],
            "payment": method,
            "payment_titles": all_langs(lambda lang: payment_title(method, lang)),
            "prepaid": method in PREPAID,
            "paid": bool(order.get("paid")),
            "invoice_sent": bool(order.get("invoice_sent")),
            "receipt_sent": bool(order.get("receipt_file_id")),
            "payment_info": await payment_info(request, order),
            "items": [
                {
                    "names": {lang: localized(item, "name", lang) for lang in LANG_CODES},
                    "price": item["price"],
                    "qty": item["quantity"],
                }
                for item in items
            ],
        },
        headers={"Cache-Control": "no-store"},
    )


async def api_order_qr(request: web.Request) -> web.Response:
    """Kaspi QR rasmi (admin botda yuklagan) — faqat shu buyurtma egasiga."""
    order = await order_for_customer(request)
    if not order or order["payment"] != KASPI_QR:
        raise web.HTTPNotFound()
    file_id = (await load_settings(request.app[DB_KEY])).get("kaspi_qr")
    content = await telegram_file(request.app, file_id) if file_id else None
    if content is None:
        raise web.HTTPNotFound()
    return image_response(content)


async def api_order_receipt(request: web.Request) -> web.Response:
    """Mijoz saytdan to'lov chekini (rasm yoki PDF) yuboradi — u xodimlarga boradi."""
    db, config, bot = request.app[DB_KEY], request.app[CONFIG_KEY], request.app[BOT_KEY]
    order = await order_for_customer(request)
    if not order:
        return error("not_found", status=404)
    if order["status"] != AWAITING_PAYMENT or order["payment"] not in PREPAID:
        return error("not_awaiting", status=409)
    counts: defaultdict[int, int] = request.app[STATE_KEY]["receipts"]
    if counts[order["id"]] >= RECEIPTS_PER_ORDER:
        return error("too_many", status=429)

    try:
        reader = await request.multipart()
        part = await reader.next()
    except (ValueError, AssertionError):
        return error("bad_request")
    if part is None or getattr(part, "name", None) != "file":
        return error("bad_request")
    content_type = (part.headers.get("Content-Type") or "").split(";")[0].strip().lower()
    if not (content_type.startswith("image/") or content_type == "application/pdf"):
        return error("file_type", status=415)
    chunks, size = [], 0
    while chunk := await part.read_chunk(256 * 1024):
        size += len(chunk)
        if size > RECEIPT_MAX_BYTES:
            return error("file_size", status=413)
        chunks.append(chunk)
    if not size:
        return error("bad_request")

    is_photo = content_type in PHOTO_TYPES
    extension = {"image/png": "png", "image/webp": "webp", "application/pdf": "pdf"}.get(content_type, "jpg")
    upload = BufferedInputFile(b"".join(chunks), filename=f"chek_{order['id']}.{extension}")
    file_id = await send_receipt_to_staff(bot, db, config, order, upload, is_photo=is_photo)
    if not file_id:
        return error("send_failed", status=502)
    counts[order["id"]] += 1
    await db.set_order_receipt(order["id"], file_id)
    await refresh_staff_messages(bot, db, order["id"])  # kartada "🧾 Mijoz chek yubordi" chiqadi
    logger.info("🧾 Saytdan buyurtma №%s uchun chek keldi", order["id"])
    return web.json_response({"ok": True})


async def api_order_paid(request: web.Request) -> web.Response:
    """Mijoz "To'ladim" ni bosdi — xodimlarga "✅ To'lov olindi" tugmasi bilan xabar boradi."""
    order = await order_for_customer(request)
    if not order:
        return error("not_found", status=404)
    if order["status"] != AWAITING_PAYMENT:
        return error("not_awaiting", status=409)
    claims: dict[int, float] = request.app[STATE_KEY]["paid_claims"]
    moment = time.monotonic()
    if moment - claims.get(order["id"], -PAID_CLAIM_INTERVAL) >= PAID_CLAIM_INTERVAL:
        claims[order["id"]] = moment
        bot, config = request.app[BOT_KEY], request.app[CONFIG_KEY]
        await notify_staff_order(bot, config, order, "staff_paid_claim", with_paid_button=True)
    return web.json_response({"ok": True})


# ---------- ilova ----------


@web.middleware
async def security_headers(request: web.Request, handler: Any) -> web.StreamResponse:
    response = await handler(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    if request.path.startswith("/static/"):
        response.headers.setdefault("Cache-Control", "public, max-age=600")
    return response


def create_app(db: Database, config: Config, bot: Bot, bot_username: str | None = None) -> web.Application:
    app = web.Application(client_max_size=64 * 1024, middlewares=[security_headers])
    app[DB_KEY] = db
    app[CONFIG_KEY] = config
    app[BOT_KEY] = bot
    app[STATE_KEY] = {
        "bot_username": bot_username,
        "photos": OrderedDict(),
        "orders_by_ip": defaultdict(deque),
        "receipts": defaultdict(int),
        "paid_claims": {},
    }
    app.router.add_get("/", index)
    app.router.add_get("/health", health)
    app.router.add_get("/robots.txt", robots)
    key = indexnow_key(config)
    app.router.add_get(f"/{key}.txt", lambda _: web.Response(text=key))
    app.router.add_get("/sitemap.xml", sitemap)
    app.router.add_get("/api/menu", api_menu)
    app.router.add_get("/api/photo/{product_id}", api_photo)
    app.router.add_post("/api/orders", api_create_order)
    app.router.add_get("/api/orders/{order_id}", api_order_status)
    app.router.add_get("/api/orders/{order_id}/qr", api_order_qr)
    app.router.add_post("/api/orders/{order_id}/receipt", api_order_receipt)
    app.router.add_post("/api/orders/{order_id}/paid", api_order_paid)
    app.router.add_static("/static/", WEB_DIR)
    return app


async def start_web(db: Database, config: Config, bot: Bot, bot_username: str | None) -> web.AppRunner | None:
    """Saytni ishga tushiradi. Port band bo'lsa — bot baribir ishlayveradi."""
    if config.web_port is None:
        logger.info("Sayt o'chirilgan (WEB_ENABLED=0)")
        return None
    runner = web.AppRunner(create_app(db, config, bot, bot_username), access_log=None)
    await runner.setup()
    try:
        await web.TCPSite(runner, host="0.0.0.0", port=config.web_port).start()
    except OSError as exc:
        logger.warning("Saytni %s-portda ishga tushirib bo'lmadi: %s. Bot saytsiz ishlayveradi.", config.web_port, exc)
        await runner.cleanup()
        return None
    logger.info("🌐 Sayt ishga tushdi: http://localhost:%s", config.web_port)
    if config.site_url:
        logger.info("🌐 Sayt manzili: %s", config.site_url)
        # vazifa yo'qolib qolmasligi uchun havolani ilova ichida saqlaymiz
        runner.app[STATE_KEY]["indexnow"] = asyncio.create_task(notify_search_engines(config))
    return runner
