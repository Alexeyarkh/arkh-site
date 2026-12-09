#!/usr/bin/env python3
"""Собирает услуги, проекты, каталог статей и карту сайта.

  reklama.html, vertikalnyj-kontent.html, imidzhevye-filmy.html — услуги (тексты в SERVICES)
  proekt-*.html — по одной на каждую работу (тексты в CASES, остальное из config.js)

Работы, их порядок, категория, видео и обложка берутся из assets/js/config.js (WORKS).
Карточки каталога добавляйте в ARTICLES после подготовки HTML статьи.
После правки config.js, каталога или текстов здесь запустите из корня сайта:
    python3 tools/make-pages.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = {"css": 44, "config": 32, "js": 2, "case_css": 46, "case_js": 3}
SITE = "https://arkhfilm.ru"
EMAIL = "arkhfilm@gmail.com"
CITIES = ("Тверь", "Москва", "Санкт-Петербург")
PUBLISHED = "2026-10-13"
ARTICLES_PER_PAGE = 10
ARTICLES = [
    {
        "file": "video-dlya-kartochki-tovara.html",
        "title": "Какое видео снять для карточки товара на Ozon и Wildberries",
        "accent": "карточки товара",
        "description": "Как выбрать, что показать в ролике, и продумать кадры до съёмки. Разбираем на примере PRO Опыты.",
        "cover": "assets/img/frames/pro-opyty/03.jpg",
        "date": "2026-12-09",
        "date_label": "9 декабря 2026",
    },
]

SERVICES = [
    {
        "file": "reklama.html", "cat": "ads", "name": "Рекламные кампании", "short": "Реклама",
        "title": "Съёмка рекламных роликов в Твери, Москве и Санкт-Петербурге | arkh",
        "desc": "Рекламные ролики под ключ: сценарий, кастинг, съёмка на кинокамеры, монтаж и графика. Реклама для ТВ, digital и маркетплейсов. Работаем в Твери, Москве и Санкт-Петербурге.",
        "h1": "Рекламные кампании",
        "lead": "Снимаем рекламные ролики для ТВ, digital, маркетплейсов и экранов: от идеи и сценария до финальных версий под каждую площадку. Работаем в Твери, Москве и Санкт-Петербурге.",
        "steps": [("Идея и сценарий", "Разбираем продукт и аудиторию, придумываем ход, который запомнят."),
                  ("Кастинг и локации", "Подбираем актёров, площадки, реквизит и команду под задачу."),
                  ("Съёмка", "Кинокамеры, свет, оптика и продюсер на площадке."),
                  ("Пост-продакшн", "Монтаж, цвет, звук, графика и 3D."),
                  ("Версии под площадки", "Форматы 16:9, 9:16 и 1:1, хронометражи для ТВ, digital и маркетплейсов.")],
    },
    {
        "file": "vertikalnyj-kontent.html", "cat": "reels", "name": "Вертикальный контент", "short": "Вертикальный контент",
        "title": "Вертикальные ролики для Reels, Shorts и VK Клипов в Твери, Москве и СПб | arkh",
        "desc": "Вертикальный видеоконтент для брендов: Reels, Shorts, VK Клипы и TikTok. Хук в первые секунды, динамичный монтаж, графика. Работаем в Твери, Москве и Санкт-Петербурге.",
        "h1": "Вертикальный контент",
        "lead": "Снимаем короткую рекламу, анонсы и серии для соцсетей. В подборке есть разные задачи: объяснить, как работает онлайн-запись VK Бизнес, показать мебель Loft Point и выпустить зимнее промо T2.",
        "steps": [("Идея", "Предлагаем, как рассказать о продукте или событии."),
                  ("Сценарии серии", "Если снимаем серию, заранее договариваемся о темах и общей подаче."),
                  ("Съёмка", "Снимаем сразу под вертикальный кадр, со светом и звуком."),
                  ("Монтаж и графика", "Динамичный монтаж, субтитры, моушн и 3D."),
                  ("Под каждую площадку", "Версии для Reels, Shorts, VK Клипов и TikTok.")],
    },
    {
        "file": "imidzhevye-filmy.html", "cat": "brand", "name": "Имиджевые фильмы", "short": "Имиджевый фильм",
        "title": "Съёмка имиджевых фильмов о компаниях в Твери, Москве и Санкт-Петербурге | arkh",
        "desc": "Имиджевые фильмы о бренде, команде и производстве: для сайта, презентаций, выставок и найма. Сценарий, интервью, съёмка, монтаж. Работаем в Твери, Москве и Санкт-Петербурге.",
        "h1": "Имиджевые фильмы",
        "lead": "Снимаем фильмы о компаниях для сайта, презентаций и выставок. В кадре могут быть основатель, команда или само производство. Зависит от того, что о компании нужно рассказать.",
        "steps": [("Погружение", "Знакомимся с компанией, людьми и тем, чем вы гордитесь."),
                  ("Сценарий и интервью", "Собираем историю и готовим героев к съёмке."),
                  ("Съёмка", "Производство, офис, интервью и детали продукта."),
                  ("Монтаж и графика", "Цвет, звук, титры и 3D-визуализация продукта."),
                  ("Версии", "Полный фильм и короткие нарезки для соцсетей и презентаций.")],
    },
]

# Тексты страниц проектов: ключ — имя файла видео без .mp4
CASES = {
    "pro-opyty": ("PRO Опыты. Новогодняя реклама для «Мистер Ант»",
        "«Мистер Ант» обратились ко мне перед Новым годом. Они хотели показать свои наборы для экспериментов как подарок и искали идею для рекламы на маркетплейсах и в интернете. Мы начали с самих наборов: посмотрели, какие опыты в них есть и что из этого может стать историей.\n\n"
        "В одном наборе был опыт «Дракон» с маленьким вулканом. Я предложил клиенту простой ход: ребёнок запускает вулкан, а из него вылетает настоящий огнедышащий дракон. С кристаллами придумали похожую сцену. Дома дети выращивают их сами, а в ролике оказываются под водой и трогают огромные кристаллы руками. Мне хотелось, чтобы ребёнок посмотрел это и подумал: «Я тоже хочу попробовать».\n\n"
        "Мы написали сценарий и собрали черновую визуализацию, чтобы вместе с клиентом ещё до съёмки увидеть, как комната переходит в сказочный мир. Потом подготовили съёмку и сняли сцены с детьми. С ребятами было здорово работать, на площадке было легко и весело.\n\n"
        "После съёмки команда по графике вписала дракона и подводный мир в отснятые кадры. Сделали цветокоррекцию, собрали монтаж под музыку и показали клиенту финальную версию.",
        []),
    "sulyanov": ("Вертикальный анонс мероприятия с Анатолием Сульяновым",
        "Динамичный вертикальный ролик-анонс бойцовского события: герой-спикер в октагоне, кинетическая типографика и монтаж в ритм музыки.",
        ["Сценарий и подача героя", "Съёмка в зале", "Кинетическая типографика", "Монтаж под ритм", "Версия 9:16 для соцсетей"]),
    "mr-shkaff": ("Имиджевый фильм для фабрики мебели Serebryakov",
        "Фильм о мебельной фабрике: ведущая с цифровым интерфейсом, производство и продукт, который оживает в 3D-визуализации.",
        ["Сценарий и интервью", "Съёмка на производстве", "Съёмка ведущей с графикой интерфейса", "3D-визуализация мебели", "Монтаж, цвет и звук"]),
    "vk-biznes": ("Рекламный ролик для VK Бизнес",
        "Вертикальный ролик о том, как малый бизнес принимает онлайн-записи через ВКонтакте: клипы, сообщения сообщества и кнопка «Записаться» на экранах смартфонов.",
        ["Сценарий", "Съёмка", "Моушн-графика с интерфейсами", "Монтаж", "Версия 9:16"]),
    "doma": ("Фильм о строительстве каркасного дома",
        "Ролик для строительной компании: путь дома от разметки и каркаса до готового объекта с аэросъёмкой.",
        ["Съёмка этапов стройки", "Аэросъёмка", "Монтаж и цветокоррекция", "Звук и музыка"]),
    "loft-point": ("Вертикальная реклама мебели на заказ для Loft Point",
        "Ролик для соцсетей о мебели на заказ: тёплые семейные сцены в интерьере, производство и субтитры, чтобы ролик смотрели даже без звука.",
        ["Сценарий", "Съёмка с актёрами в интерьере", "Съёмка производства", "Субтитры и монтаж", "Версия 9:16"]),
    "ozonator": ("Рекламный ролик озонатора Avest",
        "Продающий ролик бытового товара: героиня показывает продукт, а моушн-плашки объясняют его свойства.",
        ["Сценарий", "Съёмка с актрисой", "Предметная съёмка", "Моушн-плашки", "Монтаж и звук"]),
    "vk-prostor": ("Промо-ролик сообщества «Простор» ВКонтакте",
        "Яркий вертикальный промо-ролик креативной платформы «Простор»: неоновая графика поверх предметной съёмки и экран сообщества ВКонтакте.",
        ["Идея", "Предметная съёмка", "Неоновая графика и анимация", "Монтаж", "Версия 9:16"]),
    "oldboy": ("Рекламный ролик барбершопа OldBoy",
        "Атмосферный ролик о барбершопе OldBoy: стиль, мастера и клиенты, снятые как кино.",
        ["Сценарий", "Съёмка в барбершопе", "Цвет в фирменном стиле", "Монтаж и звук"]),
    "t2": ("Зимний промо-ролик T2 с 3D-графикой",
        "Посреди зимнего города появляется гигантский фирменный стакан. Шары, прожекторы и стакан добавили в 3D поверх городской съёмки.",
        ["Идея", "Съёмка городской локации", "3D-моделирование и композитинг", "Монтаж", "Версия 9:16"]),
    "dominos": ("Рекламный ролик Domino's Pizza",
        "Динамичный ролик в уличном стиле: баскетбол, дрифт и граффити, а пицца заказывается в одно касание.",
        ["Сценарий", "Съёмка с актёрами и автомобилями", "Монтаж в ритм", "Цвет и звук"]),
    "orange-mebel": ("Имиджевый ролик для «Оранж Мебель»",
        "Ролик с основателем мебельной компании: производство, подход к клиентам и 3D-визуализация кухни с интерфейсом подбора материалов.",
        ["Сценарий и интервью", "Съёмка на производстве", "3D-визуализация", "Монтаж, цвет и звук"]),
}

FRAME_CAPTIONS = {
    "pro-opyty": ["Набор для опытов", "Дети открывают набор", "Дракон в гостиной",
                 "Набор «Коралловый сад»", "Дети среди кристаллов", "Линейка наборов"],
}

e = lambda t: html.escape(t, quote=True)


def read_works():
    src = (ROOT / "assets/js/config.js").read_text(encoding="utf-8")
    block = src[src.index("WORKS: ["):src.index("],", src.index("WORKS: ["))]
    works = []
    for line in block.splitlines():
        line = line.strip()
        if not line.startswith("{ title:"):
            continue
        works.append(dict(re.findall(r'(\w+): "((?:[^"\\]|\\.)*)"', line)))
    for w in works:
        w["key"] = Path(w["video"]).stem
    return works


HEAD = """<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <script>if((location.protocol==="http:"||location.hostname.indexOf("www.")===0)&&/arkhfilm\\.ru$/.test(location.hostname))location.replace("https://arkhfilm.ru"+location.pathname+location.search+location.hash)</script>
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta name="theme-color" content="#0a0a0a">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="arkh">
  <meta property="og:locale" content="ru_RU">
  <meta property="og:url" content="{url}">
  <meta property="og:title" content="{og_title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="{og_image}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
  <link rel="manifest" href="site.webmanifest">
  <link rel="stylesheet" href="assets/fonts/fonts.css?v=1">
  <link rel="stylesheet" href="assets/css/style.css?v={v_css}">
  <script type="application/ld+json">{ld}</script>
