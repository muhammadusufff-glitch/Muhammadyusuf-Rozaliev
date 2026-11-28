/* Kafe sayti: menyu, savat, buyurtma berish va buyurtma holatini kuzatish.
 * Ma'lumotlar botning o'zidan keladi (/api/menu), buyurtma /api/orders ga yuboriladi.
 * Sayt matnlari quyidagi I18N lug'atida — ruscha (ru), qozoqcha (kk), o'zbekcha (uz).
 */
(() => {
  'use strict';

  // ---------------------------------------------------------------- matnlar
  const I18N = {
    ru: {
      lang_label: 'RU',
      page_title: '{cafe} — меню и доставка',
      nav_menu: 'Меню', nav_about: 'О нас', nav_contacts: 'Контакты',
      open_until: 'Открыто · до {close}', open_always: 'Открыто круглосуточно', closed_until: 'Закрыто · откроемся в {open}',
      hero_title: 'Вкусно, сытно <em>и всегда горячо</em>',
      hero_lead: 'Готовим сразу после заказа. Привезём к двери или соберём с собой — оформите заказ прямо на сайте за минуту.',
      hero_cta_menu: 'Смотреть меню', hero_cta_tg: 'Заказать в Telegram',
      fact_delivery: 'доставка', fact_free: 'бесплатно', fact_daily: 'каждый день', fact_always: 'круглосуточно', fact_items: 'блюд в меню',
      menu_title: 'Меню', menu_sub: 'Выберите блюда — корзина сохранится, даже если закроете страницу.',
      search_ph: 'Найти блюдо', nothing_found: 'Ничего не нашлось. Попробуйте другое слово.',
      menu_error: 'Не удалось загрузить меню. Проверьте интернет и попробуйте ещё раз.', retry: 'Повторить',
      add: 'Добавить', less: 'Меньше', more: 'Больше',
      about_title: 'О нас',
      about_text: '{cafe} — уютное кафе, где готовят быстро и от души. Свежие продукты каждый день, щедрые порции и честные цены. Заходите в гости или закажите доставку — мы рядом.',
      perk_fresh_t: 'Свежие продукты', perk_fresh: 'Закупаем каждый день и ничего не храним «на завтра».',
      perk_fast_t: 'Быстро', perk_fast: 'Начинаем готовить сразу после подтверждения заказа.',
      perk_delivery_t: 'Доставка и самовывоз', perk_delivery: 'Доставка — {price}. Или заберите заказ сами.',
      perk_pay_t: 'Удобная оплата', perk_pay: 'Наличными или картой при получении.',
      contacts_title: 'Контакты', c_address: 'Адрес', c_phone: 'Телефон', c_hours: 'Время работы',
      hours_daily: 'ежедневно {open} – {close}', hours_always: 'ежедневно, круглосуточно',
      tg_title: 'Удобнее в Telegram?', tg_text: 'В нашем боте то же меню, корзина и уведомления о статусе заказа.', tg_btn: 'Открыть бота',
      free: 'бесплатно',
      cart_title: 'Корзина', cart_open: 'Корзина', close: 'Закрыть', back: 'Назад',
      cart_empty_t: 'Корзина пока пуста', cart_empty: 'Добавьте что-нибудь вкусное из меню.', to_menu: 'Перейти в меню',
      clear: 'Очистить корзину', items_total: 'Блюда', delivery: 'Доставка', total: 'Итого',
      min_order_left: 'Минимальный заказ — {min}. Добавьте ещё на {left}.',
      checkout: 'Оформить заказ', checkout_title: 'Оформление',
      f_name: 'Ваше имя', f_phone: 'Телефон', f_type: 'Как получить', type_delivery: 'Доставка', type_pickup: 'Самовывоз',
      f_address: 'Адрес доставки', f_address_ph: 'Улица, дом, подъезд, квартира', pickup_from: 'Заберите заказ по адресу: {address}',
      f_payment: 'Оплата', pay_cash: 'Наличные', pay_card: 'Картой', pay_note: 'при получении',
      f_comment: 'Комментарий', f_comment_ph: 'Например: без лука, нужна сдача', optional: 'необязательно',
      closed_note: 'Сейчас кафе закрыто ({hours}). Заказ примем и обработаем, как только откроемся.',
      confirm: 'Подтвердить · {total}', sending: 'Отправляем…',
      e_name: 'Напишите имя (минимум 2 буквы)', e_phone: 'Проверьте номер, например {example}', e_address: 'Укажите адрес подробнее',
      e_unavailable: 'Некоторые блюда закончились — мы убрали их из корзины. Проверьте заказ.',
      e_min_order: 'Минимальный заказ — {min}', e_too_many: 'Слишком много заказов подряд. Попробуйте через несколько минут или позвоните нам.',
      e_network: 'Не удалось отправить заказ. Проверьте интернет и попробуйте ещё раз.',
      order_title: 'Ваш заказ', done_title: 'Заказ №{id} принят!',
      done_text: 'Мы получили ваш заказ. Статус обновляется здесь автоматически.',
      done_closed: 'Кафе сейчас закрыто — рассмотрим заказ, как только откроемся.',
      step_new: 'Отправлен в кафе', step_cooking: 'Готовится', step_ready: 'Готов', step_delivering: 'В пути', step_done: 'Выполнен', step_cancelled: 'Отменён',
      sd_new: 'Ждём подтверждения от кафе…', sd_cooking: 'Кафе приняло заказ и уже готовит 👨‍🍳',
      sd_ready_pickup: 'Заказ готов — можно забирать!', sd_ready_delivery: 'Заказ готов и скоро будет передан курьеру.',
      sd_delivering: 'Курьер уже в пути 🚚', sd_done: 'Заказ выполнен. Приятного аппетита!',
      sd_cancelled: 'Заказ отменён. Если это ошибка — позвоните нам: {phone}',
      chip_status: '№{id} · {status}', new_order: 'Новый заказ', call_cafe: 'Позвонить в кафе',
      added: '«{name}» — в корзине',
    },
    kk: {
      lang_label: 'ҚАЗ',
      page_title: '{cafe} — мәзір және жеткізу',
      nav_menu: 'Мәзір', nav_about: 'Біз туралы', nav_contacts: 'Байланыс',
      open_until: 'Ашық · {close} дейін', open_always: 'Тәулік бойы ашық', closed_until: 'Жабық · ашылу уақыты {open}',
      hero_title: 'Дәмді, тойымды <em>әрі әрдайым ыстық</em>',
      hero_lead: 'Тапсырыс түскен бойда дайындаймыз. Есігіңізге жеткіземіз немесе алып кетуге дайындап қоямыз — тапсырысты сайттан бір минутта беріңіз.',
      hero_cta_menu: 'Мәзірді көру', hero_cta_tg: 'Telegram арқылы тапсырыс',
      fact_delivery: 'жеткізу', fact_free: 'тегін', fact_daily: 'күн сайын', fact_always: 'тәулік бойы', fact_items: 'мәзірдегі тағам',
      menu_title: 'Мәзір', menu_sub: 'Тағамдарды таңдаңыз — бетті жапсаңыз да, себет сақталады.',
      search_ph: 'Тағам іздеу', nothing_found: 'Ештеңе табылмады. Басқа сөзбен іздеп көріңіз.',
      menu_error: 'Мәзірді жүктеу мүмкін болмады. Интернетті тексеріп, қайталап көріңіз.', retry: 'Қайталау',
      add: 'Қосу', less: 'Азайту', more: 'Көбейту',
      about_title: 'Біз туралы',
      about_text: '{cafe} — тез әрі шын ниетпен дайындайтын жайлы кафе. Күн сайын жаңа өнімдер, мол порциялар және әділ бағалар. Қонаққа келіңіз немесе жеткізуге тапсырыс беріңіз — біз жақынбыз.',
      perk_fresh_t: 'Жаңа өнімдер', perk_fresh: 'Күн сайын сатып аламыз, «ертеңге» ештеңе сақтамаймыз.',
      perk_fast_t: 'Жылдам', perk_fast: 'Тапсырыс расталған бойда дайындауды бастаймыз.',
      perk_delivery_t: 'Жеткізу және алып кету', perk_delivery: 'Жеткізу — {price}. Немесе тапсырысты өзіңіз алып кетіңіз.',
      perk_pay_t: 'Ыңғайлы төлем', perk_pay: 'Алған кезде қолма-қол немесе картамен.',
      contacts_title: 'Байланыс', c_address: 'Мекенжай', c_phone: 'Телефон', c_hours: 'Жұмыс уақыты',
      hours_daily: 'күн сайын {open} – {close}', hours_always: 'күн сайын, тәулік бойы',
      tg_title: 'Telegram ыңғайлырақ па?', tg_text: 'Ботымызда дәл осы мәзір, себет және тапсырыс күйі туралы хабарламалар бар.', tg_btn: 'Ботты ашу',
      free: 'тегін',
      cart_title: 'Себет', cart_open: 'Себет', close: 'Жабу', back: 'Артқа',
      cart_empty_t: 'Себет әзірге бос', cart_empty: 'Мәзірден дәмді бірдеңе қосыңыз.', to_menu: 'Мәзірге өту',
      clear: 'Себетті тазалау', items_total: 'Тағамдар', delivery: 'Жеткізу', total: 'Барлығы',
      min_order_left: 'Ең аз тапсырыс — {min}. Тағы {left} қосыңыз.',
      checkout: 'Тапсырыс беру', checkout_title: 'Рәсімдеу',
      f_name: 'Атыңыз', f_phone: 'Телефон', f_type: 'Алу тәсілі', type_delivery: 'Жеткізу', type_pickup: 'Өзім алып кетемін',
      f_address: 'Жеткізу мекенжайы', f_address_ph: 'Көше, үй, кіреберіс, пәтер', pickup_from: 'Тапсырысты мына мекенжайдан алыңыз: {address}',
      f_payment: 'Төлем', pay_cash: 'Қолма-қол', pay_card: 'Картамен', pay_note: 'алған кезде',
      f_comment: 'Түсініктеме', f_comment_ph: 'Мысалы: пиязсыз, қайтарым керек', optional: 'міндетті емес',
      closed_note: 'Қазір кафе жабық ({hours}). Тапсырысты қабылдаймыз, ашылған бойда өңдейміз.',
      confirm: 'Растау · {total}', sending: 'Жіберілуде…',
      e_name: 'Атыңызды жазыңыз (кемінде 2 әріп)', e_phone: 'Нөмірді тексеріңіз, мысалы {example}', e_address: 'Мекенжайды толығырақ жазыңыз',
      e_unavailable: 'Кейбір тағамдар таусылды — оларды себеттен алып тастадық. Тапсырысты тексеріңіз.',
      e_min_order: 'Ең аз тапсырыс — {min}', e_too_many: 'Тым көп тапсырыс берілді. Бірнеше минуттан кейін қайталаңыз немесе бізге қоңырау шалыңыз.',
      e_network: 'Тапсырысты жіберу мүмкін болмады. Интернетті тексеріп, қайталап көріңіз.',
      order_title: 'Сіздің тапсырысыңыз', done_title: 'Тапсырыс №{id} қабылданды!',
      done_text: 'Тапсырысыңызды алдық. Күйі осы жерде өздігінен жаңарып отырады.',
      done_closed: 'Кафе қазір жабық — ашылған бойда тапсырысты қараймыз.',
      step_new: 'Кафеге жіберілді', step_cooking: 'Дайындалуда', step_ready: 'Дайын', step_delivering: 'Жолда', step_done: 'Орындалды', step_cancelled: 'Бас тартылды',
      sd_new: 'Кафенің растауын күтудеміз…', sd_cooking: 'Кафе тапсырысты қабылдап, дайындап жатыр 👨‍🍳',
      sd_ready_pickup: 'Тапсырыс дайын — алып кетуге болады!', sd_ready_delivery: 'Тапсырыс дайын, жақында курьерге беріледі.',
      sd_delivering: 'Курьер жолда 🚚', sd_done: 'Тапсырыс орындалды. Ас болсын!',
      sd_cancelled: 'Тапсырыстан бас тартылды. Қате болса — бізге қоңырау шалыңыз: {phone}',
      chip_status: '№{id} · {status}', new_order: 'Жаңа тапсырыс', call_cafe: 'Кафеге қоңырау шалу',
      added: '«{name}» — себетте',
    },
    uz: {
      lang_label: "O'Z",
      page_title: '{cafe} — menyu va yetkazib berish',
      nav_menu: 'Menyu', nav_about: 'Biz haqimizda', nav_contacts: 'Aloqa',
      open_until: 'Ochiq · {close} gacha', open_always: '24 soat ochiq', closed_until: 'Yopiq · soat {open} da ochiladi',
      hero_title: "Mazali, to'yimli <em>va doim issiq</em>",
      hero_lead: "Buyurtma kelishi bilan tayyorlaymiz. Eshigingizgacha yetkazamiz yoki olib ketishga tayyorlab qo'yamiz — saytda bir daqiqada buyurtma bering.",
      hero_cta_menu: "Menyuni ko'rish", hero_cta_tg: 'Telegram orqali buyurtma',
      fact_delivery: 'yetkazish', fact_free: 'bepul', fact_daily: 'har kuni', fact_always: 'kecha-kunduz', fact_items: 'menyudagi taom',
      menu_title: 'Menyu', menu_sub: 'Taomlarni tanlang — sahifani yopsangiz ham savat saqlanib qoladi.',
      search_ph: 'Taom qidirish', nothing_found: "Hech narsa topilmadi. Boshqa so'z bilan qidirib ko'ring.",
      menu_error: "Menyuni yuklab bo'lmadi. Internetni tekshirib, qayta urinib ko'ring.", retry: 'Qayta urinish',
      add: "Qo'shish", less: 'Kamaytirish', more: "Ko'paytirish",
      about_title: 'Biz haqimizda',
      about_text: "{cafe} — tez va jon kuydirib taom tayyorlaydigan shinam kafe. Har kuni yangi mahsulotlar, to'kin porsiyalar va halol narxlar. Mehmonga keling yoki yetkazib berishga buyurtma bering — biz yaqinmiz.",
      perk_fresh_t: 'Yangi mahsulotlar', perk_fresh: "Har kuni xarid qilamiz, hech narsani «ertaga» deb saqlab qo'ymaymiz.",
      perk_fast_t: 'Tez', perk_fast: 'Buyurtma tasdiqlanishi bilan tayyorlashni boshlaymiz.',
      perk_delivery_t: 'Yetkazish va olib ketish', perk_delivery: "Yetkazish — {price}. Yoki buyurtmani o'zingiz olib keting.",
      perk_pay_t: "Qulay to'lov", perk_pay: 'Qabul qilganda naqd yoki karta bilan.',
      contacts_title: 'Aloqa', c_address: 'Manzil', c_phone: 'Telefon', c_hours: 'Ish vaqti',
      hours_daily: 'har kuni {open} – {close}', hours_always: 'har kuni, 24 soat',
      tg_title: 'Telegram qulayroqmi?', tg_text: 'Botimizda xuddi shu menyu, savat va buyurtma holati haqida xabarlar bor.', tg_btn: 'Botni ochish',
      free: 'bepul',
      cart_title: 'Savat', cart_open: 'Savat', close: 'Yopish', back: 'Orqaga',
      cart_empty_t: "Savat hozircha bo'sh", cart_empty: "Menyudan mazali narsa qo'shing.", to_menu: "Menyuga o'tish",
      clear: 'Savatni tozalash', items_total: 'Taomlar', delivery: 'Yetkazish', total: 'Jami',
      min_order_left: "Minimal buyurtma — {min}. Yana {left} qo'shing.",
      checkout: 'Buyurtma berish', checkout_title: 'Rasmiylashtirish',
      f_name: 'Ismingiz', f_phone: 'Telefon', f_type: 'Qabul qilish usuli', type_delivery: 'Yetkazib berish', type_pickup: 'Olib ketish',
      f_address: 'Yetkazish manzili', f_address_ph: "Ko'cha, uy, podyezd, xonadon", pickup_from: 'Buyurtmani shu manzildan olib keting: {address}',
      f_payment: "To'lov", pay_cash: 'Naqd pul', pay_card: 'Karta orqali', pay_note: 'qabul qilganda',
      f_comment: 'Izoh', f_comment_ph: 'Masalan: piyozsiz, qaytim kerak', optional: 'ixtiyoriy',
      closed_note: "Hozir kafe yopiq ({hours}). Buyurtmani qabul qilamiz va ochilishimiz bilan ko'rib chiqamiz.",
      confirm: 'Tasdiqlash · {total}', sending: 'Yuborilmoqda…',
      e_name: 'Ismingizni yozing (kamida 2 harf)', e_phone: 'Raqamni tekshiring, masalan {example}', e_address: 'Manzilni batafsilroq yozing',
      e_unavailable: 'Ba’zi taomlar tugadi — ularni savatdan olib tashladik. Buyurtmani tekshiring.',
      e_min_order: 'Minimal buyurtma — {min}', e_too_many: "Juda ko'p buyurtma berildi. Bir necha daqiqadan keyin urinib ko'ring yoki bizga qo'ng'iroq qiling.",
      e_network: "Buyurtmani yuborib bo'lmadi. Internetni tekshirib, qayta urinib ko'ring.",
      order_title: 'Buyurtmangiz', done_title: 'Buyurtma №{id} qabul qilindi!',
      done_text: "Buyurtmangizni oldik. Holati shu yerda o'zi yangilanib turadi.",
      done_closed: "Kafe hozir yopiq — ochilishimiz bilan buyurtmani ko'rib chiqamiz.",
      step_new: 'Kafega yuborildi', step_cooking: 'Tayyorlanmoqda', step_ready: 'Tayyor', step_delivering: "Yo'lda", step_done: 'Yakunlandi', step_cancelled: 'Bekor qilindi',
      sd_new: 'Kafe tasdiqlashini kutyapmiz…', sd_cooking: 'Kafe buyurtmani qabul qildi va tayyorlayapti 👨‍🍳',
      sd_ready_pickup: 'Buyurtma tayyor — olib ketishingiz mumkin!', sd_ready_delivery: 'Buyurtma tayyor, tez orada kuryerga beriladi.',
      sd_delivering: "Kuryer yo'lda 🚚", sd_done: 'Buyurtma yakunlandi. Yoqimli ishtaha!',
      sd_cancelled: "Buyurtma bekor qilindi. Xato bo'lsa — bizga qo'ng'iroq qiling: {phone}",
      chip_status: '№{id} · {status}', new_order: 'Yangi buyurtma', call_cafe: "Kafega qo'ng'iroq qilish",
      added: '«{name}» — savatda',
    },
  };

  const ICONS = {
    plus: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
    minus: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/></svg>',
    bag: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="9.5" cy="19.5" r="1.5"/><circle cx="17.5" cy="19.5" r="1.5"/><path d="M2.5 3.5h2.4l2.3 11a1.5 1.5 0 0 0 1.5 1.2h8.6a1.5 1.5 0 0 0 1.5-1.1L20.6 7.5H5.7"/></svg>',
    check: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>',
    x: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>',
    moon: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/></svg>',
    alert: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5v.01"/></svg>',
    pin: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11Z"/><circle cx="12" cy="10" r="2.5"/></svg>',
  };

  const FINISHED = ['done', 'cancelled'];
  const POLL_MS = 12000;
  const ORDER_TTL_MS = 12 * 60 * 60 * 1000; // 12 soatdan keyin eski buyurtma sahifadan olib tashlanadi

  // ---------------------------------------------------------------- holat
  const store = {
    get(key, fallback) {
      try {
        const raw = localStorage.getItem(key);
        return raw == null ? fallback : JSON.parse(raw);
      } catch (_) { return fallback; }
    },
    set(key, value) {
      try {
        if (value == null) localStorage.removeItem(key);
        else localStorage.setItem(key, JSON.stringify(value));
      } catch (_) { /* brauzer xotirasi yopiq — sayt baribir ishlaydi */ }
    },
  };

  const S = {
    data: null,
    lang: null,
    products: new Map(), // id -> {..., category}
    cart: sanitizeCart(store.get('cafe.cart', {})),
    order: store.get('cafe.order', null), // {id, key, ...status}
    form: Object.assign(
      { name: '', phone: '', address: '', delivery_type: 'delivery', payment: 'cash', comment: '' },
      store.get('cafe.form', {}),
    ),
    view: 'cart',
    query: '',
    sending: false,
    errors: {},
    formError: '',
    pollTimer: null,
  };

  function sanitizeCart(raw) {
    const cart = {};
    if (raw && typeof raw === 'object') {
      for (const [id, qty] of Object.entries(raw)) {
        const n = Math.min(99, Math.floor(Number(qty)));
        if (Number.isInteger(Number(id)) && n > 0) cart[id] = n;
      }
    }
    return cart;
  }

  // ---------------------------------------------------------------- yordamchilar
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  function t(key, vars) {
    const dict = I18N[S.lang] || I18N.ru;
    let text = dict[key] ?? I18N.ru[key] ?? key;
    if (vars) text = text.replace(/\{(\w+)\}/g, (_, name) => (vars[name] ?? ''));
    return text;
  }

  function money(amount) {
    const digits = String(Math.round(amount)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
    return `${digits} ${S.data ? S.data.currency : ''}`.trim();
  }

  function pick(names) {
    if (!names) return '';
    return names[S.lang] || (S.data && names[S.data.default_lang]) || Object.values(names).find(Boolean) || '';
  }

  function hoursText() {
    const cafe = S.data.cafe;
    return cafe.open_time ? t('hours_daily', { open: cafe.open_time, close: cafe.close_time }) : t('hours_always');
  }

  function cartLines() {
    return Object.entries(S.cart)
      .map(([id, qty]) => ({ product: S.products.get(Number(id)), qty }))
      .filter((line) => line.product);
  }

  function cartSummary() {
    const lines = cartLines();
    const count = lines.reduce((sum, line) => sum + line.qty, 0);
    const itemsTotal = lines.reduce((sum, line) => sum + line.qty * line.product.price, 0);
    const delivery = S.form.delivery_type === 'delivery' ? S.data.delivery_price : 0;
    return { lines, count, itemsTotal, delivery, total: itemsTotal + delivery };
  }

  function telegramUrl() {
    const username = S.data && S.data.cafe.bot_username;
    return username ? `https://t.me/${encodeURIComponent(username)}` : null;
  }

  function telHref(phone) {
    return `tel:${String(phone).replace(/[^\d+]/g, '')}`;
  }

  let toastTimer = null;
  function toast(message) {
    const el = $('#toast');
    el.textContent = message;
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.hidden = true; }, 2600);
  }

  // ---------------------------------------------------------------- til
  function detectLang(available) {
    const saved = store.get('cafe.lang', null);
    if (saved && available.includes(saved)) return saved;
    for (const code of navigator.languages || [navigator.language || '']) {
      const short = String(code).slice(0, 2).toLowerCase();
      if (available.includes(short)) return short;
    }
    return available[0];
  }

  function setLang(code) {
    S.lang = code;
    store.set('cafe.lang', code);
    renderAll();
  }

  function applyStaticTexts() {
    document.documentElement.lang = S.lang;
    $$('[data-i18n]').forEach((el) => { el.textContent = t(el.dataset.i18n); });
    $$('[data-i18n-html]').forEach((el) => { el.innerHTML = t(el.dataset.i18nHtml); }); // faqat lug'atdagi matn
    $$('[data-i18n-placeholder]').forEach((el) => { el.placeholder = t(el.dataset.i18nPlaceholder); });
    $$('[data-i18n-aria]').forEach((el) => { el.setAttribute('aria-label', t(el.dataset.i18nAria)); });
    if (S.data) document.title = t('page_title', { cafe: S.data.cafe.name });
  }

  function renderLangs() {
    const languages = S.data ? S.data.languages : Object.keys(I18N);
    $('#langs').innerHTML = languages
      .filter((code) => I18N[code])
      .map((code) => `<button type="button" data-lang="${code}" aria-pressed="${code === S.lang}">${esc(I18N[code].lang_label)}</button>`)
      .join('');
  }

  // ---------------------------------------------------------------- bosh qism
  function renderHero() {
    const { cafe } = S.data;
    const pill = $('#statusPill');
    pill.hidden = false;
    pill.classList.toggle('is-closed', !cafe.open_now);
    $('#statusText').textContent = !cafe.open_time
      ? t('open_always')
      : cafe.open_now ? t('open_until', { close: cafe.close_time }) : t('closed_until', { open: cafe.open_time });

    $('#heroEyebrow').textContent = S.data.categories.slice(0, 4).map((c) => pick(c.names)).join(' · ');

    const itemsCount = S.data.categories.reduce((sum, c) => sum + c.products.length, 0);
    const delivery = S.data.delivery_price ? money(S.data.delivery_price) : t('fact_free');
    const facts = [
      [delivery, t('fact_delivery')],
      cafe.open_time ? [`${cafe.open_time}–${cafe.close_time}`, t('fact_daily')] : ['24/7', t('fact_always')],
      [String(itemsCount), t('fact_items')],
    ];
    $('#heroFacts').innerHTML = facts.map(([value, label]) => `<li><strong>${esc(value)}</strong><span>${esc(label)}</span></li>`).join('');

    const tg = telegramUrl();
    $('#heroTelegram').hidden = !tg;
    if (tg) $('#heroTelegram').href = tg;
  }

  // ---------------------------------------------------------------- menyu
  function matches(product) {
    if (!S.query) return true;
    const haystack = [...Object.values(product.names), ...Object.values(product.descriptions)].join(' ').toLowerCase();
    return haystack.includes(S.query);
  }

  function actionHtml(product, small) {
    const qty = S.cart[product.id] || 0;
    if (!qty) {
      return `<button class="add" type="button" data-add="${product.id}" aria-label="${esc(t('add'))}: ${esc(pick(product.names))}">${ICONS.plus}</button>`;
    }
    return `<div class="stepper${small ? ' stepper--sm' : ''}">
      <button type="button" data-dec="${product.id}" aria-label="${esc(t('less'))}">${ICONS.minus}</button>
      <output aria-live="polite">${qty}</output>
      <button type="button" data-inc="${product.id}" aria-label="${esc(t('more'))}">${ICONS.plus}</button>
    </div>`;
  }

  function dishHtml(product, category, withMedia) {
    const name = esc(pick(product.names));
    const desc = pick(product.descriptions);
    const descHtml = desc ? `<p class="dish__desc">${esc(desc)}</p>` : '';
    const tint = `tint-${category.index % 5}`;
    if (withMedia) {
      const media = product.photo
        ? `<img src="${esc(product.photo)}" alt="${name}" loading="lazy" decoding="async">`
        : `<div class="dish__emoji ${tint}"><span>${esc(category.emoji || '🍽')}</span></div>`;
      return `<article class="dish" data-dish="${product.id}">
        <div class="dish__media">${media}</div>
        <div class="dish__body">
          <h4 class="dish__name">${name}</h4>${descHtml}
          <div class="dish__foot"><span class="dish__price">${money(product.price)}</span><span class="dish__action">${actionHtml(product)}</span></div>
        </div>
      </article>`;
    }
    const badge = product.photo
      ? `<span class="dish__badge"><img src="${esc(product.photo)}" alt="" loading="lazy" decoding="async"></span>`
      : `<span class="dish__badge ${tint}" aria-hidden="true">${esc(category.emoji || '🍽')}</span>`;
    return `<article class="dish dish--compact" data-dish="${product.id}">
      ${badge}
      <div class="dish__body"><h4 class="dish__name">${name}</h4>${descHtml}</div>
      <div class="dish__side"><span class="dish__price">${money(product.price)}</span><span class="dish__action">${actionHtml(product, true)}</span></div>
    </article>`;
  }

  function renderMenu() {
    const body = $('#menuBody');
    const sections = [];
    for (const category of S.data.categories) {
      const products = category.products.filter(matches);
      if (!products.length) continue;
      // Taomlarning kamida yarmida rasm bo'lsa — katta kartalar, aks holda ixcham ro'yxat
      const withPhoto = category.products.filter((p) => p.photo).length;
      const withMedia = withPhoto > 0 && withPhoto * 2 >= category.products.length;
      sections.push(`<section class="cat" id="cat-${category.id}" data-cat="${category.id}">
        <h3 class="cat__title"><span aria-hidden="true">${esc(category.emoji)}</span> ${esc(pick(category.names))} <small>${products.length}</small></h3>
        <div class="grid${withMedia ? '' : ' grid--compact'}">${products.map((p) => dishHtml(p, category, withMedia)).join('')}</div>
      </section>`);
    }
    body.innerHTML = sections.length ? sections.join('') : `<p class="empty-search">${esc(t('nothing_found'))}</p>`;
    renderCats();
    observeSections();
  }

  function renderCats() {
    const visible = S.data.categories.filter((c) => c.products.some(matches));
    $('#catsTrack').innerHTML = visible
      .map((c) => `<button type="button" data-goto="${c.id}"><span aria-hidden="true">${esc(c.emoji)}</span>${esc(pick(c.names))}</button>`)
      .join('');
  }

  function setActiveCat(id) {
    const track = $('#catsTrack');
    let active = null;
    $$('button', track).forEach((btn) => {
      const on = btn.dataset.goto === String(id);
      btn.classList.toggle('is-active', on);
      if (on) active = btn;
    });
    if (active) {
      const left = active.offsetLeft - track.clientWidth / 2 + active.clientWidth / 2;
      track.scrollTo({ left: Math.max(0, left), behavior: 'smooth' });
    }
  }

  let sectionObserver = null;
  function observeSections() {
    if (sectionObserver) sectionObserver.disconnect();
    if (!('IntersectionObserver' in window)) return;
    sectionObserver = new IntersectionObserver((entries) => {
      const hit = entries.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
      if (hit) setActiveCat(hit.target.dataset.cat);
    }, { rootMargin: '-30% 0px -60% 0px' });
    $$('.cat').forEach((section) => sectionObserver.observe(section));
  }

  function updateDish(id) {
    const product = S.products.get(Number(id));
    $$(`[data-dish="${id}"] .dish__action`).forEach((slot) => {
      const compact = slot.closest('.dish--compact');
      slot.innerHTML = actionHtml(product, Boolean(compact));
    });
  }

  // ---------------------------------------------------------------- savat
  function setQty(id, qty, source) {
    const key = String(id);
    const before = S.cart[key] || 0;
    const next = Math.max(0, Math.min(99, qty));
    if (next) S.cart[key] = next; else delete S.cart[key];
    store.set('cafe.cart', S.cart);
    updateDish(key);
    renderCartIndicators(next > before);
    if (!$('#drawer').hidden && S.view === 'cart') renderDrawer();
    if (source === 'menu' && !before && next) {
      const product = S.products.get(Number(id));
      if (product && window.matchMedia('(min-width: 761px)').matches) toast(t('added', { name: pick(product.names) }));
    }
  }

  function renderCartIndicators(bump) {
    const { count, itemsTotal } = cartSummary();
    const badge = $('#cartCount');
    badge.hidden = !count;
    badge.textContent = count;
    if (bump) {
      const btn = $('#cartBtn');
      btn.classList.remove('bump');
      void btn.offsetWidth; // animatsiyani qayta boshlash
      btn.classList.add('bump');
    }
    $('#cartBar').hidden = !count || !$('#drawer').hidden;
    $('#cartBarCount').textContent = count;
    $('#cartBarSum').textContent = money(itemsTotal);
  }

  // ---------------------------------------------------------------- oyna (drawer)
  let lastFocus = null;

  function openDrawer(view) {
    S.view = view;
    S.formError = '';
    const drawer = $('#drawer');
    if (drawer.hidden) {
      lastFocus = document.activeElement;
      drawer.hidden = false;
      document.body.classList.add('no-scroll');
      requestAnimationFrame(() => requestAnimationFrame(() => drawer.classList.add('is-open')));
    }
    renderDrawer();
    renderCartIndicators(false);
    setTimeout(() => $('.drawer__panel').focus({ preventScroll: true }), 60);
  }

  function closeDrawer() {
    const drawer = $('#drawer');
    if (drawer.hidden) return;
    drawer.classList.remove('is-open');
    document.body.classList.remove('no-scroll');
    setTimeout(() => {
      drawer.hidden = true;
      renderCartIndicators(false);
    }, 300);
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  }

  let renderedView = null;
  function renderDrawer() {
    if (!S.data) return;
    $('#drawerBack').hidden = S.view !== 'checkout';
    if (S.view === 'checkout') renderCheckout();
    else if (S.view === 'done' && S.order) renderDone();
    else { S.view = 'cart'; renderCart(); }
    if (renderedView !== S.view) $('#drawerBody').scrollTop = 0; // yangi oyna boshidan ko'rinsin
    renderedView = S.view;
  }

  function thumbHtml(product) {
    if (product.photo) return `<span class="cart-item__thumb"><img src="${esc(product.photo)}" alt="" loading="lazy"></span>`;
    return `<span class="cart-item__thumb tint-${product.category.index % 5}" aria-hidden="true">${esc(product.category.emoji || '🍽')}</span>`;
  }

  function totalsHtml(summary, withDelivery) {
    const rows = [`<div><span>${esc(t('items_total'))}</span><span>${money(summary.itemsTotal)}</span></div>`];
    if (withDelivery && S.form.delivery_type === 'delivery') {
      rows.push(`<div><span>${esc(t('delivery'))}</span><span>${summary.delivery ? money(summary.delivery) : esc(t('free'))}</span></div>`);
    }
    const grand = withDelivery ? summary.total : summary.itemsTotal;
    rows.push(`<div class="totals__grand"><span>${esc(t('total'))}</span><span>${money(grand)}</span></div>`);
    return `<div class="totals">${rows.join('')}</div>`;
  }

  function renderCart() {
    $('#drawerTitle').textContent = t('cart_title');
    const summary = cartSummary();
    const body = $('#drawerBody');
    const foot = $('#drawerFoot');
    if (!summary.lines.length) {
      body.innerHTML = `<div class="cart-empty">
        <span class="cart-empty__icon">${ICONS.bag}</span>
        <h3>${esc(t('cart_empty_t'))}</h3><p>${esc(t('cart_empty'))}</p>
        <a class="btn btn--primary" href="#menu" data-close>${esc(t('to_menu'))}</a>
      </div>`;
      foot.innerHTML = '';
      return;
    }
    body.innerHTML = `<ul class="cart-list">${summary.lines.map(({ product, qty }) => `
      <li class="cart-item">
        ${thumbHtml(product)}
        <div class="cart-item__info">
          <div class="cart-item__name">${esc(pick(product.names))}</div>
          <div class="cart-item__price">${money(product.price)}</div>
        </div>
        <div class="cart-item__side">
          <span class="cart-item__sum">${money(product.price * qty)}</span>
          <div class="stepper stepper--sm">
            <button type="button" data-dec="${product.id}" aria-label="${esc(t('less'))}">${ICONS.minus}</button>
            <output>${qty}</output>
            <button type="button" data-inc="${product.id}" aria-label="${esc(t('more'))}">${ICONS.plus}</button>
          </div>
        </div>
      </li>`).join('')}</ul>
      <div class="cart-tools"><button class="link-btn" type="button" data-clear>${esc(t('clear'))}</button></div>`;

    const min = S.data.min_order;
    const short = min && summary.itemsTotal < min;
    foot.innerHTML = `${short ? `<div class="note note--warn">${ICONS.alert}<span>${esc(t('min_order_left', { min: money(min), left: money(min - summary.itemsTotal) }))}</span></div>` : ''}
      ${totalsHtml(summary, false)}
      <button class="btn btn--primary" type="button" data-checkout ${short ? 'disabled' : ''}>${esc(t('checkout'))}</button>`;
  }

  function fieldError(name) {
    return S.errors[name] ? `<span class="field__error">${esc(S.errors[name])}</span>` : '';
  }

  function renderCheckout() {
    $('#drawerTitle').textContent = t('checkout_title');
    const summary = cartSummary();
    if (!summary.lines.length) { S.view = 'cart'; renderCart(); return; }
    const f = S.form;
    const { cafe } = S.data;
    const isDelivery = f.delivery_type === 'delivery';
    const deliveryNote = S.data.delivery_price ? `+${money(S.data.delivery_price)}` : t('free');

    $('#drawerBody').innerHTML = `
      ${cafe.open_now ? '' : `<div class="note note--warn">${ICONS.moon}<span>${esc(t('closed_note', { hours: hoursText() }))}</span></div>`}
      <form class="form" id="checkoutForm" novalidate>
        <label class="field">
          <span class="field__label">${esc(t('f_name'))}</span>
          <input class="input${S.errors.name ? ' is-invalid' : ''}" name="name" autocomplete="name" maxlength="64" required value="${esc(f.name)}">
          ${fieldError('name')}
        </label>
        <label class="field">
          <span class="field__label">${esc(t('f_phone'))}</span>
          <input class="input${S.errors.phone ? ' is-invalid' : ''}" name="phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="32" required placeholder="${esc(S.data.phone_example)}" value="${esc(f.phone)}">
          ${fieldError('phone')}
        </label>
        <fieldset class="field fieldset">
          <legend class="field__label">${esc(t('f_type'))}</legend>
          <div class="segmented">
            <label><input type="radio" name="delivery_type" value="delivery" ${isDelivery ? 'checked' : ''}><span>${esc(t('type_delivery'))}<small>${esc(deliveryNote)}</small></span></label>
            <label><input type="radio" name="delivery_type" value="pickup" ${isDelivery ? '' : 'checked'}><span>${esc(t('type_pickup'))}<small>${esc(t('free'))}</small></span></label>
          </div>
        </fieldset>
        ${isDelivery ? `
        <label class="field">
          <span class="field__label">${esc(t('f_address'))}</span>
          <textarea class="input${S.errors.address ? ' is-invalid' : ''}" name="address" rows="2" maxlength="300" autocomplete="street-address" placeholder="${esc(t('f_address_ph'))}">${esc(f.address)}</textarea>
          ${fieldError('address')}
        </label>` : `<div class="note note--info">${ICONS.pin}<span>${esc(t('pickup_from', { address: cafe.address }))}</span></div>`}
        <fieldset class="field fieldset">
          <legend class="field__label">${esc(t('f_payment'))}</legend>
          <div class="segmented">
            <label><input type="radio" name="payment" value="cash" ${f.payment === 'card' ? '' : 'checked'}><span>${esc(t('pay_cash'))}<small>${esc(t('pay_note'))}</small></span></label>
            <label><input type="radio" name="payment" value="card" ${f.payment === 'card' ? 'checked' : ''}><span>${esc(t('pay_card'))}<small>${esc(t('pay_note'))}</small></span></label>
          </div>
        </fieldset>
        <label class="field">
          <span class="field__label">${esc(t('f_comment'))} <small>${esc(t('optional'))}</small></span>
          <textarea class="input" name="comment" rows="2" maxlength="500" placeholder="${esc(t('f_comment_ph'))}">${esc(f.comment)}</textarea>
        </label>
      </form>`;

    $('#drawerFoot').innerHTML = `
      ${S.formError ? `<div class="note note--error">${ICONS.alert}<span>${esc(S.formError)}</span></div>` : ''}
      ${totalsHtml(summary, true)}
      <button class="btn btn--primary" type="submit" form="checkoutForm" ${S.sending ? 'disabled' : ''}>
        ${esc(S.sending ? t('sending') : t('confirm', { total: money(summary.total) }))}
      </button>`;
  }

  function validate() {
    const errors = {};
    const f = S.form;
    if (f.name.trim().length < 2) errors.name = t('e_name');
    if (f.phone.replace(/\D/g, '').length < 9) errors.phone = t('e_phone', { example: S.data.phone_example });
    if (f.delivery_type === 'delivery' && f.address.trim().length < 5) errors.address = t('e_address');
    return errors;
  }

  async function submitOrder() {
    if (S.sending) return;
    S.errors = validate();
    S.formError = '';
    if (Object.keys(S.errors).length) {
      renderCheckout();
      const first = $('#checkoutForm .is-invalid');
      if (first) first.focus();
      return;
    }
    const summary = cartSummary();
    const payload = {
      items: summary.lines.map(({ product, qty }) => ({ id: product.id, qty })),
      name: S.form.name.trim(),
      phone: S.form.phone.trim(),
      delivery_type: S.form.delivery_type,
      address: S.form.address.trim(),
      payment: S.form.payment,
      comment: S.form.comment.trim(),
      lang: S.lang,
    };
    S.sending = true;
    renderCheckout();
    try {
      const response = await fetch('/api/orders', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      const data = await response.json().catch(() => ({}));
      if (response.ok) {
        S.order = {
          id: data.id, key: data.key, status: 'new', delivery_type: payload.delivery_type,
          total: data.total, after_hours: data.after_hours, placed_at: Date.now(),
        };
        store.set('cafe.order', S.order);
        S.cart = {};
        store.set('cafe.cart', S.cart);
        store.set('cafe.form', { ...S.form, comment: '' });
        S.form.comment = '';
        S.view = 'done';
        S.data.categories.forEach((c) => c.products.forEach((p) => updateDish(p.id)));
        renderCartIndicators(false);
        renderOrderChip();
        renderDrawer();
        pollOrder();
        startPolling();
        return;
      }
      handleOrderError(data);
    } catch (_) {
      S.formError = t('e_network');
    } finally {
      S.sending = false;
      if (S.view === 'checkout') renderCheckout();
    }
  }

  function handleOrderError(data) {
    switch (data.error) {
      case 'name': S.errors.name = t('e_name'); break;
      case 'phone': S.errors.phone = t('e_phone', { example: S.data.phone_example }); break;
      case 'address': S.errors.address = t('e_address'); break;
      case 'min_order': S.formError = t('e_min_order', { min: money(data.min) }); break;
      case 'too_many': S.formError = t('e_too_many'); break;
      case 'unavailable':
      case 'empty_cart':
        (data.ids || []).forEach((id) => { delete S.cart[String(id)]; updateDish(id); });
        store.set('cafe.cart', S.cart);
        renderCartIndicators(false);
        S.formError = t('e_unavailable');
        loadMenu(true); // menyuni yangilaymiz — tugagan taomlar yashirinsin
        break;
      default: S.formError = t('e_network');
    }
  }

  // ---------------------------------------------------------------- buyurtma holati
  function steps(order) {
    return order.delivery_type === 'delivery'
      ? ['new', 'cooking', 'ready', 'delivering', 'done']
      : ['new', 'cooking', 'ready', 'done'];
  }

  function statusLine(order) {
    if (order.status === 'ready') return t(order.delivery_type === 'pickup' ? 'sd_ready_pickup' : 'sd_ready_delivery');
    if (order.status === 'cancelled') return t('sd_cancelled', { phone: S.data.cafe.phone });
    return t(`sd_${order.status}`);
  }

  function renderDone() {
    const order = S.order;
    $('#drawerTitle').textContent = t('order_title');
    const cancelled = order.status === 'cancelled';
    const list = steps(order);
    const current = list.indexOf(order.status);
    const track = cancelled ? '' : `<ol class="track">${list.map((step, i) => {
      const cls = i < current || order.status === 'done' ? 'is-done' : i === current ? 'is-current' : '';
      return `<li class="${cls}"><span class="track__dot">${cls === 'is-done' ? ICONS.check : ''}</span>${esc(t(`step_${step}`))}</li>`;
    }).join('')}</ol>`;

    const items = order.items
      ? `<ul class="done__items">${order.items.map((item) => `<li><span>${esc(pick(item.names))} × ${item.qty}</span><span>${money(item.price * item.qty)}</span></li>`).join('')}
          ${order.delivery_price ? `<li><span>${esc(t('delivery'))}</span><span>${money(order.delivery_price)}</span></li>` : ''}
          <li class="totals__grand"><span>${esc(t('total'))}</span><span>${money(order.total)}</span></li></ul>`
      : '';

    $('#drawerBody').innerHTML = `<div class="done">
      <div class="done__hero">
        <span class="done__badge${cancelled ? ' is-cancelled' : ''}">${cancelled ? ICONS.x : ICONS.check}</span>
        <h3>${esc(t('done_title', { id: order.id }))}</h3>
        <p><strong>${esc(statusLine(order))}</strong></p>
        ${cancelled || FINISHED.includes(order.status) ? '' : `<p>${esc(t('done_text'))}</p>`}
      </div>
      ${order.after_hours && order.status === 'new' ? `<div class="note note--warn">${ICONS.moon}<span>${esc(t('done_closed'))}</span></div>` : ''}
      ${track}
      ${items}
    </div>`;
    $('#drawerFoot').innerHTML = `<div class="done__actions">
      <a class="btn btn--outline" href="${esc(telHref(S.data.cafe.phone))}">${esc(t('call_cafe'))}</a>
      <button class="btn btn--primary" type="button" data-new-order>${esc(t('new_order'))}</button>
    </div>`;
  }

  function renderOrderChip() {
    const chip = $('#orderChip');
    chip.hidden = !S.order;
    if (S.order) {
      chip.classList.toggle('is-finished', FINISHED.includes(S.order.status));
      $('#orderChipText').textContent = t('chip_status', { id: S.order.id, status: t(`step_${S.order.status}`) });
    }
  }

  async function pollOrder() {
    if (!S.order) return;
    try {
      const response = await fetch(`/api/orders/${encodeURIComponent(S.order.id)}?key=${encodeURIComponent(S.order.key)}`, { cache: 'no-store' });
      if (response.status === 404) { forgetOrder(); return; }
      if (!response.ok) return;
      const data = await response.json();
      S.order = { ...S.order, ...data };
      store.set('cafe.order', S.order);
      renderOrderChip();
      if (!$('#drawer').hidden && S.view === 'done') renderDone();
      if (FINISHED.includes(S.order.status)) stopPolling();
    } catch (_) { /* internet yo'q — keyingi safar urinib ko'ramiz */ }
  }

  function startPolling() {
    stopPolling();
    if (S.order && !FINISHED.includes(S.order.status)) S.pollTimer = setInterval(pollOrder, POLL_MS);
  }

  function stopPolling() {
    clearInterval(S.pollTimer);
    S.pollTimer = null;
  }

  function forgetOrder() {
    stopPolling();
    S.order = null;
    store.set('cafe.order', null);
    renderOrderChip();
  }

  // ---------------------------------------------------------------- aloqa va boshqalar
  function renderInfo() {
    const { cafe } = S.data;
    $('#aboutText').textContent = t('about_text', { cafe: cafe.name });
    $('#perkDelivery').textContent = t('perk_delivery', { price: S.data.delivery_price ? money(S.data.delivery_price) : t('free') });
    $('#cAddress').textContent = cafe.address;
    $('#cPhone').textContent = cafe.phone;
    $('#cPhone').href = telHref(cafe.phone);
    $('#cHours').textContent = hoursText();

    const gis = S.data.country === 'KZ' ? '2gis.kz' : '2gis.uz';
    const query = encodeURIComponent(cafe.address);
    const hasPoint = cafe.latitude != null && cafe.longitude != null;
    const links = hasPoint
      ? [
          ['2GIS', `https://${gis}/geo/${cafe.longitude},${cafe.latitude}`],
          ['Yandex', `https://${S.data.yandex_domain}/maps/?pt=${cafe.longitude},${cafe.latitude}&z=17&l=map`],
          ['Google', `https://maps.google.com/?q=${cafe.latitude},${cafe.longitude}`],
        ]
      : [
          ['2GIS', `https://${gis}/search/${query}`],
          ['Yandex', `https://${S.data.yandex_domain}/maps/?text=${query}`],
          ['Google', `https://www.google.com/maps/search/?api=1&query=${query}`],
        ];
    $('#mapLinks').innerHTML = cafe.address && cafe.address !== '—'
      ? links.map(([label, href]) => `<a href="${esc(href)}" target="_blank" rel="noopener">${label}</a>`).join('')
      : '';

    const tg = telegramUrl();
    $('#tgCard').hidden = !tg;
    if (tg) {
      $('#tgLink').href = tg;
      $('#tgName').textContent = `@${cafe.bot_username}`;
    }
    $('#footerNote').textContent = `© ${new Date().getFullYear()} ${cafe.name} · ${cafe.phone}`;
  }

  function renderAll() {
    renderLangs();
    applyStaticTexts();
    if (!S.data) return;
    renderHero();
    renderMenu();
    renderInfo();
    renderCartIndicators(false);
    renderOrderChip();
    if (!$('#drawer').hidden) renderDrawer();
  }

  // ---------------------------------------------------------------- yuklash
  async function loadMenu(quiet) {
    try {
      const response = await fetch('/api/menu', { cache: 'no-store' });
      if (!response.ok) throw new Error(String(response.status));
      const data = await response.json();
      S.data = data;
      S.products = new Map();
      data.categories.forEach((category, index) => {
        category.index = index;
        category.products.forEach((product) => { product.category = category; S.products.set(product.id, product); });
      });
      // Menyudan olib tashlangan taomlarni savatdan chiqaramiz
      for (const id of Object.keys(S.cart)) if (!S.products.has(Number(id))) delete S.cart[id];
      store.set('cafe.cart', S.cart);
      if (!S.lang || !data.languages.includes(S.lang)) S.lang = detectLang(data.languages);
      renderAll();
    } catch (_) {
      if (quiet) return;
      $('#menuBody').innerHTML = `<div class="load-error"><p>${esc(t('menu_error'))}</p><button class="btn btn--primary" type="button" data-retry>${esc(t('retry'))}</button></div>`;
    }
  }

  // ---------------------------------------------------------------- hodisalar
  document.addEventListener('click', (event) => {
    const target = event.target.closest('button, a');
    if (!target) return;
    const { dataset } = target;

    if (dataset.lang) { setLang(dataset.lang); return; }
    if (dataset.add) { setQty(dataset.add, (S.cart[dataset.add] || 0) + 1, 'menu'); return; }
    if (dataset.inc) { setQty(dataset.inc, (S.cart[dataset.inc] || 0) + 1); return; }
    if (dataset.dec) { setQty(dataset.dec, (S.cart[dataset.dec] || 0) - 1); return; }
    if (dataset.goto) {
      const section = document.getElementById(`cat-${dataset.goto}`);
      if (section) section.scrollIntoView({ behavior: 'smooth', block: 'start' });
      setActiveCat(dataset.goto);
      return;
    }
    if (target.id === 'cartBtn' || target.id === 'cartBar') { openDrawer('cart'); return; }
    if (target.id === 'orderChip') { openDrawer('done'); pollOrder(); return; }
    if (target.id === 'drawerBack') { S.view = 'cart'; renderDrawer(); return; }
    if (dataset.retry !== undefined) { loadMenu(); return; }
    if (dataset.clear !== undefined) {
      S.cart = {};
      store.set('cafe.cart', S.cart);
      S.data.categories.forEach((c) => c.products.forEach((p) => updateDish(p.id)));
      renderCartIndicators(false);
      renderDrawer();
      return;
    }
    if (dataset.checkout !== undefined) { S.errors = {}; S.formError = ''; S.view = 'checkout'; renderDrawer(); return; }
    if (dataset.newOrder !== undefined) {
      forgetOrder();
      closeDrawer();
      document.getElementById('menu').scrollIntoView({ behavior: 'smooth' });
      return;
    }
    if (dataset.close !== undefined) {
      if (target.tagName === 'A') { closeDrawer(); return; } // havola o'z ishini qiladi
      closeDrawer();
    }
  });

  $('.drawer__backdrop').addEventListener('click', closeDrawer);

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') closeDrawer();
  });

  document.addEventListener('input', (event) => {
    const el = event.target;
    if (el.id === 'search') {
      S.query = el.value.trim().toLowerCase();
      if (S.data) renderMenu();
      return;
    }
    if (el.form && el.form.id === 'checkoutForm' && el.name in S.form) {
      S.form[el.name] = el.value;
      store.set('cafe.form', S.form);
      if (S.errors[el.name]) {
        delete S.errors[el.name];
        el.classList.remove('is-invalid');
        const msg = el.parentElement.querySelector('.field__error');
        if (msg) msg.remove();
      }
    }
  });

  document.addEventListener('change', (event) => {
    const el = event.target;
    if (el.form && el.form.id === 'checkoutForm' && el.type === 'radio') {
      S.form[el.name] = el.value;
      store.set('cafe.form', S.form);
      renderCheckout();
    }
  });

  document.addEventListener('submit', (event) => {
    if (event.target.id === 'checkoutForm') {
      event.preventDefault();
      submitOrder();
    }
  });

  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible' && S.order && !FINISHED.includes(S.order.status)) pollOrder();
  });

  // ---------------------------------------------------------------- boshlash
  S.lang = detectLang(Object.keys(I18N));
  if (S.order && !(S.order.id && S.order.key && Date.now() - (S.order.placed_at || 0) < ORDER_TTL_MS)) forgetOrder();
  renderAll();
  loadMenu();
  if (S.order && !FINISHED.includes(S.order.status)) { pollOrder(); startPolling(); }
})();
