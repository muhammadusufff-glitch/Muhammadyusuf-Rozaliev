# ☕️ Kafe uchun Telegram bot va sayt

Mijozlar menyuni ko'rib, savatga taom qo'shib, yetkazib berish yoki olib ketish uchun buyurtma beradigan bot.
Buyurtmalar kafe xodimlariga (admin yoki guruhga) keladi, xodimlar holatni tugma orqali o'zgartiradi,
mijoz esa har bir o'zgarish haqida xabar oladi.

Bot bilan birga **kafe sayti** ham ishlaydi: menyu, savat va buyurtma — o'sha bazada.
Saytdan kelgan buyurtma xodimlarga botdagi buyurtma kabi keladi.

Python 3.10+ · [aiogram 3](https://docs.aiogram.dev/) · SQLite

## Imkoniyatlar

**Tillar.** Mijoz `/start` bosganda tilni tanlaydi: Qozog'istonda 🇷🇺 ruscha yoki 🇰🇿 qozoqcha
(O'zbekistonda — o'zbekcha yoki ruscha). Butun bot, menyudagi taom nomlari ham, o'sha tilda chiqadi.
Admin o'zi uchun 🇺🇿 o'zbekchani ham tanlay oladi. Tilni «🌐 Язык» tugmasi yoki `/lang` bilan almashtirish mumkin.
Buyurtma xodimlarga **mijoz buyurtma bergan tilda** keladi; kartadagi 🇷🇺 Рус · 🇰🇿 Қаз · 🇺🇿 O'zb
tugmalari bilan kassir uni boshqa tilga o'giradi. Bot matnlari `app/texts.py` faylida.

**Mijoz uchun**
- 🍽 Kategoriyalar bo'yicha menyu, taom rasmi, tavsifi va narxi
- ➕/➖ bilan sonini tanlab savatga qo'shish
- 🛒 Savat: sonini o'zgartirish, tozalash, umumiy summa
- 🚚 Buyurtma berish: yetkazib berish (lokatsiya yoki yozma manzil), olib ketish yoki 🍽 kafeda yeyish
  (qachon kelishi: hozir / 15 / 30 / 60 daqiqa; allaqachon kafeda bo'lsa — stol raqami),
  telefon raqam (bir bosishda yuborish yoki yozish), to'lov usuli, izoh
- 🔔 Buyurtma holati o'zgarganda xabarnoma: qabul qilindi → tayyor → yo'lda → yakunlandi
- 📦 Buyurtmalar tarixi, hali qabul qilinmagan buyurtmani bekor qilish
- ℹ️ Kafe manzili (xaritada), ish vaqti, telefon; ✍️ fikr-mulohaza yuborish
- 💳 To'lov (Qozog'iston):
  - 💸 Perevod — mijozga kafening Kaspi va/yoki Halyk raqami ko'rsatiladi (bank tanlash yo'q), mijoz
    o'tkazadi va chek skrinshotini yuboradi;
  - 📲 Masofaviy to'lov (udalyonka) — mijoz bankni (🔴 Kaspi yoki 🟢 Народный/Halyk) tanlaydi va raqamini
    yuboradi, admin shu bankdan hisob jo'natib
    «📤 Счёт отправлен» ni bosadi, mijoz to'lab chek yuboradi yoki «✅ Я оплатил(а)» ni bosadi;
  - 💵 Naqd pul — admin umuman yoqib/o'chiradi va har bir buyurtma uchun «Наличные принимаем — готовить»
    yoki «Наличные не принимаем» (mijozga uzr va onlayn to'lov tugmalari boradi) deb qaror qiladi.
  Oldindan to'lanadigan buyurtma «💳 Ожидает оплаты» holatida turadi va admin «✅ Оплата получена — готовить»
  ni bosgandan keyingina tayyorlanadi. Raqam, ism va kalitlar — Admin panel → «💳 To'lov sozlamalari».
- 🌙 Kafe yopiq vaqtda ham buyurtma qabul qilinadi: mijoz oldindan ogohlantiriladi va unga avtomatik
  "Uzr, kafe hozir yopiq, ochilganda ko'rib chiqamiz" xabari boradi; xodim kartasida 🌙 belgisi bo'ladi

**Admin uchun** (`⚙️ Admin panel` tugmasi yoki `/admin`)
- 🧾 Har bir yangi buyurtma: mijoz, telefon, manzil (Google/Yandex xarita), taomlar, summa
  va holat tugmalari: `Qabul qilish`, `Tayyor`, `Kuryerga berildi`, `Yakunlash`, `Bekor qilish`
- 📊 Statistika: bugungi va oylik buyurtmalar, tushum, eng ko'p sotilgan taomlar
- 📋 Menyuni boshqarish: kategoriya/taom qo'shish (rasm bilan); taomning nomi, tavsifi, narxi
  va rasmini o'zgartirish; kategoriya nomini o'zgartirish; vaqtincha yashirish ("tugadi"),
  o'chirish — kodga tegmasdan
- 📢 Barcha foydalanuvchilarga xabar (aksiya, yangilik) yuborish

## 🌐 Kafe sayti

`python bot.py` ishga tushganda sayt ham ochiladi (kompyuterda: http://localhost:8080).
Alohida server yoki sozlash kerak emas — sayt botning o'zida ishlaydi.

- 🍽 **Menyu botdan olinadi.** Admin panelda taom qo'shsangiz, narxini o'zgartirsangiz yoki
  "tugadi" deb yashirsangiz — saytda ham darhol o'zgaradi. Botga yuklangan taom rasmlari saytda ham chiqadi
  (toifadagi taomlarning yarmidan ko'pida rasm bo'lsa — katta kartalar, aks holda ixcham ro'yxat).
- 🌐 Uch til: 🇷🇺 ruscha, 🇰🇿 qozoqcha, 🇺🇿 o'zbekcha (mijoz tanlaydi, keyingi safar eslab qoladi).
- 🛒 Savat (sahifa yopilsa ham saqlanadi), yetkazib berish yoki olib ketish, naqd yoki karta, izoh.
- 🧾 **Buyurtma xodimlarga botdagidek keladi** — `ORDERS_CHAT_ID` guruhiga yoki adminlarga, mijoz tilida,
  «🌐 saytdan» belgisi va o'sha holat tugmalari bilan (`Qabul qilish`, `Tayyor`, ...).
- 🔔 Mijoz buyurtma holatini saytning o'zida kuzatadi: xodim tugmani bosishi bilan sahifada yangilanadi.
- 🌙 Kafe yopiq vaqtda ham buyurtma qabul qilinadi — mijoz oldindan ogohlantiriladi.
- 💳 To'lov botdagidek: **perevod** (kafening Kaspi / Halyk raqamlari ko'rsatiladi), **udalyonka**
  (mijoz bankni — Kaspi yoki Народный — tanlaydi, raqamiga hisob yuboriladi) va **naqd**. Usullar botdagi "💳 To'lov sozlamalari" da yoqiladi.
  Oldindan to'lovda mijoz chek (rasm yoki PDF) yuboradi yoki «Я оплатил(а)» ni bosadi — xodimlarga
  «✅ Оплата получена — готовить» tugmasi bilan boradi.
- 🍽 **Kafeda yeyish** (botda ham, saytda ham): yo'lda kelayotgan mijoz oldindan buyurtma beradi va qachon
  kelishini tanlaydi (hozir / 15 / 30 / 60 daqiqa) — xodim kartasida "⏱ Придёт: через 30 мин (~13:50)".
- 🪑 **Stol QR kodlari**: botning admin panelida «🪑 QR-коды для столов» → stollar sonini yozing → har bir
  stol uchun chop etishga tayyor QR rasm keladi. Mijoz skanerlasa, telefonda darhol menyu ochiladi va
  buyurtma "🪑 Стол №5" bilan keladi. Menyuni botda o'zgartirsangiz, QR'ni qayta chop etish shart emas.
- 🛡 Narx har doim bazadan hisoblanadi (saytdagi narxni soxtalashtirib bo'lmaydi), bitta manzildan
  10 daqiqada 5 tadan ortiq buyurtma qabul qilinmaydi (spamdan himoya).
- 📱 Telefon va kompyuter uchun moslashgan. Dizayn janob.io uslubida: qalin sarlavhalar, olovrang gradient,
  ustma-ust chiqadigan bo'limlar, kombo-setlar va savol-javob bo'limi (ular ham botdagi menyu va sozlamalardan olinadi).

Sayt fayllari `web/` papkasida: `index.html` (tuzilishi), `style.css` (ranglar — fayl boshidagi `:root`),
`app.js` (sayt matnlari uch tilda — fayl boshidagi `I18N`), `img/` (logotip va rasmlar).
Kafe nomi, telefon, manzil, ish vaqti va yetkazish narxi `.env` dan (botdagi bilan bir xil) olinadi.

**Google'da topilishi.** Saytda Google va Yandex uchun kerakli narsalar bor: `robots.txt`, `sitemap.xml`,
sarlavha va tavsifda kafe nomi, shahar, manzil va telefon, hamda kafe ma'lumotlari (schema.org Restaurant).
Google yangi saytni bir necha kun–hafta ichida o'zi topadi. Tezlashtirish uchun
[Google Search Console](https://search.google.com/search-console) ga saytni qo'shing ("HTML-тег" usuli —
kodni Railway Variables'ga `GOOGLE_SITE_VERIFICATION` qilib yozing) va `sitemap.xml` ni yuboring.
Yandex uchun ham xuddi shunday: [Yandex Webmaster](https://webmaster.yandex.ru) — "Мета-тег" kodini
`YANDEX_VERIFICATION` ga yozing (Bing uchun — `BING_SITE_VERIFICATION`). Bundan tashqari sayt har ishga
tushganda Bing va Yandex'ga o'zi xabar beradi (IndexNow). Sayt havolasi bot profilida va «ℹ️ О нас» da ham chiqadi.
Kafe uchun eng muhimi — **Google Maps (Google Business Profile)**, **2GIS** va **Yandex Bizness** da kafeni
ro'yxatdan o'tkazib, sayt havolasini qo'shish: odamlar "Beek Food Макинск" deb qidirganda kafe xaritada chiqadi.

**Railway'da saytni internetga chiqarish:** servisni bosing → *Settings* → *Networking* →
*Generate Domain*. Railway `https://...up.railway.app` manzil beradi — sayt shu yerda.
O'z domeningiz bo'lsa (masalan `beekfood.kz`), o'sha joyda *Custom Domain* qo'shing va domen
sozlamalarida Railway ko'rsatgan CNAME yozuvini kiriting.

## 📱 Faqat telefon (iPhone) bilan ishga tushirish — Railway

Bot telefonda "ochiladigan" ilova emas: u doim yoniq turadigan kompyuterda (serverda) ishlashi kerak.
Mijozlar va siz uni Telegram ichida ishlatasiz. Kompyuter bo'lmasa, [Railway](https://railway.com)
xizmatidan foydalaning — hammasi iPhone'dagi Safari orqali qilinadi:

1. **Bot tokeni:** Telegram'da @BotFather → `/newbot` → tokenni nusxalang. @userinfobot dan ID raqamingizni oling.
2. **Railway:** Safari'da railway.com → *Login* → *Login with GitHub*.
3. *New Project* → *Deploy from GitHub repo* → shu repozitoriyni tanlang.
4. Paydo bo'lgan servisni bosing → *Variables* → *Raw Editor* ga quyidagini joylang va o'zingiznikiga almashtiring:
   ```
   COUNTRY=UZ
   BOT_TOKEN=7123456789:AAH...
   ADMIN_IDS=123456789
   CAFE_NAME=Kafe nomi
   CAFE_PHONE=+998 90 123 45 67
   CAFE_ADDRESS=Toshkent sh., ...
   OPEN_TIME=09:00
   CLOSE_TIME=23:00
   DELIVERY_PRICE=10000
   ```
   Kafe Qozog'istonda bo'lsa `COUNTRY=KZ` yozing — narxlar tengeda (₸), telefonlar +7 formatida,
   vaqt Olmaota bo'yicha bo'ladi (`DELIVERY_PRICE` ham tengeda, masalan `500`).
5. **Disk (Volume) qo'shing** — aks holda menyu va buyurtmalar har qayta ishga tushganda o'chib ketadi:
   loyiha sahifasida *+ Create* → *Volume* → servisni tanlang → *Mount path*: `/data`.
6. *Deploy* ni bosing. *Deployments* → *View logs* da `Bot ishga tushdi` yozuvi chiqsa — tayyor.
   Telegram'da botingizga `/start` yozing.
7. **Sayt uchun:** *Settings* → *Networking* → *Generate Domain*. Berilgan manzilni oching — kafe sayti.

Railway pullik xizmat: yangi akkauntga boshlash uchun bepul kredit beriladi, keyin oyiga taxminan 5 $
(Hobby tarifi). Aniq narxlar: [railway.com/pricing](https://railway.com/pricing).

## O'rnatish (kompyuterda)

### 1. Bot yarating
Telegram'da [@BotFather](https://t.me/BotFather) ga `/newbot` yozing va tokenni oling.
O'zingizning Telegram ID raqamingizni [@userinfobot](https://t.me/userinfobot) orqali bilib oling.

### 2. Kodni yuklab, kutubxonalarni o'rnating
```bash
git clone <repo-manzili>
cd Muhammadyusuf-Rozaliev
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Sozlamalar
```bash
cp .env.example .env             # Windows: copy .env.example .env
```
`.env` faylini oching va kamida quyidagilarni yozing:
```env
BOT_TOKEN=1234567890:AAAA...     # BotFather bergan token
ADMIN_IDS=123456789              # sizning ID (bir nechta bo'lsa: 111,222)
CAFE_NAME=Rayhon Kafe
CAFE_PHONE=+998 90 123 45 67
CAFE_ADDRESS=Toshkent sh., ...
```
Qolgan sozlamalar (ish vaqti, yetkazish narxi, minimal buyurtma, xarita koordinatalari)
`.env.example` faylida izohlari bilan ko'rsatilgan.

### 4. Ishga tushiring
```bash
python bot.py
```
Birinchi ishga tushishda menyu qo'shiladi: `COUNTRY=KZ` bo'lsa — BEEK FOOD menyusi (donerlar, fastfud, pitsa,
salatlar, italyan taomlari, shashliklar, setlar, kofe, choy, limonadlar, smuzi, milksheyklar, desertlar, qo'shimchalar),
har bir taom ruscha, qozoqcha va o'zbekcha nomi bilan. Menyu `app/demo_menu.py` faylida.
Uni Admin panel orqali o'zingizning menyuingizga almashtiring.
Namuna menyu kerak bo'lmasa, `.env` da `SEED_DEMO_MENU=0` qiling (bazani yaratishdan oldin).

## Buyurtmalarni xodimlar guruhiga yuborish (tavsiya etiladi)

Odatda buyurtmalar `ADMIN_IDS` dagi har bir adminga shaxsiy xabar bo'lib keladi.
Bir nechta xodim (kassir, oshpaz, kuryer) bo'lsa, guruh qulayroq:

1. Telegram'da guruh yarating va botni unga qo'shing.
2. Guruhda `/chatid` yozing — bot guruh ID raqamini yuboradi (masalan `-1001234567890`).
3. Shu raqamni `.env` dagi `ORDERS_CHAT_ID` ga yozing va botni qayta ishga tushiring.

Guruhdagi barcha a'zolar buyurtma holatini o'zgartira oladi; admin panel esa faqat `ADMIN_IDS` dagilarga ochiq.

## Serverda doimiy ishlatish (Linux, systemd)

`/etc/systemd/system/kafe-bot.service`:
```ini
[Unit]
Description=Kafe Telegram bot
After=network.target

[Service]
WorkingDirectory=/home/ubuntu/Muhammadyusuf-Rozaliev
ExecStart=/home/ubuntu/Muhammadyusuf-Rozaliev/.venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl enable --now kafe-bot
sudo journalctl -u kafe-bot -f     # loglarni ko'rish
```

## Loyiha tuzilishi

```
bot.py                  — ishga tushirish fayli (bot + sayt)
web/                    — sayt sahifasi: index.html, style.css, app.js, img/
app/
  config.py             — .env sozlamalarini o'qish
  db.py                 — SQLite: foydalanuvchilar, menyu, savat, buyurtmalar
  demo_menu.py          — namuna menyu
  keyboards.py          — barcha tugmalar
  orders.py             — buyurtma holatlari, matnlari, xodimlarga xabar
  web.py                — sayt serveri: menyu, rasmlar, saytdan buyurtma va uning holati
  handlers/
    start.py            — /start, kafe haqida, aloqa, fikr-mulohaza
    menu.py             — menyu va savatga qo'shish
    cart.py             — savat
    checkout.py         — buyurtma berish bosqichlari
    orders.py           — mijozning buyurtmalari
    staff.py            — xodimlar holatni o'zgartirishi
    admin.py            — admin panel
```

Barcha ma'lumotlar `kafe.db` faylida saqlanadi — vaqti-vaqti bilan nusxasini olib qo'ying.
