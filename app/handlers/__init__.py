from aiogram import F, Router
from aiogram.enums import ChatType

from app.handlers import admin, cart, checkout, common, fallback, menu, orders, staff, start


def setup_routers() -> Router:
    """Routerlar tartibi muhim: yuqoridagilar birinchi tekshiriladi."""
    private_routers = [
        start.router,  # /start va «❌ Bekor qilish» istalgan holatda ishlaydi
        menu.router,
        cart.router,
        orders.router,
        admin.router,
        checkout.router,
        fallback.router,
    ]
    # Guruhdagi oddiy xabarlarga javob bermaymiz (u yerda faqat buyurtma tugmalari ishlaydi)
    for router in private_routers:
        router.message.filter(F.chat.type == ChatType.PRIVATE)

    root = Router(name="root")
    root.include_routers(common.router, staff.router, *private_routers)
    return root
