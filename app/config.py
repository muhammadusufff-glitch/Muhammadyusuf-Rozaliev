"""Bot sozlamalari .env faylidan o'qiladi."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from datetime import time

from dotenv import load_dotenv

from app.country import COUNTRY

load_dotenv()


def _get(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


class ConfigError(RuntimeError):
    """Sozlamalarda xato: qaysi qator noto'g'ri ekanini o'zbekcha aytadi."""


TOKEN_RE = re.compile(r"\d{5,}:[A-Za-z0-9_-]{30,}")
TIME_RE = re.compile(r"(\d{1,2})(?:[:.](\d{2}))?")


def _parse_token() -> str:
    token = _get("BOT_TOKEN")
    if not token:
        raise ConfigError("BOT_TOKEN topilmadi. BotFather bergan tokenni BOT_TOKEN= dan keyin yozing.")
    if not TOKEN_RE.fullmatch(token):
        # Tokenning o'zini logga yozmaymiz — u maxfiy
        raise ConfigError(
            "BOT_TOKEN noto'g'ri ko'rinishda. Token raqamlar, ikki nuqta (:) va 35 ga yaqin "
            "harf-raqamdan iborat bo'ladi, bo'sh joysiz. BotFather'dan qayta nusxalang."
        )
    return token


def _parse_ids(name: str) -> frozenset[int]:
    raw = _get(name)
    parts = [part.strip() for part in raw.replace(";", ",").split(",") if part.strip()]
    if not all(part.isdigit() for part in parts):
        raise ConfigError(f"{name}={raw} noto'g'ri. Faqat raqam yozing, masalan: {name}=123456789")
    return frozenset(int(part) for part in parts)


def _parse_chat_id(name: str) -> int | None:
    raw = _get(name)
    if not raw:
        return None
    if not re.fullmatch(r"-?\d+", raw):
        raise ConfigError(f"{name}={raw} noto'g'ri. Guruh ID raqamini yozing, masalan: {name}=-1001234567890")
    return int(raw)


def _parse_amount(name: str, default: int) -> int:
    raw = _get(name, str(default))
    digits = re.sub(r"\D", "", raw)  # "10 000 so'm" -> 10000
    if not digits:
        raise ConfigError(f"{name}={raw} noto'g'ri. Faqat raqam yozing, masalan: {name}={default}")
    return int(digits)


def _parse_time(name: str, default: str) -> time | None:
    raw = _get(name, default)
    if not raw:
        return None
    match = TIME_RE.fullmatch(raw)
    if match:
        hours, minutes = int(match.group(1)), int(match.group(2) or 0)
        if hours == 24 and minutes == 0:
            return time(0, 0)  # 24:00 — yarim tun
        if hours < 24 and minutes < 60:
            return time(hours, minutes)
    raise ConfigError(
        f"{name}={raw} noto'g'ri. Vaqtni soat:daqiqa ko'rinishida yozing, masalan: {name}={default} "
        "(yarim tun uchun 00:00 yoki 24:00)."
    )


def _parse_float(name: str) -> float | None:
    raw = _get(name)
    if not raw:
        return None
    try:
        return float(raw.replace(",", "."))
    except ValueError:
        raise ConfigError(f"{name}={raw} noto'g'ri. Masalan: {name}=52.6311") from None


def _web_port() -> int | None:
    """Sayt porti. Railway o'zi PORT beradi; WEB_ENABLED=0 bo'lsa sayt o'chiriladi."""
    if _get("WEB_ENABLED", "1").lower() in {"0", "false", "no", "yo'q"}:
        return None
    raw = _get("PORT") or _get("WEB_PORT", "8080")
    if not raw.isdigit() or not 0 < int(raw) < 65536:
        raise ConfigError(f"PORT={raw} noto'g'ri. Masalan: WEB_PORT=8080")
    return int(raw)


