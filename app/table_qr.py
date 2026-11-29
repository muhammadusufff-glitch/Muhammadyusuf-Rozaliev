"""Stol uchun QR kod kartochkasi (chop etib stolga qo'yiladi).

Mijoz QR'ni telefon kamerasi bilan skanerlaydi — kafe sayti "?table=5" bilan ochiladi:
darhol menyu ko'rinadi va buyurtma shu stolga, "kafeda yeyish" sifatida keladi.
QR ichida faqat sayt manzili bor, menyu esa saytdan olinadi — shuning uchun menyu
o'zgarsa ham QR'ni qayta chop etish shart emas.

Shrift: Geist (SIL Open Font License, assets/fonts/OFL.txt) — kirill va qozoq harflari bilan.
"""
from __future__ import annotations

import io
from pathlib import Path

import segno
from PIL import Image, ImageDraw, ImageFont

from app.country import COUNTRY
from app.texts import t

FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"
BOLD, MEDIUM = FONTS / "Geist-ExtraBold.ttf", FONTS / "Geist-Medium.ttf"

WIDTH, HEIGHT = 1200, 1600
ORANGE, DARK, GREY = (255, 77, 20), (28, 22, 16), (120, 110, 100)


def table_url(site_url: str, table: str) -> str:
    return f"{site_url.rstrip('/')}/?table={table}"


def _font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def _center(draw: ImageDraw.ImageDraw, y: int, text: str, font: ImageFont.FreeTypeFont, fill: tuple) -> int:
    """Matnni o'rtaga yozadi va keyingi qator uchun y ni qaytaradi."""
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    draw.text(((WIDTH - (right - left)) / 2 - left, y - top), text, font=font, fill=fill)
    return y + (bottom - top)


def _fit(draw: ImageDraw.ImageDraw, text: str, path: Path, size: int, max_width: int) -> ImageFont.FreeTypeFont:
    """Uzun matn (masalan kafe nomi) sig'magan bo'lsa, shriftni kichraytiradi."""
    font = _font(path, size)
    while size > 24 and draw.textlength(text, font=font) > max_width:
        size -= 4
        font = _font(path, size)
    return font


def table_qr_png(site_url: str, table: str, cafe_name: str) -> bytes:
    """Bitta stol uchun chop etishga tayyor PNG kartochka."""
    url = table_url(site_url, table)
    card = Image.new("RGB", (WIDTH, HEIGHT), "white")
    draw = ImageDraw.Draw(card)

    # Tepada olovrang lenta va kafe nomi
    draw.rounded_rectangle((40, 40, WIDTH - 40, 230), radius=48, fill=ORANGE)
    name_font = _fit(draw, cafe_name.upper(), BOLD, 92, WIDTH - 160)
    _center(draw, 135 - name_font.size // 2, cafe_name.upper(), name_font, (255, 255, 255))

    # QR kod (H — 30% gacha shikastlansa ham o'qiladi)
    qr = segno.make(url, error="h")
    buffer = io.BytesIO()
    qr.save(buffer, kind="png", scale=1, border=0, dark="#1c1610")
    buffer.seek(0)
    qr_image = Image.open(buffer).convert("RGB")
    qr_size = 820
    qr_image = qr_image.resize((qr_size, qr_size), Image.NEAREST)
    qr_top = 300
    draw.rounded_rectangle(
        ((WIDTH - qr_size) // 2 - 30, qr_top - 30, (WIDTH + qr_size) // 2 + 30, qr_top + qr_size + 30),
        radius=40,
        outline=(236, 226, 212),
        width=4,
    )
    card.paste(qr_image, ((WIDTH - qr_size) // 2, qr_top))

    # Stol raqami va "skanerlang" — mamlakat tillarida (KZ: ruscha va qozoqcha)
    y = qr_top + qr_size + 80
    langs = COUNTRY.languages
    title = "  ·  ".join(dict.fromkeys(t("qr_table_title", lang, n=table) for lang in langs))
    y = _center(draw, y, title, _fit(draw, title, BOLD, 104, WIDTH - 120), DARK) + 44
    for lang in langs:
        y = _center(draw, y, t("qr_scan", lang), _fit(draw, t("qr_scan", lang), MEDIUM, 40, WIDTH - 120), GREY) + 18
    _center(draw, HEIGHT - 70, url.split("://", 1)[-1], _fit(draw, url, MEDIUM, 30, WIDTH - 120), (190, 180, 170))

    out = io.BytesIO()
    card.save(out, format="PNG", optimize=True)
    return out.getvalue()