</head>
<body class="svc-page"{body_attr}>

<header class="header is-scrolled svc-page__header">
  <a href="./" class="logo" aria-label="На главную">
    <img src="assets/img/logo-white.png" alt="arkh" class="logo__img logo__img--w">
  </a>
  <nav class="nav" aria-label="Услуги">
{nav}
  </nav>
  <div class="header__right">
    <a href="#" class="btn btn--fire btn--sm js-tg">Написать</a>
  </div>
</header>
"""

TAIL = """
<footer class="footer container">
  <div class="footer__grid">
    <div class="footer__col footer__col--contacts">
      <span class="footer__h mono">Контакты</span>
      <a href="#" class="js-tg">Telegram</a>
      <a href="mailto:{email}">{email}</a>
      <p>Москва · Тверь · Санкт-Петербург</p>
    </div>
    <div class="footer__col">
      <span class="footer__h mono">Разделы</span>
      <a href="./">Главная</a><a href="./#about">О нас</a><a href="./#works">Работы</a><a href="./#backstage">Бэкстейдж</a>
    </div>
    <div class="footer__col">
      <span class="footer__h mono">Услуги</span>
      <a href="reklama.html">Рекламные кампании</a><a href="vertikalnyj-kontent.html">Вертикальный контент</a><a href="imidzhevye-filmy.html">Имиджевые фильмы</a>
    </div>
  </div>
  <div class="footer__end">
    <small class="footer__copy mono">© <span class="js-year">2026</span> arkh production</small>
    <a href="privacy.html" class="footer__privacy mono">Конфиденциальность</a>
  </div>
