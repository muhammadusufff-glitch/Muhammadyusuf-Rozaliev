/* Kafe sayti: menyu, savat, buyurtma berish va buyurtma holatini kuzatish.
 * Ma'lumotlar botning o'zidan keladi (/api/menu), buyurtma /api/orders ga yuboriladi.
 * Sayt matnlari quyidagi I18N lug'atida — ruscha (ru), qozoqcha (kk), o'zbekcha (uz).
 * {price}, {phone}, {address} kabi joylarga kafe sozlamalaridagi qiymatlar qo'yiladi.
 */
(() => {
  'use strict';

  // ---------------------------------------------------------------- matnlar
  const I18N = {
    ru: {
      lang_label: 'RU',
      page_title: '{cafe} — меню и доставка',
      nav_menu: 'Меню', nav_how: 'Как заказать', nav_contacts: 'Контакты',
      open_until: 'Открыто · до {close}', open_always: 'Открыто круглосуточно', closed_until: 'Закрыто · откроемся в {open}',
      hero_t1: 'Вкусно, сытно и всегда', hero_t2: 'горячо',
      hero_lead: 'Готовим сразу после заказа. Привезём к двери или соберём с собой — закажите прямо на сайте.',
      hero_cta_menu: 'Смотреть меню', hero_cta_tg: 'Заказать в Telegram',
      why_chip1: 'Готовить некогда', why_chip2: 'Доставку ждёшь вечность', why_chip3: 'Привезли остывшим', why_chip4: 'Не знаешь, что заказать',
      why_big: 'и всё это можно заказать за {num} минуту — без звонков',
      fan_title: 'Почему выбирают нас?',
      fan_fresh_t: 'Свежие продукты', fan_fresh: 'Закупаем каждый день',
      fan_delivery_t: 'Доставка {price}', fan_delivery_free_t: 'Бесплатная доставка', fan_delivery: 'Привезём горячим к двери',
      fan_menu_t: '{n} блюд', fan_menu: 'в нашем меню',
      fan_pickup_t: 'Самовывоз', fan_pickup: 'Заберите сами — бесплатно',
      fan_pay_t: 'Удобная оплата', fan_pay: '{pay}',
      how_title: 'Как заказать', step_label: 'Шаг {n}',
      s1_t: 'Выберите блюда', s1_1: 'Листайте меню по категориям', s1_2: 'Ищите блюдо по названию', s1_3: 'Корзина сохранится, даже если закроете сайт', s1_4: 'Меню то же, что в нашем Telegram-боте',
      s2_t: 'Оформите заказ', s2_1: 'Укажите имя и телефон', s2_2: 'Доставка ({price}), самовывоз или в кафе', s2_3: 'Оплата: {pay}', s2_4: 'Комментарий: без лука, нужна сдача…',
      s3_t: 'Кафе подтвердит', s3_1: 'Заказ сразу приходит на кассу', s3_2: 'Готовим сразу после подтверждения', s3_3: 'Кафе закрыто? Обработаем, как откроемся', s3_4: 'Есть вопрос? Позвоните: {phone}',
      s4_t: 'Получите заказ', s4_1: 'Статус обновляется прямо на сайте', s4_2: 'Готовится → Готов → В пути', s4_3: 'Курьер привезёт к двери', s4_4: 'Или заберите сами: {address}',
      marquee_title: 'В нашем меню',
      menu_title: 'Меню', menu_sub: 'Выберите блюда — корзина сохранится, даже если закроете страницу.', dishes: 'блюд',
      search_ph: 'Найти блюдо', nothing_found: 'Ничего не нашлось. Попробуйте другое слово.',
      menu_error: 'Не удалось загрузить меню. Проверьте интернет и попробуйте ещё раз.', retry: 'Повторить',
      add: 'Добавить', less: 'Меньше', more: 'Больше',
      sets_title: 'Комбо-сеты', sets_sub: 'Готовые наборы — для себя и для компании', plan_add: 'В корзину', plan_in_cart: 'В корзине · {n}',
      faq_title: 'Частые вопросы',
      q_delivery: 'Сколько стоит доставка?', a_delivery: 'Доставка — {price}. Самовывоз бесплатный: {address}.', a_delivery_free: 'Доставка бесплатная. Можно и забрать самому: {address}.',
      q_pay: 'Как оплатить заказ?', a_pay: 'Способы оплаты: {pay}. Если платите заранее (перевод или счёт), заказ начнём готовить после подтверждения оплаты.', a_pay_cash: 'Наличными при получении заказа.',
      q_hours: 'Когда вы работаете?', a_hours: 'Мы работаем {hours}. Заказ можно оставить и когда кафе закрыто — обработаем, как только откроемся.',
      q_track: 'Как узнать, где мой заказ?', a_track: 'После оформления статус обновляется прямо на этом сайте: «Готовится», «Готов», «В пути». Номер заказа виден вверху страницы.',
      q_min: 'Есть минимальная сумма заказа?', a_min: 'Да, минимальный заказ — {min}.',
      q_tg: 'Можно заказать в Telegram?', a_tg: 'Да, в нашем боте @{bot} то же меню, корзина и уведомления о статусе.',
      q_change: 'Как изменить или отменить заказ?', a_change: 'Позвоните нам: {phone} — всё поправим.',
      contacts_title: 'Контакты', c_address: 'Адрес', c_phone: 'Телефон', c_hours: 'Время работы', call: 'Позвонить',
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
      type_dinein: 'В кафе', type_dinein_sub: 'за столом', f_arrival: 'Когда придёте?',
      arr_0: 'Я уже здесь', arr_15: 'Через 15 мин', arr_30: 'Через 30 мин', arr_60: 'Через час',
      f_table: 'Номер стола', f_table_ph: 'например, 5', arrival_note: 'Приготовим к вашему приходу — сядете и сразу поедите горячим.',
      table_chip: 'Стол №{n}', table_banner: 'Вы за столом №{n}. Выберите блюда — заказ принесём прямо к вам.',
      table_note: 'Заказ принесём к столу №{n}.', e_table: 'Проверьте номер стола (коротко, например 5)', e_arrival: 'Выберите, когда придёте',
      sd_ready_dinein: 'Заказ готов — подаём к столу 🍽',
      f_payment: 'Оплата', pay_short_cash: 'наличные', pay_short_transfer: 'перевод', pay_short_remote: 'удалённая оплата', pay_short_qr: 'Kaspi QR',
      pay_kind_transfer: 'на номер Kaspi / Halyk, затем чек', pay_kind_qr: 'оплата по QR-коду', pay_kind_remote: 'счёт придёт на ваш номер', pay_kind_cash: 'курьеру или на кассе',
      f_remote_bank: 'Через какой банк выставить счёт?', e_bank: 'Выберите банк', f_pay_phone: 'Номер в {bank} для счёта', prepay_note: 'Заказ начнём готовить после подтверждения оплаты.',
      payblock_title: 'Оплата · {total}', pay_by_number: 'Переведите на любой из номеров:', pay_receiver: 'Получатель: {name}', copy: 'Скопировать', copied: 'Номер скопирован',
      pay_qr_text: 'Отсканируйте QR-код в приложении Kaspi и оплатите.',
      pay_remote_wait: 'Мы выставим счёт в {bank} на номер {phone}. Когда счёт будет отправлен, здесь появится уведомление.',
      pay_remote_sent: 'Счёт отправлен в приложение {bank} на номер {phone}. Оплатите его и отправьте чек.',
      receipt_btn: 'Отправить чек', receipt_sending: 'Отправляем чек…', receipt_sent: 'Чек отправлен — проверяем оплату.',
      receipt_error: 'Не удалось отправить чек. Попробуйте ещё раз (фото или PDF до 10 МБ).',
      i_paid: 'Я оплатил(а)', paid_claim_sent: 'Спасибо! Сообщили кафе — проверяем оплату.',
      f_comment: 'Комментарий', f_comment_ph: 'Например: без лука, нужна сдача', optional: 'необязательно',
      closed_note: 'Сейчас кафе закрыто ({hours}). Заказ примем и обработаем, как только откроемся.',
      confirm: 'Подтвердить · {total}', sending: 'Отправляем…',
      e_name: 'Напишите имя (минимум 2 буквы)', e_phone: 'Проверьте номер, например {example}', e_address: 'Укажите адрес подробнее',
      e_payment: 'Этот способ оплаты сейчас недоступен — выберите другой.', e_pay_phone: 'Проверьте номер для счёта, например {example}',
      e_unavailable: 'Некоторые блюда закончились — мы убрали их из корзины. Проверьте заказ.',
      e_min_order: 'Минимальный заказ — {min}', e_too_many: 'Слишком много заказов подряд. Попробуйте через несколько минут или позвоните нам.',
      e_network: 'Не удалось отправить заказ. Проверьте интернет и попробуйте ещё раз.',
      order_title: 'Ваш заказ', done_title: 'Заказ №{id} принят!',
      done_text: 'Мы получили ваш заказ. Статус обновляется здесь автоматически.',
      done_closed: 'Кафе сейчас закрыто — рассмотрим заказ, как только откроемся.',
      step_new: 'Отправлен в кафе', step_cooking: 'Готовится', step_ready: 'Готов', step_delivering: 'В пути', step_done: 'Выполнен', step_cancelled: 'Отменён', step_awaiting_payment: 'Ожидает оплаты',
      sd_new: 'Ждём подтверждения от кафе…', sd_cooking: 'Кафе приняло заказ и уже готовит 👨‍🍳',
      sd_awaiting_payment: 'Ждём оплату — после подтверждения начнём готовить.', sd_cooking_paid: 'Оплата подтверждена — уже готовим 👨‍🍳',
      sd_ready_pickup: 'Заказ готов — можно забирать!', sd_ready_delivery: 'Заказ готов и скоро будет передан курьеру.',
      sd_delivering: 'Курьер уже в пути 🚚', sd_done: 'Заказ выполнен. Приятного аппетита!',
      sd_cancelled: 'Заказ отменён. Если это ошибка — позвоните нам: {phone}',
      chip_status: '№{id} · {status}', new_order: 'Новый заказ', call_cafe: 'Позвонить в кафе',
      added: '«{name}» — в корзине',
    },
    kk: {
      lang_label: 'ҚАЗ',
      page_title: '{cafe} — мәзір және жеткізу',
      nav_menu: 'Мәзір', nav_how: 'Қалай тапсырыс беру', nav_contacts: 'Байланыс',
      open_until: 'Ашық · {close} дейін', open_always: 'Тәулік бойы ашық', closed_until: 'Жабық · ашылу уақыты {open}',
      hero_t1: 'Дәмді, тойымды әрі әрдайым', hero_t2: 'ыстық',
      hero_lead: 'Тапсырыс түскен бойда дайындаймыз. Есігіңізге жеткіземіз немесе алып кетуге дайындап қоямыз — тапсырысты сайттан беріңіз.',
      hero_cta_menu: 'Мәзірді көру', hero_cta_tg: 'Telegram арқылы тапсырыс',
      why_chip1: 'Тамақ әзірлеуге уақыт жоқ', why_chip2: 'Жеткізуді ұзақ күтесіз', why_chip3: 'Суып қалған тамақ әкелді', why_chip4: 'Не тапсырыс беруді білмейсіз',
      why_big: 'мұның бәріне {num} минутта тапсырыс беруге болады — қоңыраусыз',
      fan_title: 'Неге бізді таңдайды?',
      fan_fresh_t: 'Жаңа өнімдер', fan_fresh: 'Күн сайын сатып аламыз',
      fan_delivery_t: 'Жеткізу {price}', fan_delivery_free_t: 'Тегін жеткізу', fan_delivery: 'Есігіңізге ыстықтай жеткіземіз',
      fan_menu_t: '{n} тағам', fan_menu: 'мәзірімізде',
      fan_pickup_t: 'Өзіңіз алып кету', fan_pickup: 'Тегін — өзіңіз келіп алыңыз',
      fan_pay_t: 'Ыңғайлы төлем', fan_pay: '{pay}',
      how_title: 'Қалай тапсырыс беру керек', step_label: '{n}-қадам',
      s1_t: 'Тағамдарды таңдаңыз', s1_1: 'Мәзірді санаттар бойынша қараңыз', s1_2: 'Тағамды атауы бойынша іздеңіз', s1_3: 'Сайтты жапсаңыз да, себет сақталады', s1_4: 'Мәзір Telegram-ботымыздағымен бірдей',
      s2_t: 'Тапсырысты рәсімдеңіз', s2_1: 'Атыңыз бен телефоныңызды жазыңыз', s2_2: 'Жеткізу ({price}), алып кету не кафеде', s2_3: 'Төлем: {pay}', s2_4: 'Түсініктеме: пиязсыз, қайтарым керек…',
      s3_t: 'Кафе растайды', s3_1: 'Тапсырыс бірден кассаға түседі', s3_2: 'Расталған бойда дайындаймыз', s3_3: 'Кафе жабық па? Ашылған бойда өңдейміз', s3_4: 'Сұрағыңыз бар ма? Қоңырау шалыңыз: {phone}',
      s4_t: 'Тапсырысты алыңыз', s4_1: 'Күйі сайттың өзінде жаңарып отырады', s4_2: 'Дайындалуда → Дайын → Жолда', s4_3: 'Курьер есігіңізге жеткізеді', s4_4: 'Немесе өзіңіз алып кетіңіз: {address}',
      marquee_title: 'Мәзірімізде',
      menu_title: 'Мәзір', menu_sub: 'Тағамдарды таңдаңыз — бетті жапсаңыз да, себет сақталады.', dishes: 'тағам',
      search_ph: 'Тағам іздеу', nothing_found: 'Ештеңе табылмады. Басқа сөзбен іздеп көріңіз.',
      menu_error: 'Мәзірді жүктеу мүмкін болмады. Интернетті тексеріп, қайталап көріңіз.', retry: 'Қайталау',
      add: 'Қосу', less: 'Азайту', more: 'Көбейту',
      sets_title: 'Комбо-сеттер', sets_sub: 'Дайын жиынтықтар — өзіңізге де, достарыңызға да', plan_add: 'Себетке', plan_in_cart: 'Себетте · {n}',
      faq_title: 'Жиі қойылатын сұрақтар',
      q_delivery: 'Жеткізу қанша тұрады?', a_delivery: 'Жеткізу — {price}. Өзіңіз алып кету тегін: {address}.', a_delivery_free: 'Жеткізу тегін. Өзіңіз де алып кете аласыз: {address}.',
      q_pay: 'Қалай төлеуге болады?', a_pay: 'Төлем тәсілдері: {pay}. Алдын ала төлесеңіз (аударым не шот), тапсырыс төлем расталғаннан кейін дайындалады.', a_pay_cash: 'Тапсырысты алған кезде қолма-қол.',
      q_hours: 'Қашан жұмыс істейсіздер?', a_hours: 'Біз {hours} жұмыс істейміз. Кафе жабық кезде де тапсырыс қалдыруға болады — ашылған бойда өңдейміз.',
      q_track: 'Тапсырысым қайда екенін қалай білемін?', a_track: 'Рәсімдегеннен кейін күйі осы сайтта жаңарып отырады: «Дайындалуда», «Дайын», «Жолда». Тапсырыс нөмірі беттің жоғарғы жағында көрінеді.',
      q_min: 'Ең аз тапсырыс сомасы бар ма?', a_min: 'Иә, ең аз тапсырыс — {min}.',
      q_tg: 'Telegram арқылы тапсырыс беруге бола ма?', a_tg: 'Иә, @{bot} ботымызда дәл осы мәзір, себет және күй туралы хабарламалар бар.',
      q_change: 'Тапсырысты қалай өзгертуге не одан бас тартуға болады?', a_change: 'Бізге қоңырау шалыңыз: {phone} — бәрін түзетеміз.',
      contacts_title: 'Байланыс', c_address: 'Мекенжай', c_phone: 'Телефон', c_hours: 'Жұмыс уақыты', call: 'Қоңырау шалу',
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
      type_dinein: 'Кафеде', type_dinein_sub: 'үстел басында', f_arrival: 'Қашан келесіз?',
      arr_0: 'Осындамын', arr_15: '15 минуттан', arr_30: '30 минуттан', arr_60: '1 сағаттан',
      f_table: 'Үстел нөмірі', f_table_ph: 'мысалы, 5', arrival_note: 'Келуіңізге дайындап қоямыз — отырып, ыстықтай жейсіз.',
      table_chip: '№{n} үстел', table_banner: '№{n} үстел басындасыз. Тағам таңдаңыз — тапсырысты өзіңізге әкелеміз.',
      table_note: 'Тапсырысты №{n} үстелге әкелеміз.', e_table: 'Үстел нөмірін тексеріңіз (қысқа, мысалы 5)', e_arrival: 'Қашан келетініңізді таңдаңыз',
      sd_ready_dinein: 'Тапсырыс дайын — үстелге әкелеміз 🍽',
      f_payment: 'Төлем', pay_short_cash: 'қолма-қол', pay_short_transfer: 'аударым', pay_short_remote: 'қашықтан төлеу', pay_short_qr: 'Kaspi QR',
      pay_kind_transfer: 'Kaspi / Halyk нөміріне, сосын чек', pay_kind_qr: 'QR-код арқылы төлем', pay_kind_remote: 'шот нөміріңізге келеді', pay_kind_cash: 'курьерге не кассада',
      f_remote_bank: 'Шотты қай банк арқылы жіберейік?', e_bank: 'Банкті таңдаңыз', f_pay_phone: '{bank} шоты үшін нөмір', prepay_note: 'Тапсырыс төлем расталғаннан кейін дайындалады.',
      payblock_title: 'Төлем · {total}', pay_by_number: 'Кез келген нөмірге аударыңыз:', pay_receiver: 'Алушы: {name}', copy: 'Көшіру', copied: 'Нөмір көшірілді',
      pay_qr_text: 'Kaspi қосымшасында QR-кодты сканерлеп, төлеңіз.',
      pay_remote_wait: 'Шотты {bank} — {phone} нөміріне жібереміз. Шот жіберілгенде, осында хабарлама шығады.',
      pay_remote_sent: 'Шот {bank} қосымшасына {phone} нөміріне жіберілді. Оны төлеп, чекті жіберіңіз.',
      receipt_btn: 'Чекті жіберу', receipt_sending: 'Чек жіберілуде…', receipt_sent: 'Чек жіберілді — төлемді тексеріп жатырмыз.',
      receipt_error: 'Чекті жіберу мүмкін болмады. Қайталап көріңіз (сурет не PDF, 10 МБ-қа дейін).',
      i_paid: 'Төледім', paid_claim_sent: 'Рахмет! Кафеге хабарладық — төлемді тексеріп жатырмыз.',
      f_comment: 'Түсініктеме', f_comment_ph: 'Мысалы: пиязсыз, қайтарым керек', optional: 'міндетті емес',
      closed_note: 'Қазір кафе жабық ({hours}). Тапсырысты қабылдаймыз, ашылған бойда өңдейміз.',
      confirm: 'Растау · {total}', sending: 'Жіберілуде…',
      e_name: 'Атыңызды жазыңыз (кемінде 2 әріп)', e_phone: 'Нөмірді тексеріңіз, мысалы {example}', e_address: 'Мекенжайды толығырақ жазыңыз',
      e_payment: 'Бұл төлем тәсілі қазір қолжетімсіз — басқасын таңдаңыз.', e_pay_phone: 'Шот нөмірін тексеріңіз, мысалы {example}',
      e_unavailable: 'Кейбір тағамдар таусылды — оларды себеттен алып тастадық. Тапсырысты тексеріңіз.',
      e_min_order: 'Ең аз тапсырыс — {min}', e_too_many: 'Тым көп тапсырыс берілді. Бірнеше минуттан кейін қайталаңыз немесе бізге қоңырау шалыңыз.',
      e_network: 'Тапсырысты жіберу мүмкін болмады. Интернетті тексеріп, қайталап көріңіз.',
      order_title: 'Сіздің тапсырысыңыз', done_title: 'Тапсырыс №{id} қабылданды!',
      done_text: 'Тапсырысыңызды алдық. Күйі осы жерде өздігінен жаңарып отырады.',
      done_closed: 'Кафе қазір жабық — ашылған бойда тапсырысты қараймыз.',
      step_new: 'Кафеге жіберілді', step_cooking: 'Дайындалуда', step_ready: 'Дайын', step_delivering: 'Жолда', step_done: 'Орындалды', step_cancelled: 'Бас тартылды', step_awaiting_payment: 'Төлем күтілуде',
      sd_new: 'Кафенің растауын күтудеміз…', sd_cooking: 'Кафе тапсырысты қабылдап, дайындап жатыр 👨‍🍳',
      sd_awaiting_payment: 'Төлемді күтудеміз — расталған соң дайындаймыз.', sd_cooking_paid: 'Төлем расталды — дайындап жатырмыз 👨‍🍳',
      sd_ready_pickup: 'Тапсырыс дайын — алып кетуге болады!', sd_ready_delivery: 'Тапсырыс дайын, жақында курьерге беріледі.',
      sd_delivering: 'Курьер жолда 🚚', sd_done: 'Тапсырыс орындалды. Ас болсын!',
      sd_cancelled: 'Тапсырыстан бас тартылды. Қате болса — бізге қоңырау шалыңыз: {phone}',
      chip_status: '№{id} · {status}', new_order: 'Жаңа тапсырыс', call_cafe: 'Кафеге қоңырау шалу',
      added: '«{name}» — себетте',
    },
    uz: {
      lang_label: "O'Z",
      page_title: '{cafe} — menyu va yetkazib berish',
      nav_menu: 'Menyu', nav_how: 'Qanday buyurtma beriladi', nav_contacts: 'Aloqa',
      open_until: 'Ochiq · {close} gacha', open_always: '24 soat ochiq', closed_until: 'Yopiq · soat {open} da ochiladi',
      hero_t1: "Mazali, to'yimli va doim", hero_t2: 'issiq',
      hero_lead: "Buyurtma kelishi bilan tayyorlaymiz. Eshigingizgacha yetkazamiz yoki olib ketishga tayyorlab qo'yamiz — saytning o'zida buyurtma bering.",
      hero_cta_menu: "Menyuni ko'rish", hero_cta_tg: 'Telegram orqali buyurtma',
      why_chip1: "Ovqat qilishga vaqt yo'q", why_chip2: 'Yetkazishni uzoq kutasiz', why_chip3: 'Sovib qolgan ovqat keldi', why_chip4: 'Nima buyurtma qilishni bilmaysiz',
      why_big: "va bularning barchasini {num} daqiqada buyurtma qilish mumkin — qo'ng'iroqsiz",
      fan_title: 'Nega bizni tanlashadi?',
      fan_fresh_t: 'Yangi mahsulotlar', fan_fresh: 'Har kuni xarid qilamiz',
      fan_delivery_t: 'Yetkazish {price}', fan_delivery_free_t: 'Bepul yetkazish', fan_delivery: 'Eshigingizgacha issiq holda',
      fan_menu_t: '{n} ta taom', fan_menu: 'menyumizda',
      fan_pickup_t: 'Olib ketish', fan_pickup: "O'zingiz olib keting — bepul",
      fan_pay_t: "Qulay to'lov", fan_pay: '{pay}',
      how_title: 'Qanday buyurtma beriladi', step_label: '{n}-qadam',
      s1_t: 'Taomlarni tanlang', s1_1: "Menyuni toifalar bo'yicha ko'ring", s1_2: "Taomni nomi bo'yicha qidiring", s1_3: 'Saytni yopsangiz ham savat saqlanadi', s1_4: 'Menyu Telegram botimizdagi bilan bir xil',
      s2_t: 'Buyurtmani rasmiylashtiring', s2_1: 'Ismingiz va telefoningizni yozing', s2_2: "Yetkazish ({price}), olib ketish yoki kafeda", s2_3: "To'lov: {pay}", s2_4: 'Izoh: piyozsiz, qaytim kerak…',
      s3_t: 'Kafe tasdiqlaydi', s3_1: 'Buyurtma darhol kassaga tushadi', s3_2: 'Tasdiqlangach darhol tayyorlaymiz', s3_3: "Kafe yopiqmi? Ochilishimiz bilan ko'rib chiqamiz", s3_4: "Savol bormi? Qo'ng'iroq qiling: {phone}",
      s4_t: 'Buyurtmani oling', s4_1: "Holati saytning o'zida yangilanadi", s4_2: "Tayyorlanmoqda → Tayyor → Yo'lda", s4_3: 'Kuryer eshigingizgacha olib keladi', s4_4: "Yoki o'zingiz olib keting: {address}",
      marquee_title: 'Menyumizda',
      menu_title: 'Menyu', menu_sub: 'Taomlarni tanlang — sahifani yopsangiz ham savat saqlanib qoladi.', dishes: 'taom',
      search_ph: 'Taom qidirish', nothing_found: "Hech narsa topilmadi. Boshqa so'z bilan qidirib ko'ring.",
      menu_error: "Menyuni yuklab bo'lmadi. Internetni tekshirib, qayta urinib ko'ring.", retry: 'Qayta urinish',
      add: "Qo'shish", less: 'Kamaytirish', more: "Ko'paytirish",
      sets_title: 'Kombo-setlar', sets_sub: "Tayyor to'plamlar — o'zingiz va do'stlaringiz uchun", plan_add: 'Savatga', plan_in_cart: 'Savatda · {n}',
      faq_title: "Ko'p beriladigan savollar",
      q_delivery: 'Yetkazib berish qancha turadi?', a_delivery: 'Yetkazish — {price}. Olib ketish bepul: {address}.', a_delivery_free: "Yetkazish bepul. O'zingiz ham olib ketishingiz mumkin: {address}.",
      q_pay: "Qanday to'lash mumkin?", a_pay: "To'lov usullari: {pay}. Oldindan to'lasangiz (o'tkazma yoki hisob), buyurtma to'lov tasdiqlangach tayyorlanadi.", a_pay_cash: 'Buyurtmani qabul qilganda naqd pul bilan.',
      q_hours: 'Qachon ishlaysizlar?', a_hours: "Biz {hours} ishlaymiz. Kafe yopiq paytda ham buyurtma qoldirish mumkin — ochilishimiz bilan ko'rib chiqamiz.",
      q_track: 'Buyurtmam qayerdaligini qanday bilaman?', a_track: "Rasmiylashtirgandan so'ng holati shu saytda yangilanib turadi: «Tayyorlanmoqda», «Tayyor», «Yo'lda». Buyurtma raqami sahifaning tepasida ko'rinadi.",
      q_min: 'Minimal buyurtma summasi bormi?', a_min: 'Ha, minimal buyurtma — {min}.',
      q_tg: "Telegram orqali buyurtma bersa bo'ladimi?", a_tg: 'Ha, @{bot} botimizda xuddi shu menyu, savat va holat haqida xabarlar bor.',
      q_change: "Buyurtmani qanday o'zgartirish yoki bekor qilish mumkin?", a_change: "Bizga qo'ng'iroq qiling: {phone} — hammasini to'g'irlaymiz.",
      contacts_title: 'Aloqa', c_address: 'Manzil', c_phone: 'Telefon', c_hours: 'Ish vaqti', call: "Qo'ng'iroq qilish",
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
      type_dinein: 'Kafeda', type_dinein_sub: 'stolda', f_arrival: 'Qachon kelasiz?',
      arr_0: 'Shu yerdaman', arr_15: '15 daqiqada', arr_30: '30 daqiqada', arr_60: '1 soatda',
      f_table: 'Stol raqami', f_table_ph: 'masalan, 5', arrival_note: "Kelishingizga tayyorlab qo'yamiz — o'tirib, issiq holda yeysiz.",
      table_chip: '{n}-stol', table_banner: "Siz {n}-stoldasiz. Taomlarni tanlang — buyurtmani o'zingizga olib kelamiz.",
      table_note: 'Buyurtmani {n}-stolga olib kelamiz.', e_table: 'Stol raqamini tekshiring (qisqa, masalan 5)', e_arrival: 'Qachon kelishingizni tanlang',
      sd_ready_dinein: 'Buyurtma tayyor — stolga olib boramiz 🍽',
      f_payment: "To'lov", pay_short_cash: 'naqd', pay_short_transfer: 'perevod', pay_short_remote: 'udalyonka', pay_short_qr: 'Kaspi QR',
      pay_kind_transfer: "Kaspi / Halyk raqamiga, keyin chek", pay_kind_qr: "QR-kod orqali to'lov", pay_kind_remote: 'hisob raqamingizga keladi', pay_kind_cash: 'kuryerga yoki kassada',
      f_remote_bank: 'Hisobni qaysi bank orqali yuboraylik?', e_bank: 'Bankni tanlang', f_pay_phone: '{bank} hisobi uchun raqam', prepay_note: "Buyurtma to'lov tasdiqlangandan keyin tayyorlanadi.",
      payblock_title: "To'lov · {total}", pay_by_number: "Istalgan raqamga o'tkazing:", pay_receiver: 'Qabul qiluvchi: {name}', copy: 'Nusxalash', copied: 'Raqam nusxalandi',
      pay_qr_text: "Kaspi ilovasida QR-kodni skanerlang va to'lang.",
      pay_remote_wait: 'Hisobni {bank} — {phone} raqamiga yuboramiz. Hisob yuborilganda shu yerda xabar chiqadi.',
      pay_remote_sent: "Hisob {bank} ilovasiga {phone} raqamiga yuborildi. Uni to'lang va chekni yuboring.",
      receipt_btn: 'Chekni yuborish', receipt_sending: 'Chek yuborilmoqda…', receipt_sent: "Chek yuborildi — to'lovni tekshiryapmiz.",
      receipt_error: "Chekni yuborib bo'lmadi. Qayta urinib ko'ring (rasm yoki PDF, 10 MB gacha).",
      i_paid: "To'ladim", paid_claim_sent: "Rahmat! Kafega xabar berdik — to'lovni tekshiryapmiz.",
      f_comment: 'Izoh', f_comment_ph: 'Masalan: piyozsiz, qaytim kerak', optional: 'ixtiyoriy',
      closed_note: "Hozir kafe yopiq ({hours}). Buyurtmani qabul qilamiz va ochilishimiz bilan ko'rib chiqamiz.",
      confirm: 'Tasdiqlash · {total}', sending: 'Yuborilmoqda…',
      e_name: 'Ismingizni yozing (kamida 2 harf)', e_phone: 'Raqamni tekshiring, masalan {example}', e_address: 'Manzilni batafsilroq yozing',
      e_payment: "Bu to'lov usuli hozir mavjud emas — boshqasini tanlang.", e_pay_phone: 'Hisob raqamini tekshiring, masalan {example}',
      e_unavailable: 'Ba’zi taomlar tugadi — ularni savatdan olib tashladik. Buyurtmani tekshiring.',
      e_min_order: 'Minimal buyurtma — {min}', e_too_many: "Juda ko'p buyurtma berildi. Bir necha daqiqadan keyin urinib ko'ring yoki bizga qo'ng'iroq qiling.",
      e_network: "Buyurtmani yuborib bo'lmadi. Internetni tekshirib, qayta urinib ko'ring.",
      order_title: 'Buyurtmangiz', done_title: 'Buyurtma №{id} qabul qilindi!',
      done_text: "Buyurtmangizni oldik. Holati shu yerda o'zi yangilanib turadi.",
      done_closed: "Kafe hozir yopiq — ochilishimiz bilan buyurtmani ko'rib chiqamiz.",
      step_new: 'Kafega yuborildi', step_cooking: 'Tayyorlanmoqda', step_ready: 'Tayyor', step_delivering: "Yo'lda", step_done: 'Yakunlandi', step_cancelled: 'Bekor qilindi', step_awaiting_payment: "To'lov kutilmoqda",
      sd_new: 'Kafe tasdiqlashini kutyapmiz…', sd_cooking: 'Kafe buyurtmani qabul qildi va tayyorlayapti 👨‍🍳',
      sd_awaiting_payment: "To'lovni kutyapmiz — tasdiqlangach tayyorlaymiz.", sd_cooking_paid: "To'lov tasdiqlandi — tayyorlayapmiz 👨‍🍳",
      sd_ready_pickup: 'Buyurtma tayyor — olib ketishingiz mumkin!', sd_ready_delivery: 'Buyurtma tayyor, tez orada kuryerga beriladi.',
      sd_delivering: "Kuryer yo'lda 🚚", sd_done: 'Buyurtma yakunlandi. Yoqimli ishtaha!',
      sd_cancelled: "Buyurtma bekor qilindi. Xato bo'lsa — bizga qo'ng'iroq qiling: {phone}",
      chip_status: '№{id} · {status}', new_order: 'Yangi buyurtma', call_cafe: "Kafega qo'ng'iroq qilish",
      added: '«{name}» — savatda',
    },
  };

  const svg = (paths) => `<svg viewBox="0 0 24 24" aria-hidden="true">${paths}</svg>`;
  const ICONS = {
    plus: svg('<path d="M12 5v14M5 12h14"/>'),
    minus: svg('<path d="M5 12h14"/>'),
    cart: svg('<circle cx="9.5" cy="19.5" r="1.5"/><circle cx="17.5" cy="19.5" r="1.5"/><path d="M2.5 3.5h2.4l2.3 11a1.5 1.5 0 0 0 1.5 1.2h8.6a1.5 1.5 0 0 0 1.5-1.1L20.6 7.5H5.7"/>'),
    check: svg('<path d="m5 12.5 4.5 4.5L19 7.5"/>'),
    x: svg('<path d="M6 6l12 12M18 6 6 18"/>'),
    moon: svg('<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z"/>'),
    alert: svg('<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5v.01"/>'),
    pin: svg('<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11Z"/><circle cx="12" cy="10" r="2.5"/>'),
    grid: svg('<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>'),
    search: svg('<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>'),
    send: svg('<path d="M21 4 3 11l6 2 2 6 3-4 5 4 2-15Z"/><path d="m9 13 8-6"/>'),
    user: svg('<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'),
    truck: svg('<path d="M3 7h11v9H3z"/><path d="M14 10h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>'),
    card: svg('<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18M7 15h4"/>'),
    chat: svg('<path d="M4 5h16v11H9l-5 4V5Z"/>'),
    bell: svg('<path d="M6 16v-5a6 6 0 0 1 12 0v5l2 2H4l2-2Z"/><path d="M10 20a2 2 0 0 0 4 0"/>'),
    flame: svg('<path d="M12 21c-4 0-7-3-7-7 0-4 3-6 4-10 2 2 3 4 3 6 1-1 2-2 2-4 2 2 5 5 5 8 0 4-3 7-7 7Z"/>'),
    phone: svg('<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2Z"/>'),
    refresh: svg('<path d="M20 11a8 8 0 1 0-2.3 5.7"/><path d="M20 4v7h-7"/>'),
    route: svg('<circle cx="6" cy="19" r="2"/><circle cx="18" cy="5" r="2"/><path d="M8 19h8a3 3 0 0 0 0-6H8a3 3 0 0 1 0-6h8"/>'),
    leaf: svg('<path d="M12 21c-4-2-7-6-7-11 4 0 7 2 7 2s3-2 7-2c0 5-3 9-7 11Z"/><path d="M12 12v9"/>'),
    bag: svg('<path d="M5 8h14l-1 12H6L5 8Z"/><path d="M9 8a3 3 0 0 1 6 0"/>'),
    chair: svg('<path d="M7 3v9h10V3"/><path d="M5 12h14v3H5z"/><path d="M7 15v6M17 15v6"/>'),
    copy: svg('<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>'),
    clip: svg('<path d="m20 11-8.5 8.5a5 5 0 0 1-7-7L13 4a3.5 3.5 0 0 1 5 5l-8.5 8.5a2 2 0 0 1-3-3L14 7"/>'),
  };

  const STEP_ICONS = [
    ['grid', 'search', 'cart', 'send'],
    ['user', 'truck', 'card', 'chat'],
    ['bell', 'flame', 'moon', 'phone'],
    ['refresh', 'route', 'truck', 'pin'],
  ];
  const FINISHED = ['done', 'cancelled'];
  const POLL_MS = 12000;
  const ORDER_TTL_MS = 12 * 60 * 60 * 1000; // 12 soatdan keyin eski buyurtma sahifadan olib tashlanadi
  const TABLE_TTL_MS = 4 * 60 * 60 * 1000; // stol QR'i 4 soat eslab qolinadi (sahifa yangilansa ham)
  const TABLE_RE = /^[0-9A-Za-zА-Яа-яЁёӘәҒғҚқҢңӨөҰұҮүҺһІі-]{1,8}$/;
  const SET_CATEGORY = /(^|[\s«"'])(сет|set|комбо|combo|kombo)/iu;
  const REDUCED_MOTION = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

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

  const S = {
    data: null,
    lang: null,
    products: new Map(), // id -> {..., category}
    cart: sanitizeCart(store.get('cafe.cart', {})),
    order: store.get('cafe.order', null), // {id, key, ...holat}
    form: Object.assign(
      { name: '', phone: '', address: '', delivery_type: 'delivery', arrive_in: null, table: '', payment: '', remote_bank: '', payment_phone: '', comment: '' },
      store.get('cafe.form', {}),
    ),
    view: 'cart',
    step: 0,
    query: '',
    sending: false,
    errors: {},
    formError: '',
    pollTimer: null,
    receiptState: '', // '' | 'sending' | 'error'
    table: null, // stoldagi QR orqali kirilgan bo'lsa — stol raqami
  };

  // Stoldagi QR: sayt "?table=5" bilan ochiladi — buyurtma shu stolga, kafeda yeyish uchun
  function initTable() {
    let fromUrl = null;
    try {
      const params = new URLSearchParams(window.location.search);
      fromUrl = (params.get('table') || params.get('stol') || '').trim();
    } catch (_) { /* eski brauzer */ }
    if (fromUrl && TABLE_RE.test(fromUrl)) {
      store.set('cafe.table', { n: fromUrl, at: Date.now() });
      return { n: fromUrl, fresh: true };
    }
    const saved = store.get('cafe.table', null);
    if (saved && TABLE_RE.test(String(saved.n)) && Date.now() - (saved.at || 0) < TABLE_TTL_MS) return { n: String(saved.n), fresh: false };
    store.set('cafe.table', null);
    return null;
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
    const { cafe } = S.data;
    return cafe.open_time ? t('hours_daily', { open: cafe.open_time, close: cafe.close_time }) : t('hours_always');
  }

  function statusText() {
    const { cafe } = S.data;
    if (!cafe.open_time) return t('open_always');
    return cafe.open_now ? t('open_until', { close: cafe.close_time }) : t('closed_until', { open: cafe.open_time });
  }

  function deliveryPrice() {
    return S.data.delivery_price ? money(S.data.delivery_price) : t('free');
  }

  // To'lov usullarining qisqa nomlari: "Kaspi · Halyk · наличные"
  function payShort() {
    const names = S.data.payments.map((m) => t(`pay_short_${m.kind}`));
    return [...new Set(names)].join(' · ');
  }

  function infoVars() {
    const { cafe } = S.data;
    return { price: deliveryPrice(), phone: cafe.phone, address: cafe.address, hours: hoursText(), min: money(S.data.min_order), bot: cafe.bot_username, pay: payShort() };
  }

  function remoteBankTitle(pay) {
    const bank = (pay.banks || []).find((b) => b.id === S.form.remote_bank);
    return bank ? pick(bank.titles) : 'Kaspi / Halyk';
  }

  function selectedPayment() {
    const methods = S.data.payments;
    return methods.find((m) => m.id === S.form.payment) || methods[0] || null;
  }

  function dishCount() {
    return S.data.categories.reduce((sum, c) => sum + c.products.length, 0);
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

  const telHref = (phone) => `tel:${String(phone).replace(/[^\d+]/g, '')}`;

  let toastTimer = null;
  function toast(message) {
    const el = $('#toast');
    el.textContent = message;
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.hidden = true; }, 2600);
  }

  // Aylantirganda paydo bo'ladigan bloklar
  let revealObserver = null;
  function observeReveals() {
    const pending = $$('.reveal:not(.in)');
    if (REDUCED_MOTION || !('IntersectionObserver' in window)) {
      pending.forEach((el) => el.classList.add('in'));
      return;
    }
    if (!revealObserver) {
      revealObserver = new IntersectionObserver((entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add('in');
            revealObserver.unobserve(entry.target);
          }
        });
      }, { rootMargin: '0px 0px -8% 0px' });
    }
    pending.forEach((el) => revealObserver.observe(el));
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
    $$('[data-i18n-placeholder]').forEach((el) => { el.placeholder = t(el.dataset.i18nPlaceholder); });
    $$('[data-i18n-aria]').forEach((el) => { el.setAttribute('aria-label', t(el.dataset.i18nAria)); });
    if (!S.initialTitle) S.initialTitle = document.title; // server yozgan sarlavha (shahar bilan)
    if (S.data) document.title = S.lang === S.data.default_lang ? S.initialTitle : t('page_title', { cafe: S.data.cafe.name });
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
    $('#statusText').textContent = statusText();

    // Karta burchagidagi yugurib turuvchi lenta: kafe nomi va toifalar
    const words = [cafe.name, ...S.data.categories.slice(0, 3).map((c) => pick(c.names))];
    const piece = words.map((w) => `<span>${esc(w)} ·</span>`).join('');
    $('#tapeTrack').innerHTML = piece.repeat(4);

    const tg = telegramUrl();
    $('#heroTelegram').hidden = !tg;
    if (tg) $('#heroTelegram').href = tg;
    $('#heroSocials').innerHTML = [
      tg ? `<a href="${esc(tg)}" target="_blank" rel="noopener" aria-label="Telegram">${ICONS.send}</a>` : '',
      `<a href="${esc(telHref(cafe.phone))}" aria-label="${esc(t('call'))}">${ICONS.phone}</a>`,
    ].join('');
  }

  // ---------------------------------------------------------------- qora varaq
  function renderWhy() {
    const chips = [['why_chip1', '-4deg', '-56px'], ['why_chip2', '3deg', '64px'], ['why_chip3', '-2deg', '-34px'], ['why_chip4', '4deg', '48px']];
    $('#whyChips').innerHTML = chips
      .map(([key, r, x], i) => `<li class="reveal" style="--r:${r};--x:${x};--d:${i * 0.12}s">${esc(t(key))} <span class="no" aria-hidden="true">✕</span></li>`)
      .join('');
    $('#whyItems').innerHTML = S.data.categories.slice(0, 4)
      .map((c, i) => `<li class="reveal" style="--d:${0.1 + i * 0.08}s"><span aria-hidden="true">${esc(c.emoji || '🍽')}</span><span>${esc(pick(c.names))}</span></li>`)
      .join('');
    const [before, after] = t('why_big').split('{num}');
    $('#whyBig').innerHTML = `${esc(before)}<span class="num">1</span>${esc(after || '')}`;
  }

  // ---------------------------------------------------------------- yelpig'ich kartalar
  function renderFan() {
    const free = !S.data.delivery_price;
    const cards = [
      ['leaf', t('fan_fresh_t'), t('fan_fresh')],
      ['truck', free ? t('fan_delivery_free_t') : t('fan_delivery_t', { price: money(S.data.delivery_price) }), t('fan_delivery')],
      ['grid', t('fan_menu_t', { n: dishCount() }), t('fan_menu')],
      ['bag', t('fan_pickup_t'), t('fan_pickup')],
      ['card', t('fan_pay_t'), t('fan_pay', { pay: payShort() })],
    ];
    $('#fan').innerHTML = cards
      .map(([icon, title, text], i) => `<div class="fan-card reveal" style="--d:${Math.abs(2 - i) * 0.1}s">
        <span class="fan-card__icon">${ICONS[icon]}</span><h3>${esc(title)}</h3><p>${esc(text)}</p></div>`)
      .join('');
  }

  // ---------------------------------------------------------------- bosqichlar
  function renderSteps() {
    $('#steps').innerHTML = [1, 2, 3, 4]
      .map((n, i) => `<li class="${i === S.step ? 'is-active' : ''}">
        <button type="button" data-step="${i}" aria-pressed="${i === S.step}">
          <span class="steps__num">${n}</span>
          <span class="steps__label">${esc(t('step_label', { n }))}</span>
          <span class="steps__title">${esc(t(`s${n}_t`))}</span>
        </button></li>`)
      .join('');
    const vars = infoVars();
    $('#stepsCard').innerHTML = [1, 2, 3, 4]
      .map((k, i) => `<div class="steps-card__item"><span class="steps-card__icon">${ICONS[STEP_ICONS[S.step][i]]}</span><span>${esc(t(`s${S.step + 1}_${k}`, vars))}</span></div>`)
      .join('');
  }

  function renderMarquee() {
    const chips = S.data.categories
      .map((c) => `<span class="marquee__chip"><i>${esc(c.emoji || '🍽')}</i>${esc(pick(c.names))}</span>`)
      .join('');
    $('#marquee').innerHTML = chips + chips; // ikki marta — uzluksiz aylanishi uchun
  }

  // ---------------------------------------------------------------- menyu
  function matches(product) {
    if (!S.query) return true;
    const haystack = [...Object.values(product.names), ...Object.values(product.descriptions)].join(' ').toLowerCase();
    return haystack.includes(S.query);
  }

  // kind: "card" (rasmli karta), "compact" (ixcham ro'yxat), "plan" (kombo-set kartasi)
  function actionHtml(product, kind) {
    const qty = S.cart[product.id] || 0;
    const name = esc(pick(product.names));
    if (kind === 'plan') {
      if (!qty) return `<button class="btn btn--fire btn--block" type="button" data-add="${product.id}">${ICONS.plus}<span>${esc(t('plan_add'))}</span></button>`;
      return `<div class="stepper">
        <button type="button" data-dec="${product.id}" aria-label="${esc(t('less'))}: ${name}">${ICONS.minus}</button>
        <output aria-live="polite">${esc(t('plan_in_cart', { n: qty }))}</output>
        <button type="button" data-inc="${product.id}" aria-label="${esc(t('more'))}: ${name}">${ICONS.plus}</button>
      </div>`;
    }
    if (!qty) return `<button class="add" type="button" data-add="${product.id}" aria-label="${esc(t('add'))}: ${name}">${ICONS.plus}</button>`;
    return `<div class="stepper${kind === 'compact' ? ' stepper--sm' : ''}">
      <button type="button" data-dec="${product.id}" aria-label="${esc(t('less'))}: ${name}">${ICONS.minus}</button>
      <output aria-live="polite">${qty}</output>
      <button type="button" data-inc="${product.id}" aria-label="${esc(t('more'))}: ${name}">${ICONS.plus}</button>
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
          <div class="dish__foot"><span class="dish__price">${money(product.price)}</span><span class="dish__action" data-kind="card">${actionHtml(product, 'card')}</span></div>
        </div>
      </article>`;
    }
    const badge = product.photo
      ? `<span class="dish__badge"><img src="${esc(product.photo)}" alt="" loading="lazy" decoding="async"></span>`
      : `<span class="dish__badge ${tint}" aria-hidden="true">${esc(category.emoji || '🍽')}</span>`;
    return `<article class="dish dish--compact" data-dish="${product.id}">
      ${badge}
      <div class="dish__body"><h4 class="dish__name">${name}</h4>${descHtml}</div>
      <div class="dish__side"><span class="dish__price">${money(product.price)}</span><span class="dish__action" data-kind="compact">${actionHtml(product, 'compact')}</span></div>
    </article>`;
  }

  function renderMenu() {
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
    $('#menuBody').innerHTML = sections.length ? sections.join('') : `<p class="empty-search">${esc(t('nothing_found'))}</p>`;
    const count = $('#menuCount');
    count.hidden = false;
    count.textContent = `+${dishCount()}`;
    count.setAttribute('aria-label', `${dishCount()} ${t('dishes')}`);
    renderCats();
    observeSections();
  }

  function renderCats() {
    const visible = S.data.categories.filter((c) => c.products.some(matches));
    $('#catsTrack').innerHTML = visible
      .map((c) => `<button type="button" data-goto="${c.id}"><i aria-hidden="true">${esc(c.emoji || '🍽')}</i>${esc(pick(c.names))}</button>`)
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
    if (!product) return;
    $$(`[data-dish="${id}"] .dish__action`).forEach((slot) => { slot.innerHTML = actionHtml(product, slot.dataset.kind); });
  }

  function refreshAllDishes() {
    S.products.forEach((_, id) => updateDish(id));
  }

  // ---------------------------------------------------------------- kombo-setlar
  function setProducts() {
    const category = S.data.categories.find((c) => Object.values(c.names).some((name) => SET_CATEGORY.test(name)));
    if (!category) return [];
    const products = category.products.filter((p) => pick(p.descriptions));
    if (products.length < 2) return [];
    if (products.length <= 3) return products;
    // Eng arzon, o'rtacha va eng qimmat setlar
    const sorted = [...products].sort((a, b) => a.price - b.price);
    return [sorted[0], sorted[Math.floor(sorted.length / 2)], sorted[sorted.length - 1]];
  }

  function renderSets() {
    const plans = setProducts();
    $('#sets').hidden = !plans.length;
    if (!plans.length) return;
    const top = plans.reduce((a, b) => (b.price > a.price ? b : a));
    $('#plans').innerHTML = plans.map((product, i) => {
      const items = pick(product.descriptions).split(/;\s|,\s/).map((s) => s.trim()).filter(Boolean)
        .map((s) => s.charAt(0).toUpperCase() + s.slice(1));
      return `<article class="plan reveal${product === top ? ' plan--top' : ''}" style="--d:${i * 0.1}s" data-dish="${product.id}">
        <h3 class="plan__name">${esc(pick(product.names))}</h3>
        <div class="plan__price">${money(product.price)}</div>
        <ul class="plan__list">${items.map((item) => `<li>${ICONS.check}<span>${esc(item)}</span></li>`).join('')}</ul>
        <div class="plan__foot"><div class="dish__action" data-kind="plan">${actionHtml(product, 'plan')}</div></div>
      </article>`;
    }).join('');
  }

  // ---------------------------------------------------------------- savollar
  function renderFaq() {
    const vars = infoVars();
    const items = [
      ['q_delivery', S.data.delivery_price ? 'a_delivery' : 'a_delivery_free'],
      ['q_pay', S.data.payments.every((m) => m.kind === 'cash') ? 'a_pay_cash' : 'a_pay'],
      ['q_hours', 'a_hours'],
      ['q_track', 'a_track'],
      S.data.min_order ? ['q_min', 'a_min'] : null,
      vars.bot ? ['q_tg', 'a_tg'] : null,
      ['q_change', 'a_change'],
    ].filter(Boolean);
    $('#faqList').innerHTML = items
      .map(([q, a], i) => `<details class="reveal" style="--d:${i * 0.06}s"><summary>${esc(t(q))}<i aria-hidden="true">+</i></summary><p>${esc(t(a, vars))}</p></details>`)
      .join('');
  }

  // ---------------------------------------------------------------- aloqa va pastki qism
  function renderInfo() {
    const { cafe } = S.data;
    $('#cAddress').textContent = cafe.address;
    $('#cPhone').textContent = cafe.phone;
    $('#cPhone').href = telHref(cafe.phone);
    $('#cCall').href = telHref(cafe.phone);
    $('#cHours').textContent = hoursText();
    $('#cStatus').classList.toggle('is-closed', !cafe.open_now);
    $('#cStatusText').textContent = statusText();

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
    if (tg) $('#tgLink').href = tg;

    $('#footerNote').textContent = `© ${new Date().getFullYear()} · ${S.data.categories.slice(0, 3).map((c) => pick(c.names)).join(' · ')}`;
    $('#footerPills').innerHTML = [
      tg ? `<a href="${esc(tg)}" target="_blank" rel="noopener">${ICONS.send}@${esc(cafe.bot_username)}</a>` : '',
      `<a href="${esc(telHref(cafe.phone))}">${ICONS.phone}${esc(cafe.phone)}</a>`,
    ].join('');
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
  let renderedView = null;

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
        <span class="cart-empty__icon">${ICONS.cart}</span>
        <h3>${esc(t('cart_empty_t'))}</h3><p>${esc(t('cart_empty'))}</p>
        <a class="btn btn--fire" href="#menu" data-close>${esc(t('to_menu'))}</a>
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
      <button class="btn btn--fire btn--block" type="button" data-checkout ${short ? 'disabled' : ''}>${esc(t('checkout'))}</button>`;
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
    if (S.table) f.delivery_type = 'dinein'; // stoldagi QR orqali — faqat kafeda yeyish
    if (!['delivery', 'pickup', 'dinein'].includes(f.delivery_type)) f.delivery_type = 'delivery';
    const isDelivery = f.delivery_type === 'delivery';
    const isDineIn = f.delivery_type === 'dinein';
    const deliveryNote = S.data.delivery_price ? `+${money(S.data.delivery_price)}` : t('free');
    const arrivals = [0, 15, 30, 60];
    const pay = selectedPayment();
    if (pay) f.payment = pay.id; // admin o'chirgan usul tanlangan bo'lsa — birinchisiga o'tamiz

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
        ${S.table ? `<div class="note note--table">${ICONS.chair}<span>${esc(t('table_note', { n: S.table }))}</span></div>` : `
        <fieldset class="field fieldset">
          <legend class="field__label">${esc(t('f_type'))}</legend>
          <div class="segmented segmented--3">
            <label><input type="radio" name="delivery_type" value="delivery" ${isDelivery ? 'checked' : ''}><span>${esc(t('type_delivery'))}<small>${esc(deliveryNote)}</small></span></label>
            <label><input type="radio" name="delivery_type" value="pickup" ${f.delivery_type === 'pickup' ? 'checked' : ''}><span>${esc(t('type_pickup'))}<small>${esc(t('free'))}</small></span></label>
            <label><input type="radio" name="delivery_type" value="dinein" ${isDineIn ? 'checked' : ''}><span>${esc(t('type_dinein'))}<small>${esc(t('type_dinein_sub'))}</small></span></label>
          </div>
        </fieldset>`}
        ${isDineIn && !S.table ? `
        <fieldset class="field fieldset">
          <legend class="field__label">${esc(t('f_arrival'))}</legend>
          <div class="segmented segmented--4${S.errors.arrive_in ? ' is-invalid' : ''}">
            ${arrivals.map((n) => `<label><input type="radio" name="arrive_in" value="${n}" ${f.arrive_in === n ? 'checked' : ''}><span>${esc(t(`arr_${n}`))}</span></label>`).join('')}
          </div>
          ${fieldError('arrive_in')}
        </fieldset>
        ${f.arrive_in === 0 ? `
        <label class="field">
          <span class="field__label">${esc(t('f_table'))} <small>${esc(t('optional'))}</small></span>
          <input class="input${S.errors.table ? ' is-invalid' : ''}" name="table" inputmode="numeric" maxlength="8" placeholder="${esc(t('f_table_ph'))}" value="${esc(f.table)}">
          ${fieldError('table')}
        </label>` : ''}
        ${f.arrive_in > 0 ? `<div class="note note--info">${ICONS.flame}<span>${esc(t('arrival_note'))}</span></div>` : ''}` : ''}
        ${isDelivery ? `
        <label class="field">
          <span class="field__label">${esc(t('f_address'))}</span>
          <textarea class="input${S.errors.address ? ' is-invalid' : ''}" name="address" rows="2" maxlength="300" autocomplete="street-address" placeholder="${esc(t('f_address_ph'))}">${esc(f.address)}</textarea>
          ${fieldError('address')}
        </label>` : (f.delivery_type === 'pickup' ? `<div class="note note--info">${ICONS.pin}<span>${esc(t('pickup_from', { address: cafe.address }))}</span></div>` : '')}
        <fieldset class="field fieldset">
          <legend class="field__label">${esc(t('f_payment'))}</legend>
          <div class="segmented segmented--pay">
            ${S.data.payments.map((m) => `<label><input type="radio" name="payment" value="${esc(m.id)}" ${pay && m.id === pay.id ? 'checked' : ''}><span>${esc(pick(m.titles))}<small>${esc(t(`pay_kind_${m.kind}`))}</small></span></label>`).join('')}
          </div>
        </fieldset>
        ${pay && pay.kind === 'remote' ? `
        <fieldset class="field fieldset">
          <legend class="field__label">${esc(t('f_remote_bank'))}</legend>
          <div class="segmented${S.errors.remote_bank ? ' is-invalid' : ''}">
            ${(pay.banks || []).map((b) => `<label><input type="radio" name="remote_bank" value="${esc(b.id)}" ${f.remote_bank === b.id ? 'checked' : ''}><span>${esc(pick(b.titles))}</span></label>`).join('')}
          </div>
          ${fieldError('remote_bank')}
        </fieldset>
        <label class="field">
          <span class="field__label">${esc(t('f_pay_phone', { bank: remoteBankTitle(pay) }))}</span>
          <input class="input${S.errors.payment_phone ? ' is-invalid' : ''}" name="payment_phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="32" placeholder="${esc(S.data.phone_example)}" value="${esc(f.payment_phone || f.phone)}">
          ${fieldError('payment_phone')}
        </label>` : ''}
        ${pay && pay.prepaid ? `<div class="note note--info">${ICONS.flame}<span>${esc(t('prepay_note'))}</span></div>` : ''}
        <label class="field">
          <span class="field__label">${esc(t('f_comment'))} <small>${esc(t('optional'))}</small></span>
          <textarea class="input" name="comment" rows="2" maxlength="500" placeholder="${esc(t('f_comment_ph'))}">${esc(f.comment)}</textarea>
        </label>
      </form>`;

    $('#drawerFoot').innerHTML = `
      ${S.formError ? `<div class="note note--error">${ICONS.alert}<span>${esc(S.formError)}</span></div>` : ''}
      ${totalsHtml(summary, true)}
      <button class="btn btn--fire btn--block" type="submit" form="checkoutForm" ${S.sending ? 'disabled' : ''}>
        ${esc(S.sending ? t('sending') : t('confirm', { total: money(summary.total) }))}
      </button>`;
  }

  function validate() {
    const errors = {};
    const f = S.form;
    if (f.name.trim().length < 2) errors.name = t('e_name');
    if (f.phone.replace(/\D/g, '').length < 9) errors.phone = t('e_phone', { example: S.data.phone_example });
    if (f.delivery_type === 'delivery' && f.address.trim().length < 5) errors.address = t('e_address');
    if (f.delivery_type === 'dinein' && !S.table) {
      if (![0, 15, 30, 60].includes(f.arrive_in)) errors.arrive_in = t('e_arrival');
      const table = String(f.table || '').trim().replace(/^[№#]\s*/, '');
      if (f.arrive_in === 0 && table && !TABLE_RE.test(table)) errors.table = t('e_table');
    }
    const pay = selectedPayment();
    if (pay && pay.kind === 'remote') {
      if (!(pay.banks || []).some((b) => b.id === f.remote_bank)) errors.remote_bank = t('e_bank');
      if ((f.payment_phone || f.phone).replace(/\D/g, '').length < 9) {
        errors.payment_phone = t('e_pay_phone', { example: S.data.phone_example });
      }
    }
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
      table: S.table || (S.form.arrive_in === 0 ? String(S.form.table || '').trim().replace(/^[№#]\s*/, '') : ''),
      arrive_in: S.table ? 0 : S.form.arrive_in,
      payment: S.form.payment,
      bank: S.form.remote_bank,
      payment_phone: (S.form.payment_phone || S.form.phone).trim(),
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
          prepaid: Boolean(selectedPayment() && selectedPayment().prepaid),
        };
        store.set('cafe.order', S.order);
        S.cart = {};
        store.set('cafe.cart', S.cart);
        S.form.comment = '';
        store.set('cafe.form', S.form);
        S.view = 'done';
        S.receiptState = '';
        refreshAllDishes();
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
      case 'table': S.errors.table = t('e_table'); break;
      case 'arrival': S.errors.arrive_in = t('e_arrival'); break;
      case 'bank': S.errors.remote_bank = t('e_bank'); break;
      case 'payment_phone': S.errors.payment_phone = t('e_pay_phone', { example: S.data.phone_example }); break;
      case 'payment': // admin to'lov usulini o'chirib qo'ygan — yangi ro'yxatni olamiz
        S.formError = t('e_payment');
        loadMenu(true);
        break;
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
  function orderSteps(order) {
    const first = order.prepaid || order.status === 'awaiting_payment' ? 'awaiting_payment' : 'new';
    return order.delivery_type === 'delivery'
      ? [first, 'cooking', 'ready', 'delivering', 'done']
      : [first, 'cooking', 'ready', 'done'];
  }

  function statusLine(order) {
    if (order.status === 'ready') {
      if (order.delivery_type === 'dinein') return t('sd_ready_dinein');
      return t(order.delivery_type === 'pickup' ? 'sd_ready_pickup' : 'sd_ready_delivery');
    }
    if (order.status === 'cancelled') return t('sd_cancelled', { phone: S.data.cafe.phone });
    if (order.status === 'cooking' && order.paid) return t('sd_cooking_paid');
    return t(`sd_${order.status}`);
  }

  // To'lov kutilayotgan buyurtma: raqam / QR / hisob, chek yuborish va "To'ladim"
  function payboxHtml(order) {
    const info = order.payment_info;
    if (order.status !== 'awaiting_payment' || !info) return '';
    const method = pick(order.payment_titles);
    const parts = [];
    if (info.kind === 'transfer') {
      const accounts = info.accounts || [];
      if (accounts.length > 1) parts.push(`<p>${esc(t('pay_by_number'))}</p>`);
      accounts.forEach((acc) => {
        parts.push(`<div class="paybox__account">
          <span class="paybox__bank">${esc(pick(acc.bank_titles))}</span>
          <div class="paybox__number"><strong>${esc(acc.phone)}</strong>
            <button class="icon-btn" type="button" data-copy="${esc(acc.phone)}" aria-label="${esc(t('copy'))}">${ICONS.copy}</button></div>
          ${acc.name ? `<p class="paybox__muted">${esc(t('pay_receiver', { name: acc.name }))}</p>` : ''}
        </div>`);
      });
    } else if (info.kind === 'qr') {
      parts.push(`<img class="paybox__qr" src="${esc(info.qr)}" alt="Kaspi QR" width="220" height="220"><p>${esc(t('pay_qr_text'))}</p>`);
    } else if (info.kind === 'remote') {
      const vars = { bank: pick(info.bank_titles), phone: info.phone };
      parts.push(`<p>${esc(t(order.invoice_sent ? 'pay_remote_sent' : 'pay_remote_wait', vars))}</p>`);
    }
    const canPay = info.kind !== 'remote' || order.invoice_sent;
    if (canPay) {
      if (order.receipt_sent) parts.push(`<div class="note note--ok">${ICONS.check}<span>${esc(t('receipt_sent'))}</span></div>`);
      if (S.receiptState === 'error') parts.push(`<div class="note note--error">${ICONS.alert}<span>${esc(t('receipt_error'))}</span></div>`);
      const sending = S.receiptState === 'sending';
      parts.push(`<div class="paybox__actions">
        <label class="btn btn--fire btn--block${sending ? ' is-busy' : ''}">${ICONS.clip}<span>${esc(sending ? t('receipt_sending') : t('receipt_btn'))}</span>
          <input type="file" id="receiptInput" accept="image/*,application/pdf" hidden ${sending ? 'disabled' : ''}></label>
        ${order.paid_claimed
          ? `<div class="note note--ok">${ICONS.check}<span>${esc(t('paid_claim_sent'))}</span></div>`
          : `<button class="btn btn--outline btn--block" type="button" data-paid>${esc(t('i_paid'))}</button>`}
      </div>`);
    }
    return `<section class="paybox">
      <div class="paybox__head"><strong>${esc(t('payblock_title', { total: money(order.total) }))}</strong><span>${esc(method)}</span></div>
      ${parts.join('')}
      <p class="paybox__muted">${esc(t('prepay_note'))}</p>
    </section>`;
  }

  async function uploadReceipt(file) {
    if (!S.order || S.receiptState === 'sending') return;
    if (file.size > 10 * 1024 * 1024) { S.receiptState = 'error'; renderDone(); return; }
    S.receiptState = 'sending';
    renderDone();
    const body = new FormData();
    body.append('file', file, file.name || 'receipt.jpg');
    try {
      const response = await fetch(`/api/orders/${encodeURIComponent(S.order.id)}/receipt?key=${encodeURIComponent(S.order.key)}`, { method: 'POST', body });
      if (!response.ok) throw new Error(String(response.status));
      S.receiptState = '';
      S.order.receipt_sent = true;
      store.set('cafe.order', S.order);
    } catch (_) {
      S.receiptState = 'error';
    }
    if (!$('#drawer').hidden && S.view === 'done') renderDone();
  }

  async function claimPaid() {
    if (!S.order) return;
    try {
      const response = await fetch(`/api/orders/${encodeURIComponent(S.order.id)}/paid?key=${encodeURIComponent(S.order.key)}`, { method: 'POST' });
      if (!response.ok) throw new Error(String(response.status));
      S.order.paid_claimed = true;
      store.set('cafe.order', S.order);
    } catch (_) {
      toast(t('e_network'));
    }
    if (!$('#drawer').hidden && S.view === 'done') renderDone();
  }

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
      toast(t('copied'));
    } catch (_) { /* nusxalash taqiqlangan — raqam baribir ekranda ko'rinib turadi */ }
  }

  function renderDone() {
    const order = S.order;
    $('#drawerTitle').textContent = t('order_title');
    const cancelled = order.status === 'cancelled';
    const list = orderSteps(order);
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
        ${FINISHED.includes(order.status) || order.status === 'awaiting_payment' ? '' : `<p>${esc(t('done_text'))}</p>`}
      </div>
      ${order.after_hours && ['new', 'awaiting_payment'].includes(order.status) ? `<div class="note note--warn">${ICONS.moon}<span>${esc(t('done_closed'))}</span></div>` : ''}
      ${payboxHtml(order)}
      ${track}
      ${items}
    </div>`;
    $('#drawerFoot').innerHTML = `<div class="done__actions">
      <a class="btn btn--outline btn--block" href="${esc(telHref(S.data.cafe.phone))}">${esc(t('call_cafe'))}</a>
      <button class="btn btn--fire btn--block" type="button" data-new-order>${esc(t('new_order'))}</button>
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
      const before = JSON.stringify(S.order);
      S.order = { ...S.order, ...data };
      if (JSON.stringify(S.order) === before) return;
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

  // ---------------------------------------------------------------- hammasini chizish
  function renderTable() {
    const chip = $('#tableChip');
    const banner = $('#tableBanner');
    chip.hidden = banner.hidden = !S.table;
    if (!S.table) return;
    chip.innerHTML = `${ICONS.chair}<span>${esc(t('table_chip', { n: S.table }))}</span>`;
    banner.innerHTML = `<span class="table-banner__icon">${ICONS.chair}</span><span>${esc(t('table_banner', { n: S.table }))}</span>`;
  }

  function renderAll() {
    renderLangs();
    applyStaticTexts();
    if (!S.data) return;
    renderHero();
    renderWhy();
    renderFan();
    renderSteps();
    renderMarquee();
    renderMenu();
    renderSets();
    renderFaq();
    renderInfo();
    renderCartIndicators(false);
    renderOrderChip();
    renderTable();
    if (!$('#drawer').hidden) renderDrawer();
    observeReveals();
  }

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
      if (S.tableFresh) { // stoldagi QR skanerlandi — darhol menyuni ko'rsatamiz
        S.tableFresh = false;
        document.getElementById('menu').scrollIntoView({ block: 'start' });
      }
    } catch (_) {
      if (quiet) return;
      $('#menuBody').innerHTML = `<div class="load-error"><p>${esc(t('menu_error'))}</p><button class="btn btn--fire" type="button" data-retry>${esc(t('retry'))}</button></div>`;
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
    if (dataset.step) { S.step = Number(dataset.step); renderSteps(); return; }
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
    if (dataset.copy) { copyText(dataset.copy); return; }
    if (dataset.paid !== undefined) { claimPaid(); return; }
    if (dataset.clear !== undefined) {
      S.cart = {};
      store.set('cafe.cart', S.cart);
      refreshAllDishes();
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
    if (dataset.close !== undefined) closeDrawer(); // havola bo'lsa, u o'z ishini ham qiladi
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
    if (el.form && el.form.id === 'checkoutForm' && el.name in S.form && el.type !== 'radio') {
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
    if (el.id === 'receiptInput' && el.files && el.files[0]) { uploadReceipt(el.files[0]); return; }
    if (el.form && el.form.id === 'checkoutForm' && el.type === 'radio') {
      S.form[el.name] = el.name === 'arrive_in' ? Number(el.value) : el.value;
      if (el.name === 'arrive_in') delete S.errors.arrive_in;
      if (el.name === 'remote_bank') delete S.errors.remote_bank;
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
  const table = initTable();
  S.table = table ? table.n : null;
  S.tableFresh = Boolean(table && table.fresh);
  if (S.order && !(S.order.id && S.order.key && Date.now() - (S.order.placed_at || 0) < ORDER_TTL_MS)) forgetOrder();
  renderAll();
  observeReveals();
  loadMenu();
  if (S.order && !FINISHED.includes(S.order.status)) { pollOrder(); startPolling(); }
})();
