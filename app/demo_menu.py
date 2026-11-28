"""Birinchi ishga tushirishda bazaga qo'shiladigan namuna menyu.

Bot ishga tushgach, menyuni Admin panel orqali o'zgartirishingiz mumkin:
taom qo'shish, nomini/narxini/rasmini o'zgartirish, yashirish yoki o'chirish.
"""

Menu = dict[str, list[tuple[str, str, int]]]

# Qozog'iston: fast food va kofexona menyusi (ruscha, narxlar tengeda)
DEMO_MENU_KZ: Menu = {
    "🌯 Шаурма и донер": [
        ("Шаурма куриная", "Куриное филе, свежие овощи, фирменный соус, лаваш.", 1800),
        ("Шаурма с говядиной", "Говядина, свежие овощи, фирменный соус, лаваш.", 2200),
        ("Донер в булке", "Курица, овощи и соус в хрустящей булке.", 1700),
    ],
    "🍔 Бургеры": [
        ("Чизбургер", "Говяжья котлета, сыр чеддер, маринованные огурцы, соус.", 2000),
        ("Чикенбургер", "Куриная котлета, салат, томаты, соус.", 1900),
        ("Картофель фри", "Хрустящий картофель, 150 г.", 900),
    ],
    "🍕 Пицца": [
        ("Маргарита 30 см", "Томатный соус, моцарелла, базилик.", 3200),
        ("Пепперони 30 см", "Томатный соус, моцарелла, пепперони.", 3800),
        ("Куриная 30 см", "Курица, грибы, моцарелла, сливочный соус.", 3700),
    ],
    "🥗 Салаты": [
        ("Цезарь с курицей", "Курица, листья салата, сухарики, пармезан, соус цезарь.", 2200),
        ("Греческий", "Огурцы, томаты, перец, сыр фета, оливки.", 2000),
    ],
    "🍰 Торты и десерты": [
        ("Чизкейк", "Классический чизкейк, 1 кусок.", 1800),
        ("Медовик", "Медовый торт, 1 кусок.", 1500),
        ("Шоколадный торт", "Шоколадный бисквит с кремом, 1 кусок.", 1700),
    ],
    "☕️ Кофе": [
        ("Американо", "300 мл.", 900),
        ("Капучино", "300 мл.", 1200),
        ("Латте", "350 мл.", 1300),
    ],
    "🥤 Напитки": [
        ("Чай", "Чёрный или зелёный, чайник.", 500),
        ("Coca-Cola 0,5 л", "", 500),
        ("Домашний лимонад 0,5 л", "", 900),
    ],
}

# O'zbekiston: fast food va kofexona menyusi (o'zbekcha, narxlar so'mda)
DEMO_MENU_UZ: Menu = {
    "🌯 Shaurma va donar": [
        ("Tovuqli shaurma", "Tovuq go'shti, yangi sabzavotlar, maxsus sous, lavash.", 32000),
        ("Mol go'shtli shaurma", "Mol go'shti, yangi sabzavotlar, maxsus sous, lavash.", 38000),
        ("Donar", "Tovuq, sabzavotlar va sous qarsildoq bulochkada.", 30000),
    ],
    "🍔 Burgerlar": [
        ("Chizburger", "Mol go'shtli kotlet, chedder pishlog'i, tuzlangan bodring, sous.", 35000),
        ("Chikenburger", "Tovuq kotleti, salat bargi, pomidor, sous.", 33000),
        ("Fri kartoshka", "Qarsildoq kartoshka, 150 g.", 15000),
    ],
    "🍕 Pitsa": [
        ("Margarita 30 sm", "Pomidor sousi, motsarella, rayhon.", 65000),
        ("Pepperoni 30 sm", "Pomidor sousi, motsarella, pepperoni.", 75000),
    ],
    "🥗 Salatlar": [
        ("Sezar", "Tovuq, salat bargi, krutonlar, parmezan, sezar sousi.", 38000),
        ("Grek salati", "Bodring, pomidor, qalampir, fetaksa, zaytun.", 34000),
    ],
    "🍰 Tortlar va desertlar": [
        ("Chizkeyk", "Klassik chizkeyk, 1 bo'lak.", 30000),
        ("Medovik", "Asalli tort, 1 bo'lak.", 25000),
    ],
    "☕️ Kofe": [
        ("Amerikano", "300 ml.", 18000),
        ("Kapuchino", "300 ml.", 24000),
        ("Latte", "350 ml.", 26000),
    ],
    "🥤 Ichimliklar": [
        ("Choy", "Qora yoki ko'k, choynak.", 8000),
        ("Coca-Cola 0,5 L", "", 10000),
        ("Uy limonadi 0,5 L", "", 18000),
    ],
}

DEMO_MENUS: dict[str, Menu] = {"KZ": DEMO_MENU_KZ, "UZ": DEMO_MENU_UZ}