</footer>
{modal}
<script src="assets/js/config.js?v={v_config}" defer></script>
<script src="assets/js/category.js?v={v_js}" defer></script>
</body>
</html>
"""

MODAL = """
<div class="modal" id="modal" aria-hidden="true" role="dialog" aria-modal="true" aria-labelledby="modalTitle">
  <div class="modal__backdrop" data-close></div>
  <div class="modal__box">
    <button class="modal__close" data-close aria-label="Закрыть">✕</button>
    <div class="modal__player"></div>
    <div class="modal__info">
      <span class="tag mono modal__cat"></span>
      <h3 class="modal__title" id="modalTitle"></h3>
      <p class="modal__task"></p>
      <a href="#" class="btn btn--fire btn--sm js-tg">Хочу так же →</a>
      <a href="#" class="modal__more mono">Подробнее о проекте →</a>
    </div>
  </div>
</div>
"""

STILL_VIEWER = """
<dialog class="still-viewer" id="stillViewer" aria-label="Просмотр кадров">
  <div class="still-viewer__bar">
    <span class="mono" data-still-caption aria-live="polite"></span>
    <form method="dialog"><button type="submit" aria-label="Закрыть">×</button></form>
  </div>
  <div class="still-viewer__media"></div>
  <div class="still-viewer__controls">
    <button type="button" data-still-step="-1" aria-label="Предыдущий кадр">←</button>
    <button type="button" data-still-step="1" aria-label="Следующий кадр">→</button>
  </div>
