from aiogram.fsm.state import State, StatesGroup


class Checkout(StatesGroup):
    delivery_type = State()
    arrival = State()  # kafeda yeyish: qachon keladi
    table = State()  # kafeda yeyish: stol raqami
    address = State()
    phone = State()
    payment = State()
    remote_bank = State()  # udalyonka: Kaspi yoki Halyk
    remote_phone = State()  # udalyonka: hisob yuboriladigan raqam
    comment = State()
    confirm = State()


class PaymentReceipt(StatesGroup):
    """Mijoz to'lov chekini (skrinshot) yuborishi."""

    waiting = State()


class PaymentFix(StatesGroup):
    """Naqd qabul qilinmaganda mijoz udalyonkani tanlab, raqamini yuboradi."""

    remote_phone = State()


class PaymentSetting(StatesGroup):
    """Admin to'lov raqami / ismi / QR'ni o'zgartirishi."""

    value = State()


class TableQR(StatesGroup):
    """Admin stol QR kodlarini yaratishi: nechta stol."""

    count = State()


class Feedback(StatesGroup):
    text = State()


class AddCategory(StatesGroup):
    name = State()
    translation = State()  # boshqa tillardagi nomi


class AddProduct(StatesGroup):
    name = State()
    translation = State()  # boshqa tillardagi nomi
    description = State()
    price = State()
    photo = State()


class EditProduct(StatesGroup):
    """Taomning bitta maydonini o'zgartirish: nomi, tavsifi, narxi yoki rasmi."""

    value = State()


class RenameCategory(StatesGroup):
    name = State()


class Broadcast(StatesGroup):
    message = State()
    confirm = State()
