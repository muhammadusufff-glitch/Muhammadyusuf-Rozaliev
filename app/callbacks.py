"""Inline tugmalar uchun callback ma'lumotlari."""
from aiogram.filters.callback_data import CallbackData


class MenuCB(CallbackData, prefix="menu"):
    action: str  # cats | cat | prod | qty | add | noop
    cid: int = 0
    pid: int = 0
    qty: int = 1


class CartCB(CallbackData, prefix="cart"):
    action: str  # show | inc | dec | clear | checkout | noop
    pid: int = 0


class MyOrderCB(CallbackData, prefix="my"):
    action: str  # cancel
    order_id: int


class StaffCB(CallbackData, prefix="staff"):
    """Xodimlar buyurtma holatini o'zgartiradigan tugmalar."""

    order_id: int
    status: str  # yangi holat yoki "back"
    confirmed: bool = False


class AdminCB(CallbackData, prefix="adm"):
    action: str
    id: int = 0


class LangCB(CallbackData, prefix="lang"):
    code: str


class TranslateCB(CallbackData, prefix="tr"):
    """Kassir buyurtma kartasini boshqa tilga o'girishi."""

    order_id: int
    lang: str


class PayChoiceCB(CallbackData, prefix="pc"):
    """Naqd qabul qilinmaganda mijoz onlayn to'lov usulini tanlaydi."""

    order_id: int
    method: str