</dialog>
"""

CTA = """
  <section class="container svc-cta">
    <h2 class="svc-cta__title">Обсудим ваш проект?</h2>
    <p class="svc-cta__lead">Расскажите о задаче. Обсудим формат, сроки и смету.</p>
    <a href="#" class="btn btn--fire js-tg">Написать в Telegram <span class="btn__arrow">→</span></a>
    <a class="contact__mail mono" href="mailto:{email}">или на почту: {email}</a>
  </section>
"""


def nav_html(active=None):
    return "\n".join(
        f'    <a href="{s["file"]}" class="nav__link{" is-active" if s is active else ""}"'
        + (' aria-current="page"' if s is active else "") + f'>{s["name"]}</a>' for s in SERVICES)


def card(w, i, n):
    vert = w.get("ratio") == "vertical"
    return (f'      <article class="work{" work--vertical" if vert else ""}" data-page="{w["page"]}" role="button" tabindex="0" aria-label="Смотреть «{e(w["title"])}»">\n'
            f'        <div class="work__media"><video src="{w["video"]}" poster="{w["poster"]}" muted playsinline loop preload="none"></video></div>\n'
            f'        <span class="work__idx mono">{i:02d} / {n:02d}</span>\n'
            f'        <span class="work__play"></span>\n'
            f'        <div class="work__info"><small>{e(w["client"])}</small><h3><a href="{w["page"]}" tabindex="-1">{e(w["title"])}</a></h3></div>\n'
            f'      </article>')


def org_ref():
    return {"@id": f"{SITE}/#org"}


def build_service(s, works):
    url = f"{SITE}/{s['file']}"
    items = [w for w in works if w["category"] == s["cat"]]
    steps = "\n".join(f'      <li><span class="mono">{i:02d}</span><h3>{e(t)}</h3><p>{e(d)}</p></li>'
                      for i, (t, d) in enumerate(s["steps"], 1))
    more = "\n".join(
        f'    <a class="svc-more__card" href="{o["file"]}" style="background-image:url(assets/img/services/{o["cat"]}.jpg)">'
        f'<span class="mono">Ещё услуга</span><strong>{o["name"]} ↗</strong></a>' for o in SERVICES if o is not s)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Service", "name": s["name"], "serviceType": s["name"], "description": s["desc"], "url": url,
         "provider": org_ref(), "areaServed": [{"@type": "City", "name": c} for c in CITIES]},
        {"@type": "ItemList", "name": f"Проекты: {s['name']}", "itemListElement": [
            {"@type": "ListItem", "position": i, "url": f"{SITE}/{w['page']}", "name": w["title"]} for i, w in enumerate(items, 1)]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Главная", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": s["name"], "item": url}]},
    ]}
    body = f"""
