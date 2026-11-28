"""Mamlakatga bog'liq sozlamalar: valyuta, telefon raqam formati, vaqt zonasi.

.env (yoki Railway Variables) da COUNTRY=UZ yoki COUNTRY=KZ deb tanlanadi.
"""
import os
from dataclasses import dataclass, replace

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Country:
    code: str
    currency: str  # narx yonida ko'rsatiladigan belgi
    phone_code: str  # xalqaro kod, "+" belgisisiz
    phone_local_digits: int  # kodsiz raqam uzunligi
    phone_trunk_prefix: str  # mahalliy formatdagi boshlang'ich raqam (KZ: 8 701 ...)
    phone_example: str
    timezone: str
    price_example: int
    default_delivery_price: int
    yandex_domain: str
    default_lang: str  # mijoz til tanlamaguncha ishlatiladigan til
    languages: tuple[str, ...]  # mijozlar tanlay oladigan tillar (admin — hammasini)


COUNTRIES = {
    "UZ": Country(
        code="UZ",
        currency="so'm",
        phone_code="998",
        phone_local_digits=9,
        phone_trunk_prefix="",
        phone_example="+998 90 123 45 67",
        timezone="Asia/Tashkent",
        price_example=35000,
        default_delivery_price=10000,
        yandex_domain="yandex.uz",
        default_lang="uz",
        languages=("uz", "ru"),
    ),
    "KZ": Country(
        code="KZ",
        currency="₸",
        phone_code="7",
        phone_local_digits=10,
        phone_trunk_prefix="8",
        phone_example="+7 701 123 45 67",
        timezone="Asia/Almaty",
        price_example=2500,
        default_delivery_price=500,
        yandex_domain="yandex.kz",
        default_lang="ru",
        languages=("ru", "kk"),
    ),
}


def _load() -> Country:
    code = os.getenv("COUNTRY", "UZ").strip().upper()
    country = COUNTRIES.get(code, COUNTRIES["UZ"])
    currency = os.getenv("CURRENCY", "").strip()
    return replace(country, currency=currency) if currency else country


COUNTRY = _load()

