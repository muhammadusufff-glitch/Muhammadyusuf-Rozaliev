from aiogram.fsm.state import State, StatesGroup


class Checkout(StatesGroup):
    delivery_type = State()
    address = State()
    phone = State()
    payment = State()
    comment = State()
    confirm = State()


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
