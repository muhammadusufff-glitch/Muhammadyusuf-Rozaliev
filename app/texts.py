"""Bot matnlari uch tilda: o'zbekcha (uz), ruscha (ru), qozoqcha (kk).

Har bir kalit uchun (uz, ru, kk) tartibida matn yoziladi.
Matnni o'zgartirmoqchi bo'lsangiz, shu fayldagi kerakli qatorni tahrirlang.
"""
from __future__ import annotations

from typing import Any, Mapping

from app.country import COUNTRY

LANG_CODES = ("ru", "kk", "uz")
LANGUAGES = {"ru": "🇷🇺 Русский", "kk": "🇰🇿 Қазақша", "uz": "🇺🇿 O'zbekcha"}
FLAGS = {"ru": "🇷🇺", "kk": "🇰🇿", "uz": "🇺🇿"}
TRANSLATE_LABELS = {"ru": "🇷🇺 Рус", "kk": "🇰🇿 Қаз", "uz": "🇺🇿 O'zb"}
LANG_PROMPTS = {"ru": "🌐 Выберите язык", "kk": "🌐 Тілді таңдаңыз", "uz": "🌐 Tilni tanlang"}
DEFAULT_LANG = COUNTRY.default_lang


def language_choices(is_admin: bool) -> tuple[str, ...]:
    """Mijozlarga faqat mamlakat tillari (KZ: ruscha, qozoqcha); adminga barcha tillar."""
    if not is_admin:
        return COUNTRY.languages
    return COUNTRY.languages + tuple(code for code in LANG_CODES if code not in COUNTRY.languages)


def choose_language_text(is_admin: bool) -> str:
    return "\n".join(LANG_PROMPTS[code] for code in language_choices(is_admin))


def localized(row: Mapping[str, Any], field: str, lang: str) -> str:
    """Taom/kategoriya nomini kerakli tilda oladi; tarjima bo'lmasa — asosiy tildagisi."""
    if lang != DEFAULT_LANG:
        value = row.get(f"{field}_{lang}")
        if value:
            return value
    return row.get(field) or ""


def field_for(field: str, lang: str) -> str:
    """("name", "kk") -> "name_kk"; asosiy til uchun shunchaki "name"."""
    return field if lang == DEFAULT_LANG else f"{field}_{lang}"

_INDEX = {"uz": 0, "ru": 1, "kk": 2}

