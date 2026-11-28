"""Birinchi ishga tushirishda bazaga qo'shiladigan namuna menyu.

Bot ishga tushgach, menyuni Admin panel orqali o'zgartirishingiz mumkin.
"""

DEMO_MENU: dict[str, list[tuple[str, str, int]]] = {
    "🍲 Milliy taomlar": [
        ("Osh", "To'y oshi: devzira guruch, mol go'shti, sabzi, no'xat. 1 porsiya.", 45000),
        ("Lag'mon", "Qo'lda cho'zilgan xamir, go'sht va sabzavotli qayla.", 38000),
        ("Manti", "Qo'y go'shtli bug'da pishgan manti, 5 dona. Qaymoq bilan.", 35000),
        ("Shashlik", "Mol go'shtidan, 1 six. Piyoz va non bilan.", 22000),
        ("Somsa", "Tandirda pishgan go'shtli somsa, 1 dona.", 12000),
    ],
    "🍔 Fast food": [
        ("Lavash", "Tovuq go'shti, yangi sabzavotlar, maxsus sous.", 32000),
        ("Burger", "Mol go'shtli kotlet, pishloq, pomidor, bodring.", 35000),
        ("Hot-dog", "Sosiska, tuzlangan bodring, ketchup va gorchitsa.", 20000),
        ("Fri kartoshka", "Qarsildoq kartoshka, 150 g.", 15000),
    ],
    "🥗 Salatlar": [
        ("Achchiq-chuchuk", "Pomidor, piyoz, achchiq qalampir.", 12000),
        ("Sezar", "Tovuq, salat bargi, krutonlar, parmezan, sezar sousi.", 32000),
        ("Grek salati", "Bodring, pomidor, bolgar qalampiri, fetaksa, zaytun.", 30000),
    ],
    "🍰 Desertlar": [
        ("Medovik", "Asal qo'shilgan mayin tort, 1 bo'lak.", 22000),
        ("Chizkeyk", "Klassik Nyu-York chizkeyki, 1 bo'lak.", 28000),
    ],
    "☕️ Ichimliklar": [
        ("Ko'k choy", "1 choynak.", 8000),
        ("Kapuchino", "300 ml.", 22000),
        ("Limonad", "Uy limonadi, 0.5 L.", 18000),
        ("Coca-Cola", "0.5 L.", 10000),
    ],
}