<main class="svc-page__main">
  <section class="container svc-page__hero">
    <nav class="crumbs mono" aria-label="Навигация"><a href="./">Главная</a><span>/</span><a href="./#services">Услуги</a><span>/</span><span aria-current="page">{s["name"]}</span></nav>
    <h1 class="svc-page__title">{s["h1"]}</h1>
    <p class="svc-page__lead">{e(s["lead"])}</p>
    <p class="svc-page__count mono">{len(items)} работ · Тверь · Москва · Санкт-Петербург</p>
  </section>

  <section class="container" aria-label="Работы">
    <div class="svc-grid{" svc-grid--vertical" if s["cat"] == "reels" else ""}" id="catGrid">
{chr(10).join(card(w, i, len(items)) for i, w in enumerate(items, 1))}
    </div>
  </section>

  <section class="container svc-steps" aria-labelledby="stepsTitle">
    <h2 class="svc-steps__title" id="stepsTitle">Что входит</h2>
    <ol class="svc-steps__list">
{steps}
    </ol>
  </section>
{CTA.format(email=EMAIL)}
  <section class="container svc-more" aria-label="Другие услуги">
{more}
  </section>
</main>
"""
    page = HEAD.format(title=e(s["title"]), desc=e(s["desc"]), url=url, og_title=e(s["h1"] + " | arkh"),
                       og_image=f"{SITE}/assets/img/og.jpg", v_css=V["css"], ld=json.dumps(ld, ensure_ascii=False),
                       body_attr="", nav=nav_html(s))
    page += body + TAIL.format(email=EMAIL, modal=MODAL, v_config=V["config"], v_js=V["js"])
    (ROOT / s["file"]).write_text(page, encoding="utf-8")
    print("ok", s["file"])


def build_case(w, works):
    s = next(x for x in SERVICES if x["cat"] == w["category"])
    h1, about, done = CASES[w["key"]]
    paragraphs = about.split("\n\n")
    about_html = "\n".join(f'        <p class="case__text">{e(paragraph)}</p>' for paragraph in paragraphs)
    url = f"{SITE}/{w['page']}"
    vert = w.get("ratio") == "vertical"
    poster = w["poster"].split("?")[0]
    title = f"{h1} | arkh"
    desc = f"{paragraphs[0]} Видеопродакшн arkh: работаем в Твери, Москве и Санкт-Петербурге."
    same = [x for x in works if x["category"] == w["category"] and x is not w]
    others = (same + [x for x in works if x["category"] != w["category"]])[:3]
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "VideoObject", "name": h1, "description": paragraphs[0], "thumbnailUrl": f"{SITE}/{poster}",
         "contentUrl": f"{SITE}/{w['video']}", "uploadDate": PUBLISHED, "inLanguage": "ru", "publisher": org_ref(),
         "creator": org_ref()},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Главная", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": s["name"], "item": f"{SITE}/{s['file']}"},
            {"@type": "ListItem", "position": 3, "name": w["title"], "item": url}]},
    ]}
    done_html = "\n".join(f"          <li>{e(d)}</li>" for d in done)
    done_block = f'''
        <h3 class="case__h">Что сделали</h3>
        <ul class="case__list">
{done_html}
        </ul>''' if done else ""
    result = f'\n        <p class="case__result">{e(w["result"])}</p>' if w.get("result") else ""
    article_link = (
        '\n        <a class="modal__more mono" href="video-dlya-kartochki-tovara.html">'
        'Читать статью о видео для карточки товара ↗</a>'
        if w["key"] == "pro-opyty" else ""
    )
    frame_paths = sorted((ROOT / "assets/img/frames" / w["key"]).glob("*.jpg"))
    if len(frame_paths) != 6:
        raise SystemExit(f"Нужно шесть кадров для проекта {w['key']}. Найдено: {len(frame_paths)}")
    captions = FRAME_CAPTIONS.get(w["key"]) or [f'{w["title"]}, кадр {i}' for i in range(1, 7)]
    width, height = (720, 1280) if vert else (1280, 720)
    frames = "\n".join(
        f'      <a href="{path.relative_to(ROOT).as_posix()}" data-case-still>'
        f'<img src="{path.relative_to(ROOT).as_posix()}" width="{width}" height="{height}" loading="lazy" decoding="async" alt="{e(caption)}"></a>'
        for path, caption in zip(frame_paths, captions)
    )
    more = "\n".join(
        f'    <a class="svc-more__card" href="{o["page"]}" style="background-image:url({o["poster"]})">'
        f'<span class="mono">{e(o["client"])}</span><strong>{e(o["title"])} ↗</strong></a>' for o in others)
    body = f"""