_T: dict[str, tuple[str, str, str]] = {
    # ---------- pastki menyu tugmalari ----------
    "btn_menu": ("🍽 Menyu", "🍽 Меню", "🍽 Мәзір"),
    "btn_cart": ("🛒 Savat", "🛒 Корзина", "🛒 Себет"),
    "btn_orders": ("📦 Buyurtmalarim", "📦 Мои заказы", "📦 Тапсырыстарым"),
    "btn_about": ("ℹ️ Biz haqimizda", "ℹ️ О нас", "ℹ️ Біз туралы"),
    "btn_contact": ("📞 Aloqa", "📞 Контакты", "📞 Байланыс"),
    "btn_lang": ("🌐 Til", "🌐 Язык", "🌐 Тіл"),
    "btn_admin": ("⚙️ Admin panel", "⚙️ Админ-панель", "⚙️ Әкімші панелі"),
    "btn_cancel": ("❌ Bekor qilish", "❌ Отмена", "❌ Бас тарту"),
    "btn_skip": ("⏭ O'tkazib yuborish", "⏭ Пропустить", "⏭ Өткізіп жіберу"),
    "btn_delivery": ("🚚 Yetkazib berish", "🚚 Доставка", "🚚 Жеткізу"),
    "btn_pickup": ("🏃 Olib ketish", "🏃 Самовывоз", "🏃 Өзім алып кетемін"),
    "btn_dinein": ("🍽 Kafeda yeyman", "🍽 Поем в кафе", "🍽 Кафеде жеймін"),
    "btn_here": ("🪑 Allaqachon kafedaman", "🪑 Я уже в кафе", "🪑 Мен кафедемін"),
    "btn_in_15": ("⏱ 15 daqiqada", "⏱ Через 15 мин", "⏱ 15 минуттан кейін"),
    "btn_in_30": ("⏱ 30 daqiqada", "⏱ Через 30 мин", "⏱ 30 минуттан кейін"),
    "btn_in_60": ("⏱ 1 soatda", "⏱ Через час", "⏱ 1 сағаттан кейін"),
    "btn_location": ("📍 Joylashuvni yuborish", "📍 Отправить геолокацию", "📍 Геолокация жіберу"),
    "btn_phone": ("📱 Raqamni yuborish", "📱 Отправить номер", "📱 Нөмірді жіберу"),
    "btn_cash": ("💵 Naqd pul", "💵 Наличные", "💵 Қолма-қол ақша"),
    "btn_card": ("💳 Karta orqali", "💳 Картой", "💳 Карта арқылы"),
    "btn_confirm": ("✅ Tasdiqlash", "✅ Подтвердить", "✅ Растау"),
    "ph_main": ("Bo'limni tanlang", "Выберите раздел", "Бөлімді таңдаңыз"),
    "ph_address": ("Yoki manzilni yozing", "Или напишите адрес", "Немесе мекенжайды жазыңыз"),
    # ---------- inline tugmalar ----------
    "ib_back": ("⬅️ Orqaga", "⬅️ Назад", "⬅️ Артқа"),
    "ib_qty": ("{qty} ta", "{qty} шт.", "{qty} дана"),
    "ib_add_to_cart": ("🛒 Savatga qo'shish", "🛒 В корзину", "🛒 Себетке қосу"),
    "ib_checkout": ("✅ Buyurtma berish", "✅ Оформить заказ", "✅ Тапсырыс беру"),
    "ib_clear": ("🗑 Tozalash", "🗑 Очистить", "🗑 Тазалау"),
    "ib_open_menu": ("🍽 Menyuni ochish", "🍽 Открыть меню", "🍽 Мәзірді ашу"),
    "ib_cancel_order": ("❌ №{id} ni bekor qilish", "❌ Отменить №{id}", "❌ №{id} тапсырыстан бас тарту"),
    "ib_feedback": ("✍️ Fikr-mulohaza yozish", "✍️ Написать отзыв", "✍️ Пікір жазу"),
    # ---------- bot profili (BotFather'dagi "About" va "Description" o'rniga avtomatik) ----------
    "profile_short": (
        "🍔 {cafe} — donar, burger, pitsa, shashlik va kofe. Yetkazib berish va olib ketish 📲",
        "🍔 {cafe} — донеры, бургеры, пицца, шашлык и кофе. Доставка и самовывоз 📲",
        "🍔 {cafe} — дөнер, бургер, пицца, кәуап және кофе. Жеткізу және өзі алып кету 📲",
    ),
    "profile_description": (
        "👋 {cafe} ga xush kelibsiz!\n\n🌯 Donarlar, 🍔 burgerlar, 🍕 pitsa, 🍢 shashlik, ☕️ kofe va desertlar.\n\n"
        "Bu yerda siz:\n• narxlari bilan menyuni ko'rasiz\n• yetkazib berish yoki olib ketish uchun buyurtma berasiz\n"
        "• buyurtma holatini kuzatasiz\n\n📍 {address}\n🕒 {hours}\n📞 {phone}{site}\n\n«Start» tugmasini bosing 👇",
        "👋 Добро пожаловать в {cafe}!\n\n🌯 Донеры, 🍔 бургеры, 🍕 пицца, 🍢 шашлык, ☕️ кофе и десерты.\n\n"
        "Здесь вы можете:\n• посмотреть меню с ценами\n• заказать доставку или самовывоз\n"
        "• следить за статусом заказа\n\n📍 {address}\n🕒 {hours}\n📞 {phone}{site}\n\nНажмите «Старт» 👇",
        "👋 {cafe} ботына қош келдіңіз!\n\n🌯 Дөнерлер, 🍔 бургерлер, 🍕 пицца, 🍢 кәуап, ☕️ кофе және десерттер.\n\n"
        "Мұнда сіз:\n• бағасы бар мәзірді көресіз\n• жеткізу немесе өзі алып кетуге тапсырыс бересіз\n"
        "• тапсырыс күйін бақылайсыз\n\n📍 {address}\n🕒 {hours}\n📞 {phone}{site}\n\n«Бастау» батырмасын басыңыз 👇",
    ),
    # ---------- start, yordam, kafe haqida ----------
    "welcome": (
        "Assalomu alaykum, <b>{name}</b>! 👋\n\n<b>{cafe}</b> botiga xush kelibsiz.\n"
        "Bu yerda menyuni ko'rib, bir necha bosishda buyurtma berishingiz mumkin 😋\n\n"
        "Quyidagi bo'limlardan birini tanlang 👇",
        "Здравствуйте, <b>{name}</b>! 👋\n\nДобро пожаловать в <b>{cafe}</b>.\n"
        "Здесь можно посмотреть меню и оформить заказ в пару нажатий 😋\n\n"
        "Выберите раздел ниже 👇",
        "Сәлеметсіз бе, <b>{name}</b>! 👋\n\n<b>{cafe}</b> ботына қош келдіңіз.\n"
        "Мұнда мәзірді қарап, бірнеше басу арқылы тапсырыс бере аласыз 😋\n\n"
        "Төмендегі бөлімдердің бірін таңдаңыз 👇",
    ),
    "cancelled": ("Bekor qilindi. Asosiy menyu 👇", "Отменено. Главное меню 👇", "Бас тартылды. Басты мәзір 👇"),
    "main_menu": ("Asosiy menyu 👇", "Главное меню 👇", "Басты мәзір 👇"),
    "help": (
        "ℹ️ <b>Qanday buyurtma beriladi</b>\n\n"
        "1. «🍽 Menyu» — kategoriya va taomni tanlang\n"
        "2. Sonini belgilab «🛒 Savatga qo'shish» ni bosing\n"
        "3. «🛒 Savat» — «✅ Buyurtma berish» ni bosing\n"
        "4. Manzil, telefon va to'lov usulini kiriting\n\n"
        "Buyurtma holati o'zgarganda bot sizga xabar beradi 🔔\n\n"
        "/start — bosh menyu\n/cancel — amalni bekor qilish\n/lang — tilni o'zgartirish",
        "ℹ️ <b>Как сделать заказ</b>\n\n"
        "1. «🍽 Меню» — выберите категорию и блюдо\n"
        "2. Укажите количество и нажмите «🛒 В корзину»\n"
        "3. «🛒 Корзина» — нажмите «✅ Оформить заказ»\n"
        "4. Укажите адрес, телефон и способ оплаты\n\n"
        "Когда статус заказа изменится, бот пришлёт уведомление 🔔\n\n"
        "/start — главное меню\n/cancel — отменить действие\n/lang — сменить язык",
        "ℹ️ <b>Тапсырысты қалай беруге болады</b>\n\n"
        "1. «🍽 Мәзір» — санат пен тағамды таңдаңыз\n"
        "2. Санын көрсетіп, «🛒 Себетке қосу» басыңыз\n"
        "3. «🛒 Себет» — «✅ Тапсырыс беру» басыңыз\n"
        "4. Мекенжайды, телефонды және төлем тәсілін көрсетіңіз\n\n"
        "Тапсырыс күйі өзгергенде бот хабарлайды 🔔\n\n"
        "/start — басты мәзір\n/cancel — әрекеттен бас тарту\n/lang — тілді ауыстыру",
    ),
    "about_address": ("📍 Manzil: {v}", "📍 Адрес: {v}", "📍 Мекенжай: {v}"),
    "about_hours": ("🕒 Ish vaqti: {v}", "🕒 Время работы: {v}", "🕒 Жұмыс уақыты: {v}"),
    "about_phone": ("📞 Telefon: {v}", "📞 Телефон: {v}", "📞 Телефон: {v}"),
    "about_site": ("🌐 Sayt (menyu va buyurtma): {v}", "🌐 Сайт (меню и заказ): {v}", "🌐 Сайт (мәзір және тапсырыс): {v}"),
    "about_delivery": ("🚚 Yetkazib berish narxi: {v}", "🚚 Стоимость доставки: {v}", "🚚 Жеткізу құны: {v}"),
    "about_min_order": ("🧾 Minimal buyurtma: {v}", "🧾 Минимальный заказ: {v}", "🧾 Ең аз тапсырыс: {v}"),
    "free": ("bepul", "бесплатно", "тегін"),
    "hours_always": ("har kuni, 24 soat", "ежедневно, круглосуточно", "күн сайын, тәулік бойы"),
    "hours": ("har kuni {open} – {close}", "ежедневно {open} – {close}", "күн сайын {open} – {close}"),
    "contacts": (
        "📞 <b>Biz bilan bog'lanish</b>\n\nTelefon: {phone}\n\n"
        "Taklif yoki shikoyatingiz bo'lsa, quyidagi tugma orqali yozib qoldiring — "
        "xabaringiz to'g'ridan-to'g'ri ma'muriyatga yetkaziladi 👇",
        "📞 <b>Связаться с нами</b>\n\nТелефон: {phone}\n\n"
        "Если у вас есть предложение или жалоба, напишите через кнопку ниже — "
        "сообщение получит администрация 👇",
        "📞 <b>Бізбен байланыс</b>\n\nТелефон: {phone}\n\n"
        "Ұсыныс немесе шағымыңыз болса, төмендегі батырма арқылы жазыңыз — "
        "хабарламаңыз әкімшілікке жетеді 👇",
    ),
    "feedback_ask": ("✍️ Fikringizni yozib yuboring:", "✍️ Напишите ваш отзыв:", "✍️ Пікіріңізді жазыңыз:"),
    "feedback_thanks": (
        "Rahmat! Fikringiz qabul qilindi 🙏",
        "Спасибо! Ваш отзыв принят 🙏",
        "Рахмет! Пікіріңіз қабылданды 🙏",
    ),
    "feedback_text_only": (
        "Iltimos, fikringizni matn ko'rinishida yozing.",
        "Пожалуйста, напишите отзыв текстом.",
        "Пікіріңізді мәтінмен жазыңыз.",
    ),
    "staff_feedback": (
        "✍️ <b>Yangi fikr-mulohaza</b>\n👤 {sender}\n\n{text}",
        "✍️ <b>Новый отзыв</b>\n👤 {sender}\n\n{text}",
        "✍️ <b>Жаңа пікір</b>\n👤 {sender}\n\n{text}",
    ),
    # ---------- menyu ----------
    "menu_title": (
        "🍽 <b>Menyu</b>\n\nKategoriyani tanlang:",
        "🍽 <b>Меню</b>\n\nВыберите категорию:",
        "🍽 <b>Мәзір</b>\n\nСанатты таңдаңыз:",
    ),
    "menu_empty": (
        "😔 Hozircha menyu bo'sh. Birozdan so'ng qayta urinib ko'ring.",
        "😔 Меню пока пустое. Попробуйте чуть позже.",
        "😔 Мәзір әзірге бос. Сәл кейінірек қайталап көріңіз.",
    ),
    "category_empty": (
        "Bu bo'limda hozircha taom yo'q",
        "В этой категории пока нет блюд",
        "Бұл санатта әзірге тағам жоқ",
    ),
    "choose_product": (
        "<b>{cat}</b>\n\nTaomni tanlang:",
        "<b>{cat}</b>\n\nВыберите блюдо:",
        "<b>{cat}</b>\n\nТағамды таңдаңыз:",
    ),
    "product_unavailable": ("Bu taom hozir mavjud emas", "Это блюдо сейчас недоступно", "Бұл тағам қазір жоқ"),
    "price_line": ("💰 Narxi: <b>{price}</b>", "💰 Цена: <b>{price}</b>", "💰 Бағасы: <b>{price}</b>"),
    "added_alert": (
        "✅ {name} × {qty} savatga qo'shildi",
        "✅ {name} × {qty} — в корзине",
        "✅ {name} × {qty} себетке қосылды",
    ),
    "added_text": (
        "✅ <b>{name} × {qty}</b> savatga qo'shildi!\n\nYana nimadir tanlaysizmi yoki buyurtma berasizmi?",
        "✅ <b>{name} × {qty}</b> — в корзине!\n\nВыберете что-нибудь ещё или оформите заказ?",
        "✅ <b>{name} × {qty}</b> себетке қосылды!\n\nТағы бірдеңе таңдайсыз ба, әлде тапсырыс бересіз бе?",
    ),
    # ---------- savat ----------
    "cart_empty": (
        "🛒 Savatingiz hozircha bo'sh.\n\n«🍽 Menyu» bo'limidan taom tanlang.",
        "🛒 Ваша корзина пока пуста.\n\nВыберите блюда в разделе «🍽 Меню».",
        "🛒 Себетіңіз әзірге бос.\n\n«🍽 Мәзір» бөлімінен тағам таңдаңыз.",
    ),
    "cart_title": ("🛒 <b>Savatingiz:</b>", "🛒 <b>Ваша корзина:</b>", "🛒 <b>Сіздің себетіңіз:</b>"),
    "cart_unavailable": (
        "{i}. <s>{name}</s> — hozir mavjud emas, buyurtmaga kirmaydi",
        "{i}. <s>{name}</s> — сейчас недоступно, не войдёт в заказ",
        "{i}. <s>{name}</s> — қазір жоқ, тапсырысқа кірмейді",
    ),
    "total": ("💰 <b>Jami: {v}</b>", "💰 <b>Итого: {v}</b>", "💰 <b>Барлығы: {v}</b>"),
    "cart_cleared": ("Savat tozalandi", "Корзина очищена", "Себет тазаланды"),
    # ---------- buyurtma berish ----------
    "closed": (
        "😴 Kechirasiz, hozir ishlamayapmiz.\nIsh vaqtimiz: {hours}",
        "😴 Извините, сейчас мы не работаем.\nВремя работы: {hours}",
        "😴 Кешіріңіз, қазір жұмыс істемейміз.\nЖұмыс уақыты: {hours}",
    ),
    "closed_notice": (
        "😴 Kafe hozir yopiq (ish vaqti: {hours}).\nBuyurtma berishingiz mumkin — kafe ochilganda ko'rib chiqamiz.",
        "😴 Сейчас кафе закрыто (время работы: {hours}).\nЗаказ можно оформить — мы обработаем его, когда откроемся.",
        "😴 Қазір кафе жабық (жұмыс уақыты: {hours}).\nТапсырыс беруге болады — кафе ашылғанда қарастырамыз.",
    ),
    "order_accepted_closed": (
        "🎉 Buyurtmangiz qabul qilindi! Raqami: <b>№{id}</b>\n\n"
        "😔 Uzr, kafe hozir yopiq. Ish vaqtimiz: {hours}.\n"
        "Kafe ochilishi bilan xodimimiz buyurtmangizni ko'rib chiqadi va siz bilan bog'lanadi. "
        "Holat o'zgarganda sizga xabar beramiz 🔔",
        "🎉 Заказ принят! Номер: <b>№{id}</b>\n\n"
        "😔 Извините, сейчас кафе закрыто. Время работы: {hours}.\n"
        "Как только мы откроемся, сотрудник обработает ваш заказ и свяжется с вами. "
        "Мы сообщим, когда статус изменится 🔔",
        "🎉 Тапсырысыңыз қабылданды! Нөмірі: <b>№{id}</b>\n\n"
        "😔 Кешіріңіз, қазір кафе жабық. Жұмыс уақыты: {hours}.\n"
        "Кафе ашылған соң қызметкер тапсырысыңызды қарастырып, сізбен хабарласады. "
        "Күйі өзгергенде хабарлаймыз 🔔",
    ),
    "nothing_to_order": (
        "Savatda buyurtma qilish mumkin bo'lgan taom yo'q",
        "В корзине нет доступных блюд",
        "Себетте тапсырыс беруге болатын тағам жоқ",
    ),
    "min_order": (
        "Minimal buyurtma summasi — {min}.\nSavatda: {total}",
        "Минимальная сумма заказа — {min}.\nВ корзине: {total}",
        "Ең аз тапсырыс сомасы — {min}.\nСебетте: {total}",
    ),
    "ask_delivery_type": (
        "🚚 Buyurtmani qanday olmoqchisiz?",
        "🚚 Как хотите получить заказ?",
        "🚚 Тапсырысты қалай алғыңыз келеді?",
    ),
    "ask_address": (
        "📍 Yetkazib berish manzilini yuboring (yetkazish narxi: {price}).\n\n"
        "«📍 Joylashuvni yuborish» tugmasini bosing yoki manzilni yozing.\n"
        "<i>Masalan: Navoiy ko'chasi, 12-uy, 34-xonadon</i>",
        "📍 Отправьте адрес доставки (стоимость доставки: {price}).\n\n"
        "Нажмите «📍 Отправить геолокацию» или напишите адрес.\n"
        "<i>Например: ул. Абая, д. 12, кв. 34</i>",
        "📍 Жеткізу мекенжайын жіберіңіз (жеткізу құны: {price}).\n\n"
        "«📍 Геолокация жіберу» батырмасын басыңыз немесе мекенжайды жазыңыз.\n"
        "<i>Мысалы: Абай к-сі, 12-үй, 34-пәтер</i>",
    ),
    "choose_button": (
        "Iltimos, quyidagi tugmalardan birini tanlang 👇",
        "Пожалуйста, выберите вариант ниже 👇",
        "Төмендегі батырмалардың бірін таңдаңыз 👇",
    ),
    "address_short": (
        "Manzil juda qisqa. Iltimos, to'liqroq yozing yoki joylashuvni yuboring.",
        "Адрес слишком короткий. Напишите подробнее или отправьте геолокацию.",
        "Мекенжай тым қысқа. Толығырақ жазыңыз немесе геолокация жіберіңіз.",
    ),
    "address_invalid": (
        "Iltimos, joylashuvni yuboring yoki manzilni matn ko'rinishida yozing.",
        "Пожалуйста, отправьте геолокацию или напишите адрес текстом.",
        "Геолокация жіберіңіз немесе мекенжайды мәтінмен жазыңыз.",
    ),
    "ask_phone": (
        "📱 Telefon raqamingizni yuboring.\n\n«📱 Raqamni yuborish» tugmasini bosing yoki yozing.\n"
        "<i>Masalan: {example}</i>",
        "📱 Отправьте ваш номер телефона.\n\nНажмите «📱 Отправить номер» или напишите его.\n"
        "<i>Например: {example}</i>",
        "📱 Телефон нөміріңізді жіберіңіз.\n\n«📱 Нөмірді жіберу» батырмасын басыңыз немесе жазыңыз.\n"
        "<i>Мысалы: {example}</i>",
    ),
    "phone_bad": (
        "❗️ Raqam noto'g'ri ko'rinishda. Masalan: <b>{example}</b>",
        "❗️ Неверный формат номера. Например: <b>{example}</b>",
        "❗️ Нөмір қате форматта. Мысалы: <b>{example}</b>",
    ),
    "phone_invalid": (
        "Iltimos, telefon raqamingizni yuboring.",
        "Пожалуйста, отправьте номер телефона.",
        "Телефон нөміріңізді жіберіңіз.",
    ),
    "ask_payment": ("💳 To'lov usulini tanlang:", "💳 Выберите способ оплаты:", "💳 Төлем тәсілін таңдаңыз:"),
    "payment_invalid": (
        "Iltimos, to'lov usulini tanlang 👇",
        "Пожалуйста, выберите способ оплаты 👇",
        "Төлем тәсілін таңдаңыз 👇",
    ),
    "ask_comment": (
        "💬 Buyurtmaga izoh qoldirasizmi?\n<i>Masalan: «piyozsiz», «domofon 25»</i>\n\n"
        "Yozing yoki «⏭ O'tkazib yuborish» ni bosing.",
        "💬 Хотите оставить комментарий к заказу?\n<i>Например: «без лука», «домофон 25»</i>\n\n"
        "Напишите или нажмите «⏭ Пропустить».",
        "💬 Тапсырысқа түсініктеме қалдырасыз ба?\n<i>Мысалы: «пиязсыз», «домофон 25»</i>\n\n"
        "Жазыңыз немесе «⏭ Өткізіп жіберу» басыңыз.",
    ),
    "comment_invalid": (
        "Izohni matn ko'rinishida yozing yoki «⏭ O'tkazib yuborish» ni bosing.",
        "Напишите комментарий текстом или нажмите «⏭ Пропустить».",
        "Түсініктемені мәтінмен жазыңыз немесе «⏭ Өткізіп жіберу» басыңыз.",
    ),
    "cart_became_empty": (
        "🛒 Savatingiz bo'sh. Iltimos, menyudan taom tanlang.",
        "🛒 Корзина пуста. Пожалуйста, выберите блюда в меню.",
        "🛒 Себетіңіз бос. Мәзірден тағам таңдаңыз.",
    ),
    "check_order": (
        "📝 <b>Buyurtmangizni tekshiring:</b>",
        "📝 <b>Проверьте заказ:</b>",
        "📝 <b>Тапсырысыңызды тексеріңіз:</b>",
    ),
    "order_accepted": (
        "🎉 <b>Buyurtmangiz qabul qilindi!</b>\n\nBuyurtma raqami: <b>№{id}</b>\n"
        "Tez orada operatorimiz buyurtmani tasdiqlaydi. Holat o'zgarganda sizga xabar beramiz 🔔",
        "🎉 <b>Заказ принят!</b>\n\nНомер заказа: <b>№{id}</b>\n"
        "Оператор скоро подтвердит заказ. Мы сообщим, когда статус изменится 🔔",
        "🎉 <b>Тапсырысыңыз қабылданды!</b>\n\nТапсырыс нөмірі: <b>№{id}</b>\n"
        "Оператор жақын арада тапсырысты растайды. Күйі өзгергенде хабарлаймыз 🔔",
    ),
    "confirm_invalid": (
        "Buyurtmani tasdiqlang yoki bekor qiling 👇",
        "Подтвердите или отмените заказ 👇",
        "Тапсырысты растаңыз немесе бас тартыңыз 👇",
    ),
    # ---------- to'lov ----------
    "pay_kaspi": ("🔴 Kaspi o'tkazma", "🔴 Kaspi перевод", "🔴 Kaspi аударым"),
    "pay_kaspi_qr": ("🔴 Kaspi QR", "🔴 Kaspi QR", "🔴 Kaspi QR"),
    "pay_halyk": ("🟢 Halyk o'tkazma", "🟢 Halyk (Народный) перевод", "🟢 Halyk аударым"),
    "pay_remote": ("📲 Masofaviy to'lov (udalyonka)", "📲 Удалённая оплата", "📲 Қашықтан төлеу"),
    "pay_transfer_m": ("💸 Perevod (o'tkazma)", "💸 Перевод", "💸 Аударым"),
    "pay_remote_kaspi": ("📲 Kaspi masofaviy to'lov", "📲 Kaspi удалённая оплата", "📲 Kaspi қашықтан төлеу"),
    "pay_remote_halyk": ("📲 Halyk masofaviy to'lov", "📲 Halyk удалённая оплата", "📲 Halyk қашықтан төлеу"),
    "pay_on_receipt": ("💵 Naqd pul (olganda)", "💵 Наличные (при получении)", "💵 Қолма-қол (алған кезде)"),
    "bank_kaspi": ("🔴 Kaspi", "🔴 Kaspi", "🔴 Kaspi"),
    "bank_halyk": ("🟢 Halyk (Xalq banki)", "🟢 Halyk (Народный)", "🟢 Halyk (Халық банкі)"),
    "bank_any": ("Kaspi / Halyk", "Kaspi / Halyk", "Kaspi / Halyk"),
    "pay_no_account": (
        "Raqamni kafedan so'rang — tez orada yozamiz.",
        "Реквизиты уточните у кафе — мы скоро напишем.",
        "Деректемелерді кафеден сұраңыз — жақында жазамыз.",
    ),
    "set_transfer_hint": (
        "mijozga shu raqamlar ko'rsatiladi:",
        "клиенту показываются эти номера:",
        "клиентке осы нөмірлер көрсетіледі:",
    ),
    "ask_remote_bank": (
        "📲 Qaysi bank orqali to'laysiz? Hisob (счёт) shu bank ilovasiga yuboriladi.",
        "📲 Через какой банк оплатите? Счёт выставим в приложение этого банка.",
        "📲 Қай банк арқылы төлейсіз? Шот осы банк қосымшасына жіберіледі.",
    ),
    "cash_off_note": (
        "ℹ️ Hozir naqd pul qabul qilinmaydi — onlayn to'lovni tanlang.",
        "ℹ️ Сейчас наличные не принимаем — выберите онлайн-оплату.",
        "ℹ️ Қазір қолма-қол ақша қабылданбайды — онлайн төлемді таңдаңыз.",
    ),
    "prepay_note": (
        "👨‍🍳 Buyurtma to'lov tasdiqlangandan keyin tayyorlanadi.",
        "👨‍🍳 Заказ начнём готовить после подтверждения оплаты.",
        "👨‍🍳 Тапсырыс төлем расталғаннан кейін дайындалады.",
    ),
    "ask_remote_phone": (
        "📲 {bank}'ga ulangan telefon raqamingizni yuboring — shu raqamga to'lov uchun hisob (счёт) yuboramiz.",
        "📲 Отправьте номер телефона, привязанный к {bank}, — мы выставим на него счёт для оплаты.",
        "📲 {bank} қосымшасына байланған телефон нөміріңізді жіберіңіз — осы нөмірге төлем шотын жібереміз.",
    ),
    "pay_title": (
        "💳 <b>Buyurtma №{id} uchun to'lov</b>\nSumma: <b>{total}</b>",
        "💳 <b>Оплата заказа №{id}</b>\nСумма: <b>{total}</b>",
        "💳 <b>№{id} тапсырысты төлеу</b>\nСомасы: <b>{total}</b>",
    ),
    "pay_transfer": (
        "{method} — shu raqamga o'tkazing:\n<code>{phone}</code>\nQabul qiluvchi: {name}",
        "{method} по номеру:\n<code>{phone}</code>\nПолучатель: {name}",
        "{method} — осы нөмірге аударыңыз:\n<code>{phone}</code>\nАлушы: {name}",
    ),
    "pay_qr": (
        "{method} — Kaspi ilovasida QR-kodni skanerlang va to'lang.",
        "{method} — отсканируйте QR-код в приложении Kaspi и оплатите.",
        "{method} — Kaspi қосымшасында QR-кодты сканерлеп, төлеңіз.",
    ),
    "pay_send_receipt": (
        "To'lagandan keyin <b>chek skrinshotini</b> shu yerga yuboring 📸",
        "После оплаты отправьте сюда <b>скриншот чека</b> 📸",
        "Төлегеннен кейін <b>чек скриншотын</b> осында жіберіңіз 📸",
    ),
    "pay_remote_info": (
        "📲 Hisobni (счёт) {bank} raqamingizga yuboramiz: <code>{phone}</code>\n"
        "Hisob yuborilishi bilan sizga xabar beramiz 🔔",
        "📲 Мы выставим счёт в {bank} на ваш номер: <code>{phone}</code>\n"
        "Как только счёт будет отправлен, мы сообщим вам 🔔",
        "📲 Шотты {bank} нөміріңізге жібереміз: <code>{phone}</code>\n"
        "Шот жіберілген бойда сізге хабарлаймыз 🔔",
    ),
    "n_invoice_sent": (
        "📤 Buyurtma №{id} uchun hisob {bank} ilovangizga yuborildi: <code>{phone}</code>\n"
        "Summa: <b>{total}</b>\n\n"
        "Ilovada hisobni to'lang va <b>chek skrinshotini</b> shu yerga yuboring 📸 yoki «✅ To'ladim» ni bosing.",
        "📤 Счёт по заказу №{id} отправлен в ваше приложение {bank}: <code>{phone}</code>\n"
        "Сумма: <b>{total}</b>\n\n"
        "Оплатите счёт и отправьте сюда <b>скриншот чека</b> 📸 или нажмите «✅ Я оплатил(а)».",
        "📤 №{id} тапсырыс бойынша шот {bank} қосымшаңызға жіберілді: <code>{phone}</code>\n"
        "Сомасы: <b>{total}</b>\n\n"
        "Шотты төлеп, <b>чек скриншотын</b> осында жіберіңіз 📸 немесе «✅ Төледім» басыңыз.",
    ),
    "ib_i_paid": ("✅ To'ladim", "✅ Я оплатил(а)", "✅ Төледім"),
    "paid_claim_thanks": (
        "🙏 Rahmat! To'lovni tekshiryapmiz — tasdiqlangach xabar beramiz.",
        "🙏 Спасибо! Проверяем оплату — сообщим, как только подтвердим.",
        "🙏 Рахмет! Төлемді тексеріп жатырмыз — расталған соң хабарлаймыз.",
    ),
    "staff_paid_claim": (
        "💬 Mijoz buyurtma <b>№{id}</b> uchun to'laganini aytyapti ({method} · {total}). Tekshirib, tasdiqlang.",
        "💬 Клиент сообщает, что оплатил заказ <b>№{id}</b> ({method} · {total}). Проверьте и подтвердите.",
        "💬 Клиент <b>№{id}</b> тапсырысты төлегенін хабарлады ({method} · {total}). Тексеріп, растаңыз.",
    ),
    "n_cash_refused": (
        "😔 Kechirasiz, hozir naqd pul qabul qila olmaymiz.\nBuyurtma №{id} uchun onlayn to'lov usulini tanlang 👇",
        "😔 Извините, сейчас мы не можем принять наличные.\nВыберите, пожалуйста, онлайн-оплату для заказа №{id} 👇",
        "😔 Кешіріңіз, қазір қолма-қол ақша қабылдай алмаймыз.\n№{id} тапсырыс үшін онлайн төлем тәсілін таңдаңыз 👇",
    ),
    "n_cash_cooking": (
        "✅ Naqd to'lovni qabul qilamiz! Buyurtmangiz №{id} tayyorlanmoqda 👨‍🍳\nPulni buyurtmani olganingizda to'laysiz.",
        "✅ Оплату наличными принимаем! Ваш заказ №{id} уже готовится 👨‍🍳\nОплатите при получении.",
        "✅ Қолма-қол төлемді қабылдаймыз! №{id} тапсырысыңыз дайындалуда 👨‍🍳\nТөлемді алған кезде жасайсыз.",
    ),
    "staff_method_chosen": (
        "💳 Mijoz buyurtma <b>№{id}</b> uchun to'lov usulini tanladi: {method}",
        "💳 Клиент выбрал способ оплаты для заказа <b>№{id}</b>: {method}",
        "💳 Клиент <b>№{id}</b> тапсырыс үшін төлем тәсілін таңдады: {method}",
    ),
    "pay_cooking_after": (
        "👨‍🍳 To'lov tasdiqlanishi bilan buyurtmangizni tayyorlashni boshlaymiz.",
        "👨‍🍳 Как только оплата подтвердится, начнём готовить ваш заказ.",
        "👨‍🍳 Төлем расталған бойда тапсырысыңызды дайындауды бастаймыз.",
    ),
    "receipt_thanks": (
        "🧾 Rahmat! Chek adminga yuborildi. To'lov tasdiqlangach, xabar beramiz 🔔",
        "🧾 Спасибо! Чек отправлен администратору. Сообщим, когда оплата подтвердится 🔔",
        "🧾 Рахмет! Чек әкімшіге жіберілді. Төлем расталғанда хабарлаймыз 🔔",
    ),
    "receipt_expected": (
        "Iltimos, chekni <b>rasm (skrinshot)</b> ko'rinishida yuboring 📸",
        "Пожалуйста, отправьте чек <b>фото (скриншотом)</b> 📸",
        "Чекті <b>сурет (скриншот)</b> ретінде жіберіңіз 📸",
    ),
    "ib_pay_order": ("💳 №{id} uchun to'lash / chek", "💳 Оплатить №{id} / чек", "💳 №{id} төлеу / чек"),
    "staff_receipt": (
        "🧾 <b>Buyurtma №{id} uchun chek</b>\n{method} · {total}",
        "🧾 <b>Чек по заказу №{id}</b>\n{method} · {total}",
        "🧾 <b>№{id} тапсырыс чегі</b>\n{method} · {total}",
    ),
    "od_pay_wait": ("⏳ to'lov kutilmoqda", "⏳ ожидает оплаты", "⏳ төлем күтілуде"),
    "od_pay_done": ("✅ to'langan", "✅ оплачено", "✅ төленді"),
    "od_receipt": ("🧾 Mijoz chek yubordi", "🧾 Клиент отправил чек", "🧾 Клиент чек жіберді"),
    "od_remote_phone": (
        "📲 {bank} hisob (счёт) yuborish raqami: <code>{v}</code>",
        "📲 Выставить счёт {bank} на номер: <code>{v}</code>",
        "📲 {bank} шотын жіберу нөмірі: <code>{v}</code>",
    ),
    "od_invoice_wait": ("📤 Hisob hali yuborilmagan", "📤 Счёт ещё не отправлен", "📤 Шот әлі жіберілмеді"),
    "od_invoice_sent": ("📤 Hisob yuborildi ✅", "📤 Счёт отправлен ✅", "📤 Шот жіберілді ✅"),
    "od_cash_refused": (
        "❌ Naqd qabul qilinmadi — mijoz onlayn to'lovni tanlayapti",
        "❌ Наличные не приняты — клиент выбирает онлайн-оплату",
        "❌ Қолма-қол қабылданбады — клиент онлайн төлемді таңдауда",
    ),
    "act_invoice": ("📤 Hisob yuborildi", "📤 Счёт отправлен", "📤 Шот жіберілді"),
    "act_cash_ok": ("✅ Naqd qabul — tayyorlash", "✅ Наличные принимаем — готовить", "✅ Қолма-қол қабылдаймыз — дайындау"),
    "act_cash_no": ("💳 Naqd qabul qilmaymiz", "💳 Наличные не принимаем", "💳 Қолма-қол қабылдамаймыз"),
    "st_awaiting_payment": ("💳 To'lov kutilmoqda", "💳 Ожидает оплаты", "💳 Төлем күтілуде"),
    "act_paid": ("✅ To'lov olindi — tayyorlash", "✅ Оплата получена — готовить", "✅ Төлем алынды — дайындау"),
    "n_paid_cooking": (
        "✅ To'lov qabul qilindi! Buyurtmangiz №{id} tayyorlanmoqda 👨‍🍳",
        "✅ Оплата получена! Ваш заказ №{id} уже готовится 👨‍🍳",
        "✅ Төлем қабылданды! №{id} тапсырысыңыз дайындалуда 👨‍🍳",
    ),
    # ---------- admin: to'lov sozlamalari ----------
    "adm_payments": ("💳 To'lov sozlamalari", "💳 Настройки оплаты", "💳 Төлем баптаулары"),
    "adm_tables": ("🪑 Stol QR kodlari", "🪑 QR-коды для столов", "🪑 Үстел QR-кодтары"),
    "ask_tables": (
        "🪑 Kafeda nechta stol bor? Sonini yozing (masalan 10) — har bir stol uchun QR kod yuboraman.\n\n"
        "Mijoz QR'ni skanerlasa, sayt menyusi ochiladi va buyurtma shu stol raqami bilan keladi.",
        "🪑 Сколько столов в кафе? Напишите число (например 10) — пришлю QR-код для каждого стола.\n\n"
        "Клиент сканирует QR — на телефоне открывается меню, а заказ приходит с номером стола.",
        "🪑 Кафеде қанша үстел бар? Санын жазыңыз (мысалы 10) — әр үстелге QR-код жіберемін.\n\n"
        "Клиент QR-ды сканерлесе, телефонда мәзір ашылады, ал тапсырыс үстел нөмірімен келеді.",
    ),
    "tables_bad": (
        "1 dan 60 gacha son yozing, masalan: 10",
        "Напишите число от 1 до 60, например: 10",
        "1-ден 60-қа дейін сан жазыңыз, мысалы: 10",
    ),
    "tables_making": ("⏳ QR kodlar tayyorlanmoqda...", "⏳ Готовлю QR-коды...", "⏳ QR-кодтар дайындалуда..."),
    "tables_done": (
        "✅ Tayyor! Rasmlarni chop eting va har bir stolga o'z QR kodini qo'ying.\n\n"
        "Menyuni botda o'zgartirsangiz, QR orqali ochiladigan menyu ham o'zi yangilanadi — qayta chop etish shart emas.",
        "✅ Готово! Распечатайте и поставьте на каждый стол его QR-код.\n\n"
        "Когда вы меняете меню в боте, меню по QR обновляется само — перепечатывать не нужно.",
        "✅ Дайын! Басып шығарып, әр үстелге өз QR-кодын қойыңыз.\n\n"
        "Мәзірді ботта өзгертсеңіз, QR арқылы ашылатын мәзір де өзі жаңарады — қайта басып шығару қажет емес.",
    ),
    "tables_no_site": (
        "🌐 Sayt manzili hali yo'q. Railway'da: servis → Settings → Networking → Generate Domain, "
        "keyin botni qayta ishga tushiring (Deployments → Redeploy). O'z domeningiz bo'lsa, Variables'ga "
        "SITE_URL=https://... yozing.",
        "🌐 Адрес сайта ещё не настроен. В Railway: сервис → Settings → Networking → Generate Domain, "
        "затем перезапустите бота (Deployments → Redeploy). Если у вас свой домен, добавьте в Variables "
        "SITE_URL=https://...",
        "🌐 Сайт мекенжайы әлі жоқ. Railway-де: сервис → Settings → Networking → Generate Domain, "
        "содан кейін ботты қайта іске қосыңыз (Deployments → Redeploy). Өз доменіңіз болса, Variables-қа "
        "SITE_URL=https://... жазыңыз.",
    ),
    "qr_photo_caption": ("🪑 {n}-stol", "🪑 Стол №{n}", "🪑 Үстел №{n}"),
    "seo_title": (
        "{cafe} — menyu, yetkazib berish va onlayn buyurtma{city}",
        "{cafe} — меню, доставка и заказ онлайн{city}",
        "{cafe} — мәзір, жеткізу және онлайн тапсырыс{city}",
    ),
    "seo_description": (
        "{cafe}: menyu va narxlar, yetkazib berish, olib ketish va kafeda yeyish. Saytda bir daqiqada buyurtma bering. "
        "Manzil: {address}. Tel.: {phone}.",
        "{cafe}: меню и цены, доставка, самовывоз и еда в кафе. Закажите онлайн за минуту. "
        "Адрес: {address}. Тел.: {phone}.",
        "{cafe}: мәзір мен бағалар, жеткізу, алып кету және кафеде тамақтану. Сайттан бір минутта тапсырыс беріңіз. "
        "Мекенжай: {address}. Тел.: {phone}.",
    ),
    "qr_table_title": ("{n}-STOL", "СТОЛ №{n}", "ҮСТЕЛ №{n}"),
    "qr_scan": (
        "Kamerani qarating — menyu ochiladi",
        "Наведите камеру — откроется меню",
        "Камераны бағыттаңыз — мәзір ашылады",
    ),
    "pay_settings_title": (
        "💳 <b>To'lov sozlamalari</b>\n\nMijozlarga faqat to'ldirilgan va yoqilgan usullar ko'rinadi.",
        "💳 <b>Настройки оплаты</b>\n\nКлиенты видят только заполненные и включённые способы.",
        "💳 <b>Төлем баптаулары</b>\n\nКлиенттерге тек толтырылған және қосылған тәсілдер көрінеді.",
    ),
    "set_phone": ("📞 Raqam", "📞 Номер", "📞 Нөмір"),
    "set_name": ("👤 Ism", "👤 Получатель", "👤 Алушы"),
    "set_qr": ("📷 QR yuklash", "📷 Загрузить QR", "📷 QR жүктеу"),
    "set_on": ("✅ yoqilgan", "✅ включено", "✅ қосулы"),
    "set_off": ("❌ o'chirilgan", "❌ выключено", "❌ өшірулі"),
    "set_not_filled": ("— kiritilmagan", "— не заполнено", "— толтырылмаған"),
    "set_qr_yes": ("✅ QR yuklangan", "✅ QR загружен", "✅ QR жүктелген"),
    "set_toggle": ("🔁 Yoqish / o'chirish", "🔁 Вкл / выкл", "🔁 Қосу / өшіру"),
    "set_cash_yes": ("✅ qabul qilamiz", "✅ принимаем", "✅ қабылдаймыз"),
    "set_cash_no": ("❌ qabul qilmaymiz", "❌ не принимаем", "❌ қабылдамаймыз"),
    "ask_set_phone": (
        "{method}\n\nYangi telefon raqamini yozing (masalan {example}).\n"
        "Bu usulni o'chirish uchun «⏭ O'tkazib yuborish» ni bosing.",
        "{method}\n\nНапишите новый номер телефона (например {example}).\n"
        "Чтобы отключить этот способ, нажмите «⏭ Пропустить».",
        "{method}\n\nЖаңа телефон нөмірін жазыңыз (мысалы {example}).\n"
        "Бұл тәсілді өшіру үшін «⏭ Өткізіп жіберу» басыңыз.",
    ),
    "ask_set_name": (
        "{method}\n\nQabul qiluvchining ismini yozing (masalan: Бекзат Б.):",
        "{method}\n\nНапишите имя получателя (например: Бекзат Б.):",
        "{method}\n\nАлушының атын жазыңыз (мысалы: Бекзат Б.):",
    ),
    "ask_set_qr": (
        "{method}\n\nKaspi QR-kod rasmini yuboring.\nQR'ni olib tashlash uchun «⏭ O'tkazib yuborish» ni bosing.",
        "{method}\n\nОтправьте изображение Kaspi QR-кода.\nЧтобы убрать QR, нажмите «⏭ Пропустить».",
        "{method}\n\nKaspi QR-код суретін жіберіңіз.\nQR-ды алып тастау үшін «⏭ Өткізіп жіберу» басыңыз.",
    ),
    # ---------- buyurtma tafsilotlari ----------
    "od_type": ("🚚 Turi: <b>{v}</b>", "🚚 Получение: <b>{v}</b>", "🚚 Түрі: <b>{v}</b>"),
    "type_delivery": ("Yetkazib berish", "Доставка", "Жеткізу"),
    "type_pickup": ("Olib ketish", "Самовывоз", "Өзі алып кету"),
    "type_dinein": ("Kafeda yeydi", "В кафе (за столом)", "Кафеде жейді"),
    "od_table": ("🪑 Stol: <b>№{v}</b>", "🪑 Стол: <b>№{v}</b>", "🪑 Үстел: <b>№{v}</b>"),
    "od_arrival": ("⏱ Keladi: <b>{v}</b>", "⏱ Придёт: <b>{v}</b>", "⏱ Келеді: <b>{v}</b>"),
    "arrive_here": ("allaqachon kafeda", "уже в кафе", "кафеде отыр"),
    "arrive_in": ("{n} daqiqadan keyin", "через {n} мин", "{n} минуттан кейін"),
    "ask_arrival": (
        "⏱ Qachon kelasiz? Buyurtmani kelishingizga tayyorlab qo'yamiz.",
        "⏱ Когда придёте? Приготовим заказ к вашему приходу.",
        "⏱ Қашан келесіз? Тапсырысты келуіңізге дайындап қоямыз.",
    ),
    "ask_table": (
        "🪑 Stol raqamini yozing (stolda yozilgan) yoki «⏭ O'tkazib yuborish» ni bosing.",
        "🪑 Напишите номер стола (он указан на столе) или нажмите «⏭ Пропустить».",
        "🪑 Үстел нөмірін жазыңыз (үстелде жазылған) немесе «⏭ Өткізіп жіберу» басыңыз.",
    ),
    "table_bad": (
        "Stol raqamini qisqa yozing, masalan: 5",
        "Напишите номер стола коротко, например: 5",
        "Үстел нөмірін қысқа жазыңыз, мысалы: 5",
    ),
    "od_map": ("🗺 Xarita: {v}", "🗺 Карта: {v}", "🗺 Карта: {v}"),
    "od_location_sent": (
        "📍 Manzil: lokatsiya yuborildi",
        "📍 Адрес: отправлена геолокация",
        "📍 Мекенжай: геолокация жіберілді",
    ),
    "od_payment": ("💳 To'lov: {v}", "💳 Оплата: {v}", "💳 Төлем: {v}"),
    "od_comment": ("💬 Izoh: {v}", "💬 Комментарий: {v}", "💬 Түсініктеме: {v}"),
    "od_items": ("<b>🍽 Taomlar:</b>", "<b>🍽 Блюда:</b>", "<b>🍽 Тағамдар:</b>"),
    "od_items_total": ("Taomlar: {v}", "Блюда: {v}", "Тағамдар: {v}"),
    "od_delivery": ("Yetkazib berish: {v}", "Доставка: {v}", "Жеткізу: {v}"),
    "staff_order_title": ("🧾 <b>Buyurtma №{id}</b>", "🧾 <b>Заказ №{id}</b>", "🧾 <b>Тапсырыс №{id}</b>"),
    "staff_customer": ("👤 Mijoz: {v}", "👤 Клиент: {v}", "👤 Клиент: {v}"),
    "staff_after_hours": (
        "🌙 <b>Ish vaqtidan tashqari buyurtma</b> — mijozga kafe yopiqligi aytildi",
        "🌙 <b>Заказ в нерабочее время</b> — клиенту сообщили, что кафе закрыто",
        "🌙 <b>Жұмыс уақытынан тыс тапсырыс</b> — клиентке кафе жабық екені айтылды",
    ),
    "staff_from_site": ("🌐 saytdan", "🌐 с сайта", "🌐 сайттан"),
    "staff_customer_lang": ("🌐 Mijoz tili: {v}", "🌐 Язык клиента: {v}", "🌐 Клиент тілі: {v}"),
    "staff_status": ("📌 Holat: <b>{v}</b>", "📌 Статус: <b>{v}</b>", "📌 Күйі: <b>{v}</b>"),
    "staff_customer_cancelled": (
        "❌ Mijoz buyurtma <b>№{id}</b> ni bekor qildi.",
        "❌ Клиент отменил заказ <b>№{id}</b>.",
        "❌ Клиент <b>№{id}</b> тапсырыстан бас тартты.",
    ),
    # ---------- buyurtma holatlari ----------
    "st_new": ("🆕 Yangi", "🆕 Новый", "🆕 Жаңа"),
    "st_cooking": ("👨‍🍳 Tayyorlanmoqda", "👨‍🍳 Готовится", "👨‍🍳 Дайындалуда"),
    "st_ready": ("✅ Tayyor", "✅ Готов", "✅ Дайын"),
    "st_delivering": ("🚚 Yo'lda", "🚚 В пути", "🚚 Жолда"),
    "st_done": ("🏁 Yakunlandi", "🏁 Завершён", "🏁 Аяқталды"),
    "st_cancelled": ("❌ Bekor qilingan", "❌ Отменён", "❌ Бас тартылды"),
    "act_cooking": ("👨‍🍳 Qabul qilish", "👨‍🍳 Принять", "👨‍🍳 Қабылдау"),
    "act_ready": ("✅ Tayyor", "✅ Готов", "✅ Дайын"),
    "act_delivering": ("🚚 Kuryerga berildi", "🚚 Передан курьеру", "🚚 Курьерге берілді"),
    "act_done": ("🏁 Yakunlash", "🏁 Завершить", "🏁 Аяқтау"),
    "act_cancelled": ("❌ Bekor qilish", "❌ Отменить", "❌ Бас тарту"),
    "act_cancel_confirm": ("❗️ Ha, bekor qilinsin", "❗️ Да, отменить", "❗️ Иә, бас тарту"),
    "n_cooking": (
        "👨‍🍳 Buyurtmangiz №{id} qabul qilindi va tayyorlanmoqda!",
        "👨‍🍳 Ваш заказ №{id} принят и уже готовится!",
        "👨‍🍳 №{id} тапсырысыңыз қабылданды және дайындалуда!",
    ),
    "n_ready_pickup": (
        "✅ Buyurtmangiz №{id} tayyor! Kafemizdan olib ketishingiz mumkin.\n📍 {address}",
        "✅ Ваш заказ №{id} готов! Можете забрать его.\n📍 {address}",
        "✅ №{id} тапсырысыңыз дайын! Келіп алуыңызға болады.\n📍 {address}",
    ),
    "n_ready_dinein": (
        "✅ Buyurtmangiz №{id} tayyor! Stolingizga olib boramiz 🍽 Yoqimli ishtaha!",
        "✅ Ваш заказ №{id} готов! Подаём к столу 🍽 Приятного аппетита!",
        "✅ №{id} тапсырысыңыз дайын! Үстеліңізге әкелеміз 🍽 Ас болсын!",
    ),
    "n_ready_delivery": (
        "✅ Buyurtmangiz №{id} tayyor va tez orada kuryerga topshiriladi.",
        "✅ Ваш заказ №{id} готов и скоро будет передан курьеру.",
        "✅ №{id} тапсырысыңыз дайын, жақында курьерге беріледі.",
    ),
    "n_delivering": (
        "🚚 Buyurtmangiz №{id} yo'lda! Kuryer tez orada yetib boradi.",
        "🚚 Ваш заказ №{id} в пути! Курьер скоро будет у вас.",
        "🚚 №{id} тапсырысыңыз жолда! Курьер жақында жетеді.",
    ),
    "n_done": (
        "🏁 Buyurtmangiz №{id} yakunlandi. Yoqimli ishtaha! 😋\nBizni tanlaganingiz uchun rahmat!",
        "🏁 Заказ №{id} завершён. Приятного аппетита! 😋\nСпасибо, что выбрали нас!",
        "🏁 №{id} тапсырыс аяқталды. Ас болсын! 😋\nБізді таңдағаныңызға рахмет!",
    ),
    "n_cancelled": (
        "❌ Afsuski, buyurtmangiz №{id} bekor qilindi.\nSavollar bo'lsa, qo'ng'iroq qiling: {phone}",
        "❌ К сожалению, заказ №{id} отменён.\nЕсли есть вопросы, позвоните: {phone}",
        "❌ Өкінішке орай, №{id} тапсырыстан бас тартылды.\nСұрақтар болса, қоңырау шалыңыз: {phone}",
    ),
    # ---------- mijozning buyurtmalari ----------
    "my_orders_empty": (
        "📦 Sizda hali buyurtmalar yo'q.\n\n«🍽 Menyu» bo'limidan birinchi buyurtmangizni bering 😋",
        "📦 У вас пока нет заказов.\n\nСделайте первый заказ в разделе «🍽 Меню» 😋",
        "📦 Сізде әзірге тапсырыс жоқ.\n\nАлғашқы тапсырысты «🍽 Мәзір» бөлімінен беріңіз 😋",
    ),
    "my_orders_title": (
        "📦 <b>So'nggi buyurtmalaringiz:</b>",
        "📦 <b>Ваши последние заказы:</b>",
        "📦 <b>Соңғы тапсырыстарыңыз:</b>",
    ),
    "order_not_found": ("Buyurtma topilmadi", "Заказ не найден", "Тапсырыс табылмады"),
    "cannot_cancel": (
        "Bu buyurtmani endi bekor qilib bo'lmaydi — u allaqachon tayyorlanmoqda.\n"
        "Iltimos, qo'ng'iroq qiling: {phone}",
        "Этот заказ уже нельзя отменить — он готовится.\nПожалуйста, позвоните: {phone}",
        "Бұл тапсырыстан енді бас тарту мүмкін емес — ол дайындалуда.\nҚоңырау шалыңыз: {phone}",
    ),
    "order_cancelled_alert": (
        "Buyurtma №{id} bekor qilindi",
        "Заказ №{id} отменён",
        "№{id} тапсырыстан бас тартылды",
    ),
    # ---------- xodimlar ----------
    "no_permission": (
        "Sizda bu amal uchun ruxsat yo'q",
        "У вас нет прав для этого действия",
        "Бұл әрекетке рұқсатыңыз жоқ",
    ),
    "status_already_changed": (
        "Bu buyurtma holati allaqachon o'zgargan",
        "Статус этого заказа уже изменён",
        "Бұл тапсырыстың күйі өзгеріп қойған",
    ),
    "confirm_cancel": ("Bekor qilishni tasdiqlang", "Подтвердите отмену", "Бас тартуды растаңыз"),
    "status_set": ("Holat: {v}", "Статус: {v}", "Күйі: {v}"),
    # ---------- boshqa ----------
    "use_menu": (
        "Kerakli bo'limni quyidagi menyudan tanlang 👇",
        "Выберите нужный раздел в меню ниже 👇",
        "Төмендегі мәзірден қажетті бөлімді таңдаңыз 👇",
    ),
    "in_state": (
        "Iltimos, so'ralgan ma'lumotni yuboring yoki «❌ Bekor qilish» tugmasini bosing.",
        "Пожалуйста, отправьте запрошенные данные или нажмите «❌ Отмена».",
        "Сұралған ақпаратты жіберіңіз немесе «❌ Бас тарту» басыңыз.",
    ),
    "stale_button": (
        "Bu tugma eskirgan. /start ni bosing.",
        "Эта кнопка устарела. Нажмите /start.",
        "Бұл батырма ескірген. /start басыңыз.",
    ),
    # ---------- admin panel ----------
    "adm_panel": (
        "⚙️ <b>Admin panel</b>\n\nKerakli bo'limni tanlang:",
        "⚙️ <b>Админ-панель</b>\n\nВыберите раздел:",
        "⚙️ <b>Әкімші панелі</b>\n\nБөлімді таңдаңыз:",
    ),
    "adm_stats": ("📊 Statistika", "📊 Статистика", "📊 Статистика"),
    "adm_orders": ("🧾 Faol buyurtmalar", "🧾 Активные заказы", "🧾 Белсенді тапсырыстар"),
    "adm_menu": ("📋 Menyuni boshqarish", "📋 Управление меню", "📋 Мәзірді басқару"),
    "adm_add_prod": ("➕ Taom qo'shish", "➕ Добавить блюдо", "➕ Тағам қосу"),
    "adm_add_cat": ("➕ Kategoriya qo'shish", "➕ Добавить категорию", "➕ Санат қосу"),
    "adm_broadcast": ("📢 Xabar yuborish", "📢 Рассылка", "📢 Хабарлама тарату"),
    "adm_del_cat": ("🗑 Kategoriyani o'chirish", "🗑 Удалить категорию", "🗑 Санатты жою"),
    "adm_rename": ("✏️ Nomi", "✏️ Название", "✏️ Атауы"),
    "adm_edit_hint": (
        "✏️ — nomini, 📝 — tavsifini o'zgartirish (bayroqcha — qaysi tilda)",
        "✏️ — изменить название, 📝 — описание (флаг — на каком языке)",
        "✏️ — атауын, 📝 — сипаттамасын өзгерту (жалауша — қай тілде)",
    ),
    "adm_hide": ("🚫 Menyudan yashirish", "🚫 Скрыть из меню", "🚫 Мәзірден жасыру"),
    "adm_show": ("✅ Menyuga qaytarish", "✅ Вернуть в меню", "✅ Мәзірге қайтару"),
    "adm_price": ("💰 Narxni o'zgartirish", "💰 Изменить цену", "💰 Бағасын өзгерту"),
    "adm_desc": ("📝 Tavsifni o'zgartirish", "📝 Изменить описание", "📝 Сипаттамасын өзгерту"),
    "adm_photo": ("📷 Rasmni o'zgartirish", "📷 Изменить фото", "📷 Суретін өзгерту"),
    "adm_delete": ("🗑 O'chirish", "🗑 Удалить", "🗑 Жою"),
    "adm_yes_delete": ("❗️ Ha, o'chirilsin", "❗️ Да, удалить", "❗️ Иә, жою"),
    "adm_no": ("⬅️ Yo'q", "⬅️ Нет", "⬅️ Жоқ"),
    "adm_send": ("✅ Yuborish", "✅ Отправить", "✅ Жіберу"),
    "stat_title": ("📊 <b>Statistika</b>", "📊 <b>Статистика</b>", "📊 <b>Статистика</b>"),
    "stat_today": ("<b>Bugun</b> ({date}):", "<b>Сегодня</b> ({date}):", "<b>Бүгін</b> ({date}):"),
    "stat_month": ("<b>Shu oy:</b>", "<b>Этот месяц:</b>", "<b>Осы ай:</b>"),
    "stat_orders": ("   Buyurtmalar: {n} ta", "   Заказов: {n}", "   Тапсырыстар: {n}"),
    "stat_revenue": ("   Tushum: {v}", "   Выручка: {v}", "   Түсім: {v}"),
    "stat_active": ("🧾 Faol buyurtmalar: {n} ta", "🧾 Активных заказов: {n}", "🧾 Белсенді тапсырыстар: {n}"),
    "stat_users": ("👥 Foydalanuvchilar: {n} ta", "👥 Пользователей: {n}", "👥 Пайдаланушылар: {n}"),
    "stat_top": (
        "🏆 <b>Oyning eng ko'p sotilgan taomlari:</b>",
        "🏆 <b>Самые популярные блюда месяца:</b>",
        "🏆 <b>Айдың ең көп сатылған тағамдары:</b>",
    ),
    "stat_top_row": ("{i}. {name} — {n} ta", "{i}. {name} — {n} шт.", "{i}. {name} — {n} дана"),
    "stat_note": (
        "<i>Bekor qilingan buyurtmalar hisobga olinmaydi.</i>",
        "<i>Отменённые заказы не учитываются.</i>",
        "<i>Бас тартылған тапсырыстар есепке алынбайды.</i>",
    ),
    "no_active_orders": ("✅ Hozir faol buyurtmalar yo'q.", "✅ Активных заказов нет.", "✅ Қазір белсенді тапсырыс жоқ."),
    "active_orders_title": (
        "🧾 <b>Faol buyurtmalar:</b>",
        "🧾 <b>Активные заказы:</b>",
        "🧾 <b>Белсенді тапсырыстар:</b>",
    ),
    "active_orders_hint": (
        "Batafsil ko'rish va holatni o'zgartirish uchun buyurtmani tanlang:",
        "Выберите заказ, чтобы посмотреть детали и изменить статус:",
        "Толығырақ көру және күйін өзгерту үшін тапсырысты таңдаңыз:",
    ),
    "ask_cat_name": (
        "Yangi kategoriya nomini yozing.\n<i>Masalan: 🍕 Pitsa</i>",
        "Напишите название новой категории.\n<i>Например: 🍕 Пицца</i>",
        "Жаңа санаттың атауын жазыңыз.\n<i>Мысалы: 🍕 Пицца</i>",
    ),
    "cat_added": (
        "✅ «{name}» kategoriyasi qo'shildi.",
        "✅ Категория «{name}» добавлена.",
        "✅ «{name}» санаты қосылды.",
    ),
    "cat_added_hint": (
        "Endi bu kategoriyaga taom qo'shing: «➕ Taom qo'shish».",
        "Теперь добавьте в неё блюда: «➕ Добавить блюдо».",
        "Енді осы санатқа тағам қосыңыз: «➕ Тағам қосу».",
    ),
    "manage_menu_title": (
        "📋 <b>Menyuni boshqarish</b>\n\nKategoriyani tanlang:",
        "📋 <b>Управление меню</b>\n\nВыберите категорию:",
        "📋 <b>Мәзірді басқару</b>\n\nСанатты таңдаңыз:",
    ),
    "no_categories": ("Hali kategoriya yo'q.", "Категорий пока нет.", "Әзірге санат жоқ."),
    "cat_products_count": (
        "Taomlar soni: {n}\n🚫 — menyuda ko'rinmaydi",
        "Блюд: {n}\n🚫 — скрыто из меню",
        "Тағамдар саны: {n}\n🚫 — мәзірде көрсетілмейді",
    ),
    "cat_no_products": (
        "Bu kategoriyada hali taom yo'q.",
        "В этой категории пока нет блюд.",
        "Бұл санатта әзірге тағам жоқ.",
    ),
    "cat_not_found": ("Kategoriya topilmadi", "Категория не найдена", "Санат табылмады"),
    "del_cat_ask": (
        "🗑 «{name}» kategoriyasi va undagi {n} ta taom o'chiriladi.\n\nIshonchingiz komilmi?",
        "🗑 Категория «{name}» и блюда в ней ({n}) будут удалены.\n\nВы уверены?",
        "🗑 «{name}» санаты және ондағы {n} тағам жойылады.\n\nСенімдісіз бе?",
    ),
    "cat_deleted": ("Kategoriya o'chirildi", "Категория удалена", "Санат жойылды"),
    "add_cat_first": ("Avval kategoriya qo'shing", "Сначала добавьте категорию", "Алдымен санат қосыңыз"),
    "pick_cat_for_product": (
        "➕ Taom qaysi kategoriyaga qo'shiladi?",
        "➕ В какую категорию добавить блюдо?",
        "➕ Тағам қай санатқа қосылады?",
    ),
    "ask_prod_name": (
        "📂 {cat}\n\nTaom nomini yozing:",
        "📂 {cat}\n\nНапишите название блюда:",
        "📂 {cat}\n\nТағамның атауын жазыңыз:",
    ),
    "ask_name_tr": (
        "{language} — shu tildagi nomini yozing yoki «⏭ O'tkazib yuborish» ni bosing:",
        "{language} — напишите название на этом языке или нажмите «⏭ Пропустить»:",
        "{language} — осы тілдегі атауын жазыңыз немесе «⏭ Өткізіп жіберу» басыңыз:",
    ),
    "ask_prod_desc": (
        "Taom tavsifini yozing (tarkibi, hajmi) yoki o'tkazib yuboring:",
        "Напишите описание блюда (состав, объём) или пропустите:",
        "Тағамның сипаттамасын жазыңыз (құрамы, көлемі) немесе өткізіп жіберіңіз:",
    ),
    "ask_prod_price": (
        "💰 Narxini yozing ({cur}), faqat raqam bilan.\n<i>Masalan: {example}</i>",
        "💰 Укажите цену ({cur}), только цифрами.\n<i>Например: {example}</i>",
        "💰 Бағасын жазыңыз ({cur}), тек сандармен.\n<i>Мысалы: {example}</i>",
    ),
    "price_bad": (
        "❗️ Narx noto'g'ri. Faqat raqam yozing, masalan: <b>{example}</b>",
        "❗️ Неверная цена. Напишите только число, например: <b>{example}</b>",
        "❗️ Баға қате. Тек сан жазыңыз, мысалы: <b>{example}</b>",
    ),
    "ask_prod_photo": (
        "📷 Taom rasmini yuboring yoki o'tkazib yuboring:",
        "📷 Отправьте фото блюда или пропустите:",
        "📷 Тағамның суретін жіберіңіз немесе өткізіп жіберіңіз:",
    ),
    "photo_invalid": (
        "Iltimos, rasm yuboring yoki «⏭ O'tkazib yuborish» ni bosing.",
        "Пожалуйста, отправьте фото или нажмите «⏭ Пропустить».",
        "Сурет жіберіңіз немесе «⏭ Өткізіп жіберу» басыңыз.",
    ),
    "text_expected": (
        "Iltimos, matn yozing.",
        "Пожалуйста, напишите текстом.",
        "Мәтінмен жазыңыз.",
    ),
    "cat_gone": (
        "❗️ Kategoriya o'chirilgan. Taom saqlanmadi.",
        "❗️ Категория удалена. Блюдо не сохранено.",
        "❗️ Санат жойылған. Тағам сақталмады.",
    ),
    "prod_added": ("✅ Taom menyuga qo'shildi!", "✅ Блюдо добавлено в меню!", "✅ Тағам мәзірге қосылды!"),
    "prod_in_menu": ("✅ Menyuda bor", "✅ В меню", "✅ Мәзірде бар"),
    "prod_hidden": ("🚫 Menyuda ko'rinmaydi", "🚫 Скрыто из меню", "🚫 Мәзірде көрсетілмейді"),
    "prod_card_cat": ("📂 Kategoriya: {v}", "📂 Категория: {v}", "📂 Санат: {v}"),
    "prod_not_found": ("Taom topilmadi", "Блюдо не найдено", "Тағам табылмады"),
    "shown_alert": ("Menyuga qaytarildi", "Возвращено в меню", "Мәзірге қайтарылды"),
    "hidden_alert": ("Menyudan yashirildi", "Скрыто из меню", "Мәзірден жасырылды"),
    "ask_new_price": (
        "«{name}» — hozirgi narxi: {price}\n\nYangi narxni yozing:",
        "«{name}» — текущая цена: {price}\n\nНапишите новую цену:",
        "«{name}» — қазіргі бағасы: {price}\n\nЖаңа бағасын жазыңыз:",
    ),
    "ask_new_name": (
        "«{name}» — yangi nomini yozing:",
        "«{name}» — напишите новое название:",
        "«{name}» — жаңа атауын жазыңыз:",
    ),
    "ask_new_desc": (
        "«{name}» — yangi tavsifini yozing yoki tavsifni olib tashlash uchun «⏭ O'tkazib yuborish» ni bosing:",
        "«{name}» — напишите новое описание или нажмите «⏭ Пропустить», чтобы убрать его:",
        "«{name}» — жаңа сипаттамасын жазыңыз немесе өшіру үшін «⏭ Өткізіп жіберу» басыңыз:",
    ),
    "ask_new_photo": (
        "«{name}» — yangi rasmni yuboring yoki rasmni olib tashlash uchun «⏭ O'tkazib yuborish» ni bosing:",
        "«{name}» — отправьте новое фото или нажмите «⏭ Пропустить», чтобы убрать фото:",
        "«{name}» — жаңа суретті жіберіңіз немесе суретті алып тастау үшін «⏭ Өткізіп жіберу» басыңыз:",
    ),
    "ask_cat_new_name": (
        "«{name}» kategoriyasining yangi nomini yozing:",
        "Напишите новое название категории «{name}»:",
        "«{name}» санатының жаңа атауын жазыңыз:",
    ),
    "saved": ("✅ Saqlandi.", "✅ Сохранено.", "✅ Сақталды."),
    "del_prod_ask": (
        "🗑 «{name}» menyudan butunlay o'chirilsinmi?\n\n"
        "<i>Vaqtincha olib qo'ymoqchi bo'lsangiz, «🚫 Menyudan yashirish» dan foydalaning.</i>",
        "🗑 Удалить «{name}» из меню навсегда?\n\n<i>Чтобы убрать временно, используйте «🚫 Скрыть из меню».</i>",
        "🗑 «{name}» мәзірден біржола жойылсын ба?\n\n<i>Уақытша алып тастау үшін «🚫 Мәзірден жасыру» қолданыңыз.</i>",
    ),
    "prod_deleted": ("Taom o'chirildi", "Блюдо удалено", "Тағам жойылды"),
    "bc_ask": (
        "📢 Barcha foydalanuvchilarga yuboriladigan xabarni yuboring.\n"
        "Matn, rasm, video — istalgan turdagi xabar bo'lishi mumkin.",
        "📢 Отправьте сообщение для рассылки всем пользователям.\nТекст, фото, видео — что угодно.",
        "📢 Барлық пайдаланушыларға жіберілетін хабарламаны жіберіңіз.\nМәтін, сурет, видео — кез келгені болады.",
    ),
    "bc_preview": (
        "👆 Xabar shu ko'rinishda yuboriladi.",
        "👆 Сообщение будет отправлено в таком виде.",
        "👆 Хабарлама осындай түрде жіберіледі.",
    ),
    "bc_confirm": (
        "{n} ta foydalanuvchiga yuborilsinmi?",
        "Отправить пользователям ({n})?",
        "{n} пайдаланушыға жіберілсін бе?",
    ),
    "bc_sending": ("⏳ Yuborilmoqda...", "⏳ Отправляется...", "⏳ Жіберілуде..."),
    "bc_done": (
        "✅ Xabar tarqatildi.\n\nYuborildi: {sent} ta\nYetib bormadi: {failed} ta (botni bloklaganlar)",
        "✅ Рассылка завершена.\n\nДоставлено: {sent}\nНе доставлено: {failed} (заблокировали бота)",
        "✅ Хабарлама таратылды.\n\nЖеткізілді: {sent}\nЖетпеді: {failed} (ботты бұғаттағандар)",
    ),
    "bc_expired": (
        "Bu xabar allaqachon yuborilgan yoki bekor qilingan",
        "Эта рассылка уже отправлена или отменена",
        "Бұл хабарлама жіберіліп қойған немесе бас тартылған",
    ),
}


def t(key: str, lang: str | None, **kwargs: object) -> str:
    """Kalit bo'yicha matnni kerakli tilda qaytaradi."""
    text = _T[key][_INDEX.get(lang or DEFAULT_LANG, _INDEX[DEFAULT_LANG])]
    return text.format(**kwargs) if kwargs else text


def variants(*keys: str) -> set[str]:
    """Tugma matnining barcha tillardagi ko'rinishlari (qaysi tilda bosilsa ham ushlash uchun)."""
    return {text for key in keys for text in _T[key]}
