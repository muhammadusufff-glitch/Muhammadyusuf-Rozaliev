"""Kafe sayti: menyu, savat va buyurtma — bot bilan bitta bazada.

Sayt bot bilan birga ishga tushadi (python bot.py) va o'sha bazadan foydalanadi:
admin botda menyuni o'zgartirsa, saytda ham darhol o'zgaradi. Saytdan kelgan buyurtma
xodimlarga botdagi buyurtma kabi karta bo'lib keladi, holat tugmalari ham o'sha.
Mijoz buyurtma holatini sayt sahifasida kuzatib boradi.

Sahifa fayllari `web/` papkasida (index.html, style.css, app.js, rasmlar).
"""
from __future__ import annotations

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
from aiohttp import web

from app.config import Config
from app.country import COUNTRY
from app.db import MAX_QUANTITY, Database
from app.orders import DELIVERY, PICKUP, order_total, send_order_to_staff
from app.texts import DEFAULT_LANG, LANG_CODES, localized
from app.utils import is_open_now, normalize_phone, now_str

logger = logging.getLogger(__name__)

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
EMOJI_PREFIX = re.compile(r"^([^\w\s(«\"']+)\s+(.+)$")

# Bitta manzildan (IP) ko'pi bilan shuncha buyurtma, shuncha soniya ichida — spamdan himoya
ORDER_LIMIT, ORDER_WINDOW = 5, 600
MAX_ORDER_LINES = 50
PHOTO_CACHE_SIZE = 300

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


def photo_version(file_id: str) -> str:
    return hashlib.sha1(file_id.encode()).hexdigest()[:10]


def client_ip(request: web.Request) -> str:
    # Railway va boshqa hostinglarda haqiqiy IP X-Forwarded-For sarlavhasida keladi
    forwarded = request.headers.get("X-Forwarded-For", "")
    return forwarded.split(",")[0].strip() or request.remote or "?"


def error(code: str, status: int = 400, **extra: Any) -> web.Response:
    return web.json_response({"error": code, **extra}, status=status)


def product_json(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": row["id"],
        "price": row["price"],
        "names": {lang: localized(row, "name", lang) for lang in LANG_CODES},
        "descriptions": {lang: localized(row, "description", lang) for lang in LANG_CODES},
        "photo": f"/api/photo/{row['id']}?v={photo_version(row['photo'])}" if row.get("photo") else None,
    }


# ---------- sahifa ----------


async def index(request: web.Request) -> web.Response:
    config = request.app[CONFIG_KEY]
    page = (WEB_DIR / "index.html").read_text(encoding="utf-8")
    page = page.replace("%CAFE_NAME%", html.escape(config.cafe_name)).replace("%LANG%", DEFAULT_LANG)
    return web.Response(text=page, content_type="text/html", headers={"Cache-Control": "no-cache"})


async def health(_: web.Request) -> web.Response:
    return web.Response(text="ok")


# ---------- API ----------


async def api_menu(request: web.Request) -> web.Response:
    """Kafe ma'lumotlari va menyu (barcha tillarda) — sayt shu bilan chiziladi."""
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
        "languages": site_languages(),
        "default_lang": DEFAULT_LANG,
        "categories": categories,
    }
    return web.json_response(data, headers={"Cache-Control": "no-cache"})


async def api_photo(request: web.Request) -> web.Response:
    """Taom rasmi Telegram'da saqlanadi (admin botga yuborgan) — shu yerdan saytga beramiz."""
    db, bot = request.app[DB_KEY], request.app[BOT_KEY]
    try:
        product_id = int(request.match_info["product_id"])
    except ValueError:
        raise web.HTTPNotFound() from None
    product = await db.get_product(product_id)
    file_id = product and product.get("photo")
    if not file_id:
        raise web.HTTPNotFound()

    cache: OrderedDict[str, bytes] = request.app[STATE_KEY]["photos"]
    content = cache.get(file_id)
    if content is None:
        try:
            file = await bot.get_file(file_id)
            buffer = await bot.download_file(file.file_path)
        except TelegramAPIError as exc:
            logger.warning("Taom №%s rasmini Telegram'dan olib bo'lmadi: %s", product_id, exc)
            raise web.HTTPNotFound() from None
        content = buffer.read()
        cache[file_id] = content
        while len(cache) > PHOTO_CACHE_SIZE:
            cache.popitem(last=False)
    else:
        cache.move_to_end(file_id)
    return web.Response(
        body=content, content_type="image/jpeg", headers={"Cache-Control": "public, max-age=86400"}
    )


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
    if delivery_type not in (DELIVERY, PICKUP):
        return error("bad_request")
    address = _text(payload, "address", 300) if delivery_type == DELIVERY else None
    if delivery_type == DELIVERY and len(address or "") < 5:
        return error("address")
    payment = payload.get("payment")
    if payment not in ("cash", "card"):
        return error("bad_request")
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
        "🌐 Saytdan yangi buyurtma №%s (til: %s%s)", order_id, lang, ", kafe yopiq vaqtda" if after_hours else ""
    )
    try:
        await send_order_to_staff(bot, db, config, order_id)
    except Exception:  # buyurtma bazada saqlangan — mijozga xato ko'rsatmaymiz
        logger.exception("Saytdagi buyurtma №%s ni xodimlarga yuborishda xato", order_id)

    order = await db.get_order(order_id)
    return web.json_response(
        {"id": order_id, "key": web_key, "total": order_total(order), "after_hours": after_hours}, status=201
    )


async def api_order_status(request: web.Request) -> web.Response:
    """Saytdagi mijoz o'z buyurtmasi holatini ko'radi (faqat buyurtma kaliti bilan)."""
    db = request.app[DB_KEY]
    try:
        order_id = int(request.match_info["order_id"])
    except ValueError:
        return error("not_found", status=404)
    order = await db.get_order(order_id)
    key = request.query.get("key", "")
    if not order or not order.get("web_key") or not secrets.compare_digest(order["web_key"], key):
        return error("not_found", status=404)
    items = await db.get_order_items(order_id)
    return web.json_response(
        {
            "id": order["id"],
            "status": order["status"],
            "delivery_type": order["delivery_type"],
            "items_total": order["items_total"],
            "delivery_price": order["delivery_price"],
            "total": order_total(order),
            "after_hours": bool(order["after_hours"]),
            "created_at": order["created_at"],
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
    }
    app.router.add_get("/", index)
    app.router.add_get("/health", health)
    app.router.add_get("/api/menu", api_menu)
    app.router.add_get("/api/photo/{product_id}", api_photo)
    app.router.add_post("/api/orders", api_create_order)
    app.router.add_get("/api/orders/{order_id}", api_order_status)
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
    return runner
