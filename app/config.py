"""Bot sozlamalari .env faylidan o'qiladi."""
from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import time

from dotenv import load_dotenv

from app.country import COUNTRY

load_dotenv()


def _get(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _parse_ids(raw: str) -> frozenset[int]:
    return frozenset(int(part) for part in raw.replace(";", ",").split(",") if part.strip())


def _parse_time(raw: str) -> time | None:
    if not raw:
        return None
    hours, minutes = raw.split(":")
    return time(int(hours), int(minutes))


def _parse_float(raw: str) -> float | None:
    return float(raw) if raw else None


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

    @property
    def staff_chat_ids(self) -> list[int]:
        """Yangi buyurtmalar yuboriladigan chatlar: guruh yoki har bir admin."""
        if self.orders_chat_id:
            return [self.orders_chat_id]
        return sorted(self.admin_ids)

    @property
    def always_open(self) -> bool:
        return not self.open_time or not self.close_time or self.open_time == self.close_time

    @property
    def work_hours_text(self) -> str:
        if self.always_open:
            return "har kuni, 24 soat"
        return f"har kuni {self.open_time:%H:%M} – {self.close_time:%H:%M}"


def load_config() -> Config:
    token = _get("BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "BOT_TOKEN topilmadi. .env.example faylidan nusxa olib .env yarating va tokenni yozing."
        )
    try:
        orders_chat = _get("ORDERS_CHAT_ID")
        return Config(
            bot_token=token,
            admin_ids=_parse_ids(_get("ADMIN_IDS")),
            orders_chat_id=int(orders_chat) if orders_chat else None,
            cafe_name=_get("CAFE_NAME", "Bizning kafe"),
            cafe_phone=_get("CAFE_PHONE", COUNTRY.phone_example),
            cafe_address=_get("CAFE_ADDRESS", "Toshkent shahri"),
            cafe_latitude=_parse_float(_get("CAFE_LATITUDE")),
            cafe_longitude=_parse_float(_get("CAFE_LONGITUDE")),
            open_time=_parse_time(_get("OPEN_TIME", "09:00")),
            close_time=_parse_time(_get("CLOSE_TIME", "23:00")),
            delivery_price=int(_get("DELIVERY_PRICE", str(COUNTRY.default_delivery_price))),
            min_order_amount=int(_get("MIN_ORDER_AMOUNT", "0")),
            timezone=_get("TIMEZONE", COUNTRY.timezone),
            db_path=_db_path(),
            seed_demo_menu=_get("SEED_DEMO_MENU", "1").lower() in {"1", "true", "yes", "ha"},
        )
    except ValueError as exc:
        raise RuntimeError(f".env faylida noto'g'ri qiymat bor: {exc}") from exc