<main class="svc-page__main">
  <section class="container svc-page__hero">
    <nav class="crumbs mono" aria-label="Навигация"><a href="./">Главная</a><span>/</span><a href="{s["file"]}">{s["name"]}</a><span>/</span><span aria-current="page">{e(w["title"])}</span></nav>
    <h1 class="case__title">{e(h1)}</h1>
    <p class="svc-page__count mono">{e(w["client"])} · {"Вертикальный 9:16" if vert else "Горизонтальный 16:9"} · {s["name"]}</p>
  </section>

  <div class="container case">
    <div class="case__player{" case__player--vertical" if vert else ""}">
      <video src="{w["video"]}" poster="{w["poster"]}" controls playsinline preload="none"></video>
    </div>
    <section class="case__story" aria-labelledby="caseStoryTitle">
      <h2 class="case__h" id="caseStoryTitle">О проекте</h2>
      <div class="case__info">
{about_html}{result}{done_block}{article_link}
      </div>
    </section>
  </div>
  <section class="container case__gallery" aria-labelledby="caseGalleryTitle">
    <h2 class="case__h case__h--more" id="caseGalleryTitle">Кадры из ролика</h2>
    <div class="case__frames{" case__frames--vertical" if vert else ""}">
{frames}
    </div>
  </section>
{CTA.format(email=EMAIL)}
  <section class="container" aria-label="Другие проекты">
    <h2 class="case__h case__h--more">Другие проекты</h2>
    <div class="svc-more">
{more}
    </div>
  </section>