def _site_url() -> str:
    """Sayt manzili (stol QR kodlari uchun). Railway'da domen yaratilsa, o'zi topiladi."""
    url = _get("SITE_URL")
    if not url:
        domain = _get("RAILWAY_PUBLIC_DOMAIN")
        url = f"https://{domain}" if domain else ""
    if url and not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url.rstrip("/")


def _db_path() -> str:
    # Railway'da Volume (disk) ulangan bo'lsa, baza o'sha yerda saqlanadi
    # va bot qayta ishga tushganda menyu/buyurtmalar o'chib ketmaydi.
    path = _get("DB_PATH", "kafe.db")
    volume = _get("RAILWAY_VOLUME_MOUNT_PATH")
    if volume and not os.path.isabs(path):
        return os.path.join(volume, path)
    return path


def storage_is_temporary() -> bool:
    """Railway'da ishlayapti, lekin disk ulanmagan — baza har deployda yo'qoladi."""
    return bool(_get("RAILWAY_PROJECT_ID")) and not _get("RAILWAY_VOLUME_MOUNT_PATH")


@dataclass(frozen=True)
class Config:
    bot_token: str
    admin_ids: frozenset[int]
    orders_chat_id: int | None
    cafe_name: str
    cafe_phone: str
    cafe_address: str
    cafe_latitude: float | None
    cafe_longitude: float | None
    open_time: time | None
    close_time: time | None
    delivery_price: int
    min_order_amount: int
    timezone: str
    db_path: str
    seed_demo_menu: bool
    web_port: int | None = None  # None — sayt o'chirilgan
    site_url: str = ""  # stol QR kodlari uchun sayt manzili
    google_verification: str = ""  # Google Search Console tasdiq kodi (ixtiyoriy)
    yandex_verification: str = ""  # Yandex Webmaster tasdiq kodi (ixtiyoriy)
    bing_verification: str = ""  # Bing Webmaster tasdiq kodi (ixtiyoriy)

    @property
    def staff_chat_ids(self) -> list[int]:
        """Yangi buyurtmalar yuboriladigan chatlar: guruh yoki har bir admin."""
        if self.orders_chat_id:
            return [self.orders_chat_id]
        return sorted(self.admin_ids)

    @property
    def always_open(self) -> bool:
        return not self.open_time or not self.close_time or self.open_time == self.close_time


def load_config() -> Config:
    """Sozlamalarni o'qiydi. Xato bo'lsa, qaysi qatorda ekanini aytib ConfigError chiqaradi."""
    return Config(
        bot_token=_parse_token(),
        admin_ids=_parse_ids("ADMIN_IDS"),
        orders_chat_id=_parse_chat_id("ORDERS_CHAT_ID"),
        cafe_name=_get("CAFE_NAME", "Bizning kafe"),
        cafe_phone=_get("CAFE_PHONE", COUNTRY.phone_example),
        cafe_address=_get("CAFE_ADDRESS", "—"),
        cafe_latitude=_parse_float("CAFE_LATITUDE"),
        cafe_longitude=_parse_float("CAFE_LONGITUDE"),
        open_time=_parse_time("OPEN_TIME", "09:00"),
        close_time=_parse_time("CLOSE_TIME", "23:00"),
        delivery_price=_parse_amount("DELIVERY_PRICE", COUNTRY.default_delivery_price),
        min_order_amount=_parse_amount("MIN_ORDER_AMOUNT", 0),
        timezone=_get("TIMEZONE", COUNTRY.timezone),
        db_path=_db_path(),
        seed_demo_menu=_get("SEED_DEMO_MENU", "1").lower() in {"1", "true", "yes", "ha"},
        web_port=_web_port(),
        site_url=_site_url(),
        google_verification=_get("GOOGLE_SITE_VERIFICATION"),
        yandex_verification=_get("YANDEX_VERIFICATION"),
        bing_verification=_get("BING_SITE_VERIFICATION"),
    )
