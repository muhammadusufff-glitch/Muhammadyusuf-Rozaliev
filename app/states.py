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


class AddProduct(StatesGroup):
    name = State()
    description = State()
    price = State()
    photo = State()


class EditPrice(StatesGroup):
    price = State()


class Broadcast(StatesGroup):
    message = State()
    confirm = State()