</main>
"""
    page = HEAD.format(title=e(title), desc=e(desc), url=url, og_title=e(w["title"] + " | arkh"),
                       og_image=f"{SITE}/{poster}", v_css=V["case_css"], ld=json.dumps(ld, ensure_ascii=False),
                       body_attr="", nav=nav_html(s))
    page += body + TAIL.format(email=EMAIL, modal=STILL_VIEWER, v_config=V["config"], v_js=V["case_js"])
    (ROOT / w["page"]).write_text(page, encoding="utf-8")
    print("ok", w["page"])


def build_articles():
    template = (ROOT / "tools/articles-index.html").read_text(encoding="utf-8")
    articles = sorted(ARTICLES, key=lambda article: article["date"], reverse=True)
    article_urls = {article["file"]: article["date"] for article in articles}
    groups = [articles[start:start + ARTICLES_PER_PAGE] for start in range(0, len(articles), ARTICLES_PER_PAGE)]
    index_files = ["stati.html" if page == 1 else f"stati-{page}.html"
                   for page in range(1, len(groups) + 1)]
    for number, group in enumerate(groups, start=1):
        file_name = index_files[number - 1]
        page_label = f"Страница {number}"
        title = "Статьи о видеопродакшне и рекламе"
        if number > 1:
            title += f" · {page_label}"
        title += " | arkh"
        current = ' aria-current="page"' if number == 1 else ""
        crumbs = '<span aria-current="page">Статьи</span>'
        if number > 1:
            crumbs = f'<a href="stati.html">Статьи</a><span aria-hidden="true">/</span><span aria-current="page">{page_label}</span>'
        cards = "\n".join(article_card(article, first=index == 0) for index, article in enumerate(group))
        pagination = ""
        if len(index_files) > 1:
            links = [
                f'<span aria-current="page" aria-label="Страница {page}">{page}</span>'
                if page == number
                else f'<a href="{path}" aria-label="Страница {page}">{page}</a>'
                for page, path in enumerate(index_files, start=1)
            ]
            pagination = '\n    <nav class="articles-pagination" aria-label="Страницы статей">\n'
            pagination += "\n".join(f"      {link}" for link in links) + "\n    </nav>"
        html_page = template.format(
            title=e(title), url=f"{SITE}/{file_name}", image=f"{SITE}/{e(group[0]['cover'])}",
            current=current, crumbs=crumbs, cards=cards, pagination=pagination,
        )
        (ROOT / file_name).write_text(html_page, encoding="utf-8")
        article_urls[file_name] = group[0]["date"]
        print("ok", file_name)
    return article_urls


def article_card(article, first):
    title = e(article["title"])
    accent = article.get("accent")
    if accent:
        accent = e(accent)
        title = title.replace(accent, f'<span class="article-accent">{accent}</span>', 1)
    load = 'fetchpriority="high"' if first else 'loading="lazy" decoding="async"'
    return f"""      <article class="article-card">
        <a href="{e(article['file'])}" class="article-card__link">
          <img src="{e(article['cover'])}" alt="" width="1280" height="720" {load}>
          <div class="article-card__copy">
            <time datetime="{e(article['date'])}">{e(article['date_label'])}</time>
            <h2>{title}</h2>
            <p>{e(article['description'])}</p>
            <span class="article-card__action">Читать статью <span aria-hidden="true">↗</span></span>
          </div>
        </a>
      </article>"""


def build_sitemap(works, article_urls):
    urls = [("", "1.0")] + [(s["file"], "0.8") for s in SERVICES] + [(w["page"], "0.6") for w in works]
    rows = "".join(f"  <url>\n    <loc>{SITE}/{u}</loc>\n    <lastmod>{PUBLISHED[:4]}-10-15</lastmod>\n"
                   f"    <changefreq>monthly</changefreq>\n    <priority>{p}</priority>\n  </url>\n" for u, p in urls)
    rows += f"  <url>\n    <loc>{SITE}/privacy.html</loc>\n    <changefreq>yearly</changefreq>\n    <priority>0.3</priority>\n  </url>\n"
    rows += "".join(
        f"  <url>\n    <loc>{SITE}/{page}</loc>\n    <lastmod>{updated}</lastmod>\n  </url>\n"
        for page, updated in article_urls.items()
    )
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n",
                                       encoding="utf-8")
    print("ok sitemap.xml")


if __name__ == "__main__":
    works = read_works()
    missing = [work["key"] for work in works if work["key"] not in CASES]
    if missing:
        raise SystemExit(f"Нет текста для проектов: {missing} — добавьте их в CASES")
    for service in SERVICES:
        build_service(service, works)
    for work in works:
        build_case(work, works)
    build_sitemap(works, build_articles())
