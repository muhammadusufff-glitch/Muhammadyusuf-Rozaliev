"""Birinchi ishga tushirishda bazaga qo'shiladigan menyu.

Qozog'iston (COUNTRY=KZ) uchun — BEEK FOOD menyusi: har bir taom ruscha, qozoqcha va
o'zbekcha nomlari bilan (o'zbekchasi kassir tarjimasi uchun).
Bot ishga tushgach, menyuni Admin panel orqali o'zgartirishingiz mumkin.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Item:
    names: dict[str, str]  # {"ru": ..., "kk": ..., "uz": ...}
    price: int
    descriptions: dict[str, str] = field(default_factory=dict)


@dataclass
class Category:
    names: dict[str, str]
    items: list[Item]


def item(ru: str, kk: str, uz: str, price: int, desc: tuple[str, str, str] | None = None) -> Item:
    descriptions = dict(zip(("ru", "kk", "uz"), desc)) if desc else {}
    return Item({"ru": ru, "kk": kk, "uz": uz}, price, descriptions)


def category(ru: str, kk: str, uz: str, items: list[Item]) -> Category:
    return Category({"ru": ru, "kk": kk, "uz": uz}, items)


def pizza(ru: str, kk: str, uz: str, price_30: int, price_35: int) -> list[Item]:
    return [
        item(f"{ru} 30 см", f"{kk} 30 см", f"{uz} 30 sm", price_30),
        item(f"{ru} 35 см", f"{kk} 35 см", f"{uz} 35 sm", price_35),
    ]


def tea(ru: str, kk: str, uz: str, price: int, size_ru: str, size_kk: str, size_uz: str) -> Item:
    return item(f"{ru} {size_ru}", f"{kk} {size_kk}", f"{uz} {size_uz}", price)


TEA_KINDS = [
    # (ru, kk, uz, stakan narxi, 1 litr narxi)
    ("Чай черный", "Қара шай", "Qora choy", 300, 800),
    ("Чай зеленый", "Жасыл шай", "Ko'k choy", 300, 800),
    ("Чай облепиховый", "Шырғанақ шайы", "Chakanda choyi", 600, 1490),
    ("Чай ташкентский", "Ташкент шайы", "Toshkent choyi", 600, 1490),
    ("Чай цитрусово-ягодный", "Цитрус-жидек шайы", "Sitrus-rezavor choyi", 600, 1490),
    ("Чай малина-грейпфрут", "Таңқурай-грейпфрут шайы", "Malina-greypfrut choyi", 600, 1490),
    ("Чай марокканский", "Марокко шайы", "Marokash choyi", 600, 1490),
    ("Чай имбирный", "Зімбір шайы", "Zanjabil choyi", 600, 1490),
]


MENU_KZ: list[Category] = [
    category(
        "🌯 Донеры",
        "🌯 Дөнерлер",
        "🌯 Donarlar",
        [
            item("Донер с курицей", "Тауық етінен донер", "Tovuqli donar", 1800),
            item("Донер говяжий", "Сиыр етінен донер", "Mol go'shtli donar", 2100),
            item("Донер сырный", "Ірімшікті донер", "Pishloqli donar", 1950),
            item("Донер с халапеньо", "Халапеньо қосылған донер", "Xalapenyoli donar", 1950),
            item("Донер с грибами", "Саңырауқұлақты донер", "Qo'ziqorinli donar", 1950),
            item("Донер в лепешке (говяжий)", "Лаваштағы сиыр етінен донер", "Lepyoshkada donar (mol go'shti)", 2100),
            item("Донер в лепешке (куриный)", "Лаваштағы тауық етінен донер", "Lepyoshkada donar (tovuq)", 1800),
            item("🆕 ПидЭ (с курицей)", "🆕 ПидЭ (тауық етінен)", "🆕 Pide (tovuqli)", 1800),
        ],
    ),
    category(
        "🍔 Фастфуд",
        "🍔 Фастфуд",
        "🍔 Fast food",
        [
            item("Бургер классический", "Классикалық бургер", "Klassik burger", 1500),
            item("Бургер «Два сыра»", "«Қос ірімшік» бургері", "«Ikki pishloq» burgeri", 2000),
            item("Бургер «Цезарь»", "«Цезарь» бургері", "«Sezar» burgeri", 1800),
            item("Бургер с двойной котлетой", "Қос котлетті бургер", "Ikki kotletli burger", 2500),
            item("Хот-дог говяжий", "Сиыр етінен хот-дог", "Mol go'shtli hot-dog", 1300),
            item("Наггетсы (6 шт.)", "Наггетстер (6 дана)", "Naggetslar (6 dona)", 800),
            item("Стрипсы (6 шт.)", "Стрипстер (6 дана)", "Stripslar (6 dona)", 900),
            item("Крылышки (6 шт.)", "Тауық қанаттары (6 дана)", "Tovuq qanotlari (6 dona)", 1100),
            item("Крылышки (12 шт.)", "Тауық қанаттары (12 дана)", "Tovuq qanotlari (12 dona)", 2100),
            item("Крылышки (20 шт.)", "Тауық қанаттары (20 дана)", "Tovuq qanotlari (20 dona)", 4000),
            item("Луковые кольца (6 шт.)", "Пияз сақиналары (6 дана)", "Piyoz halqalari (6 dona)", 700),
            item("Картофель фри", "Фри картобы", "Fri kartoshka", 700),
            item("Сырные палочки (6 шт.)", "Ірімшік таяқшалары (6 дана)", "Pishloq tayoqchalari (6 dona)", 800),
        ],
    ),
    category(
        "🍕 Пицца",
        "🍕 Пицца",
        "🍕 Pitsa",
        [
            *pizza("Маргарита", "«Маргарита»", "Margarita", 1800, 2100),
            *pizza("Пепперони", "«Пепперони»", "Pepperoni", 2200, 2650),
            *pizza("Ассорти", "«Ассорти»", "Assorti", 2500, 2950),
            *pizza("Четыре сыра", "«Төрт ірімшік»", "«To'rt pishloq»", 2500, 2950),
            *pizza("Цезарь", "«Цезарь»", "«Sezar»", 2550, 2950),
        ],
    ),
    category(
        "🥗 Салаты",
        "🥗 Салаттар",
        "🥗 Salatlar",
        [
            item("Цезарь с курицей", "Тауық еті қосылған «Цезарь» салаты", "Tovuqli «Sezar» salati", 2100),
            item("Цезарь с креветками", "Асшаян қосылған «Цезарь» салаты", "Krevetkali «Sezar» salati", 2400),
            item("Ачичук", "Ачичук салаты", "Achchiq-chuchuk", 900),
            item("Салат свежий", "Көкеніс салаты", "Yangi sabzavot salati", 1100),
        ],
    ),
    category(
        "🍝 Итальянская кухня",
        "🍝 Итальяндық асхана",
        "🍝 Italyan taomlari",
        [
            item("Фетучини «Тоскана»", "«Тоскана» фетучини", "«Toskana» fetuchini", 3100),
            item("Фетучини с курицей", "Тауық еті қосылған фетучини", "Tovuqli fetuchini", 2490),
            item(
                "Фрикасе с курицей и грибами",
                "Тауық еті мен саңырауқұлақ қосылған фрикасе",
                "Tovuq va qo'ziqorinli frikase",
                2590,
            ),
        ],
    ),
    category(
        "🍢 Шашлыки",
        "🍢 Кәуаптар",
        "🍢 Shashliklar",
        [
            item("Шашлык из баранины", "Қой етінен кәуап", "Qo'y go'shtidan shashlik", 1400),
            item("Шашлык из говядины", "Сиыр етінен кәуап", "Mol go'shtidan shashlik", 2490),
            item("Филе утки", "Үйрек еті", "O'rdak filesi", 950),
            item("Окорочка", "Тауықтың сан еті", "Tovuq soni", 950),
            item("Крыло", "Тауық қанаты", "Tovuq qanoti", 950),
            item("Филе куриное", "Тауық филесі", "Tovuq filesi", 950),
            item("Люля-кебаб", "Люля-кебаб", "Lyulya-kabob", 950),
            item("Грибы на мангале", "Мангалда піскен саңырауқұлақтар", "Mangalda qo'ziqorin", 750),
            item("Рулет на мангале", "Мангалда піскен рулет", "Mangalda rulet", 1000),
        ],
    ),
    category(
        "🍱 Сеты",
        "🍱 Сеттер",
        "🍱 Setlar",
        [
            item(
                "Сет «BEEK»",
                "«BEEK» сеті",
                "«BEEK» seti",
                2490,
                (
                    "Бургер классический, картофель фри, кола 0,5 л",
                    "Классикалық бургер, фри картобы, кола 0,5 л",
                    "Klassik burger, fri kartoshka, kola 0,5 L",
                ),
            ),
            item(
                "Сет «Донер»",
                "«Дөнер» сеті",
                "«Donar» seti",
                2790,
                (
                    "Донер с курицей, картофель фри, кола 0,5 л",
                    "Тауық етінен донер, фри картобы, кола 0,5 л",
                    "Tovuqli donar, fri kartoshka, kola 0,5 L",
                ),
            ),
            item(
                "Сет «Хруст»",
                "«Қытырлақ» сеті",
                "«Xrust» seti",
                2890,
                (
                    "Наггетсы (6 шт.), крылышки (6 шт.), картофель фри, кола 0,5 л",
                    "Наггетстер (6 дана), тауық қанаттары (6 дана), фри картобы, кола 0,5 л",
                    "Naggetslar (6 dona), tovuq qanotlari (6 dona), fri kartoshka, kola 0,5 L",
                ),
            ),
            item(
                "Сет на двоих",
                "Екеуге арналған сет",
                "Ikki kishilik set",
                5490,
                (
                    "Донер – 2 шт., картофель фри – 2 шт., кола 1 л",
                    "Дөнер – 2 дана, фри картобы – 2 дана, кола 1 л",
                    "Donar – 2 dona, fri kartoshka – 2 dona, kola 1 L",
                ),
            ),
            item(
                "Сет «BEEK DUO»",
                "«BEEK DUO» сеті",
                "«BEEK DUO» seti",
                4890,
                (
                    "Гамбургер – 2 шт., картофель фри – 2 шт., кола 1 л",
                    "Гамбургер – 2 дана, фри картобы – 2 дана, кола 1 л",
                    "Gamburger – 2 dona, fri kartoshka – 2 dona, kola 1 L",
                ),
            ),
            item(
                "Сет «Шашлычок»",
                "«Шашлычок» сеті",
                "«Shashlichok» seti",
                6490,
                (
                    "Баранина, утка, окорочка, люля-кебаб, филе куриное, грибы на мангале — по 1 шт.; лаваш, кола 1 л",
                    "Қой еті, үйрек еті, тауықтың сан еті, люля-кебаб, тауық филесі, мангалда піскен "
                    "саңырауқұлақтар — 1 данадан; лаваш, кола 1 л",
                    "Qo'y go'shti, o'rdak, tovuq soni, lyulya-kabob, tovuq filesi, mangalda qo'ziqorin — "
                    "1 donadan; lavash, kola 1 L",
                ),
            ),
        ],
    ),
    category(
        "☕️ Кофе",
        "☕️ Кофе",
        "☕️ Kofe",
        [
            item("Эспрессо", "Эспрессо", "Espresso", 600),
            item("Американо", "Американо", "Amerikano", 700),
            item("Капучино 0,3 л", "Капучино 0,3 л", "Kapuchino 0,3 L", 900),
            item("Капучино 0,4 л", "Капучино 0,4 л", "Kapuchino 0,4 L", 1050),
            item("Латте 0,3 л", "Латте 0,3 л", "Latte 0,3 L", 900),
            item("Латте 0,4 л", "Латте 0,4 л", "Latte 0,4 L", 1050),
            item("Ice латте 0,5 л", "Айс латте 0,5 л", "Ays latte 0,5 L", 1200),
        ],
    ),
    category(
        "🥤 Чай стакан 300 мл (с собой)",
        "🥤 Шай стакан 300 мл (алып кетуге)",
        "🥤 Choy stakan 300 ml",
        [tea(ru, kk, uz, cup, "300 мл", "300 мл", "300 ml") for ru, kk, uz, cup, _ in TEA_KINDS],
    ),
    category(
        "🫖 Чай 1 литр",
        "🫖 Шай 1 литр",
        "🫖 Choy 1 litr",
        [tea(ru, kk, uz, liter, "1 л", "1 л", "1 L") for ru, kk, uz, _, liter in TEA_KINDS[:2]]
        + [
            item("Чай черный с молоком 1 л", "Сүт қосылған қара шай 1 л", "Sutli qora choy 1 L", 950),
        ]
        + [tea(ru, kk, uz, liter, "1 л", "1 л", "1 L") for ru, kk, uz, _, liter in TEA_KINDS[2:]],
    ),
    category(
        "🍹 Лимонады",
        "🍹 Лимонадтар",
        "🍹 Limonadlar",
        [
            item("Лимонад малиновый лайм", "Таңқурай-лайм лимонады", "Malina-laym limonadi", 800),
            item("Лимонад киви-лайм", "Киви-лайм лимонады", "Kivi-laym limonadi", 800),
            item("Лимонад манго-маракуйя", "Манго-маракуйя лимонады", "Mango-marakuyya limonadi", 800),
            item("Мохито", "Мохито", "Moxito", 800),
            item("Лимонад смородина-мята", "Қарақат-жалбыз лимонады", "Smorodina-yalpiz limonadi", 800),
            item("Лимонад персик-апельсин", "Шабдалы-апельсин лимонады", "Shaftoli-apelsin limonadi", 800),
        ],
    ),
    category(
        "🥝 Смузи",
        "🥝 Смузи",
        "🥝 Smuzi",
        [
            item("Смузи зеленый", "Жасыл смузи", "Yashil smuzi", 1500),
            item("Смузи вишня-шоколад", "Шие-шоколад смузи", "Olcha-shokolad smuzi", 1500),
        ],
    ),
    category(
        "🥛 Милкшейки",
        "🥛 Милкшейктер",
        "🥛 Milksheyklar",
        [
            item("Милкшейк M&M'S", "M&M'S милкшейкі", "M&M'S milksheyk", 1500),
            item("Милкшейк малиновый", "Таңқурай милкшейкі", "Malinali milksheyk", 1500),
            item("Милкшейк клубничный", "Құлпынай милкшейкі", "Qulupnayli milksheyk", 1500),
        ],
    ),
    category(
        "🍨 Десерты",
        "🍨 Десерттер",
        "🍨 Desertlar",
        [
            item("Мороженое 3 шарика", "Балмұздақ 3 шарик", "Muzqaymoq 3 shar", 800),
            item("Гонконгские вафли с фруктами", "Гонконг вафлиі жемістермен", "Gonkong vaflisi mevali", 1300),
            item("Гонконгские вафли с мороженым", "Гонконг вафлиі балмұздақпен", "Gonkong vaflisi muzqaymoqli", 1600),
        ],
    ),
    category(
        "🧀 Добавки",
        "🧀 Қосымшалар",
        "🧀 Qo'shimchalar",
        [
            item("Халапеньо", "Халапеньо", "Xalapenyo", 150),
            item("Кетчуп", "Кетчуп", "Ketchup", 150),
            item("Сырный соус", "Ірімшік тұздығы", "Pishloq sousi", 150),
            item("Соус барбекю", "Барбекю тұздығы", "Barbekyu sousi", 150),
            item("Грибы", "Саңырауқұлақтар", "Qo'ziqorin", 200),
            item("Сыр", "Ірімшік", "Pishloq", 200),
        ],
    ),
]


# O'zbekiston uchun namuna menyu (o'zbekcha, narxlar so'mda)
def _uz(name: str, price: int, desc: str = "") -> Item:
    return Item({"uz": name}, price, {"uz": desc} if desc else {})


MENU_UZ: list[Category] = [
    Category(
        {"uz": "🌯 Shaurma va donar"},
        [
            _uz("Tovuqli shaurma", 32000, "Tovuq go'shti, yangi sabzavotlar, maxsus sous, lavash."),
            _uz("Mol go'shtli shaurma", 38000, "Mol go'shti, yangi sabzavotlar, maxsus sous, lavash."),
            _uz("Donar", 30000, "Tovuq, sabzavotlar va sous qarsildoq bulochkada."),
        ],
    ),
    Category(
        {"uz": "🍔 Burgerlar"},
        [
            _uz("Chizburger", 35000, "Mol go'shtli kotlet, chedder pishlog'i, tuzlangan bodring, sous."),
            _uz("Chikenburger", 33000, "Tovuq kotleti, salat bargi, pomidor, sous."),
            _uz("Fri kartoshka", 15000, "Qarsildoq kartoshka, 150 g."),
        ],
    ),
    Category(
        {"uz": "🍕 Pitsa"},
        [
            _uz("Margarita 30 sm", 65000, "Pomidor sousi, motsarella, rayhon."),
            _uz("Pepperoni 30 sm", 75000, "Pomidor sousi, motsarella, pepperoni."),
        ],
    ),
    Category(
        {"uz": "🥗 Salatlar"},
        [
            _uz("Sezar", 38000, "Tovuq, salat bargi, krutonlar, parmezan, sezar sousi."),
            _uz("Grek salati", 34000, "Bodring, pomidor, qalampir, fetaksa, zaytun."),
        ],
    ),
    Category(
        {"uz": "🍰 Tortlar va desertlar"},
        [
            _uz("Chizkeyk", 30000, "Klassik chizkeyk, 1 bo'lak."),
            _uz("Medovik", 25000, "Asalli tort, 1 bo'lak."),
        ],
    ),
    Category(
        {"uz": "☕️ Kofe"},
        [
            _uz("Amerikano", 18000, "300 ml."),
            _uz("Kapuchino", 24000, "300 ml."),
            _uz("Latte", 26000, "350 ml."),
        ],
    ),
    Category(
        {"uz": "🥤 Ichimliklar"},
        [
            _uz("Choy", 8000, "Qora yoki ko'k, choynak."),
            _uz("Coca-Cola 0,5 L", 10000),
            _uz("Uy limonadi 0,5 L", 18000),
        ],
    ),
]

MENUS: dict[str, list[Category]] = {"KZ": MENU_KZ, "UZ": MENU_UZ}
