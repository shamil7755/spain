"""Урок 8: прошедшее время глаголов на -ar. Строит more — все остальные фразы урока
(100 основных лежат в phrases и не меняются).

Что генерируется:
  * спряжение: 36 глаголов и оборотов (terminar de, dejar de, cambiar de, empezar a) × 12 лиц ×
    утверждение, отрицание, вопрос. Каждой фразе — подходящее дополнение из списка глагола
    и часто слово времени (ayer, la semana pasada, hace dos años, en 2010);
  * особое yo: у buscar, pagar, practicar, llegar, jugar, empezar — фразы с yo на каждое дополнение;
  * вопросы со словами dónde, cuándo, qué, con quién, a qué hora, de dónde, por qué, quién;
  * costar: «Машина стоила дорого», и «Концерт начался в восемь».

    python -I -X utf8 tools/practice_gen/lesson_08.py
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PERSONS, TWIN, WHO, P, cap, present, preterite, pronoun_trap, save, uniq  # noqa: E402

LESSON = 8
MAX_WORDS = 8
MAX_TILES = 12
PREP = ["prep"]

# ---------- Слова времени: (es, ru, шкала, ловушки, вес) ----------
# Шкала: H — часы назад, D — дни, W — недели и месяцы, Y — годы и времена года.
TIMES = [
    ("ayer", "вчера", "D", ["anteayer"], 4),
    ("anteayer", "позавчера", "D", ["ayer"], 2),
    ("hace dos días", "два дня назад", "D", ["hacen", "en"], 1),
    ("hace tres días", "три дня назад", "D", ["hacen", "en"], 1),
    ("hace una hora", "час назад", "H", ["en", "pasada"], 2),
    ("hace dos horas", "два часа назад", "H", ["hacen", "en"], 1),
    ("la semana pasada", "на прошлой неделе", "W", ["pasado", "el"], 3),
    ("el mes pasado", "в прошлом месяце", "W", ["pasada", "la"], 3),
    ("hace una semana", "неделю назад", "W", ["en", "pasada"], 1),
    ("hace dos semanas", "две недели назад", "W", ["hacen", "en"], 1),
    ("hace un mes", "месяц назад", "W", ["en", "pasado"], 1),
    ("hace tres meses", "три месяца назад", "W", ["hacen", "en"], 1),
    ("el año pasado", "в прошлом году", "Y", ["pasada", "la"], 4),
    ("el verano pasado", "прошлым летом", "Y", ["pasada", "la"], 2),
    ("el invierno pasado", "прошлой зимой", "Y", ["pasada", "la"], 2),
    ("el otoño pasado", "прошлой осенью", "Y", ["pasada", "la"], 1),
    ("la primavera pasada", "прошлой весной", "Y", ["pasado", "el"], 2),
    ("hace un año", "год назад", "Y", ["en", "pasado"], 1),
    ("hace dos años", "два года назад", "Y", ["hacen", "en"], 2),
    ("hace cinco años", "пять лет назад", "Y", ["hacen", "en"], 1),
    ("hace diez años", "десять лет назад", "Y", ["hacen", "en"], 1),
    ("en 1995", "в 1995 году", "Y", ["hace", "a"], 1),
    ("en 2001", "в 2001 году", "Y", ["hace", "a"], 1),
    ("en 2010", "в 2010 году", "Y", ["hace", "a"], 1),
    ("en 2019", "в 2019 году", "Y", ["hace", "a"], 1),
]

# Артикли: ловушку «el» не даём, если в дополнении есть «un» (el coche = un coche по-русски).
ART = {"el": "m", "un": "m", "la": "f", "una": "f", "los": "mp", "unos": "mp", "las": "fp", "unas": "fp"}

# Русские формы глагола, когда они зависят от дополнения.
PRIEHAL = ("приехал|приехала", "приехали")
EZDIL = ("ездил|ездила", "ездили")
VYPIL = ("выпил|выпила", "выпили")
PIL = ("пил|пила", "пили")
IZUCHAL = ("изучал|изучала", "изучали")
UCHILSYA = ("учился|училась", "учились")
ZANIMALSYA = ("занимался|занималась", "занимались")
OPLATIL = ("оплатил|оплатила", "оплатили")
PERESTAL = ("перестал|перестала", "перестали")
BROSIL = ("бросил|бросила", "бросили")
ARENDOVAL = ("арендовал|арендовала", "арендовали")
ZVONIL = ("звонил|звонила", "звонили")
POMOGAL = ("помогал|помогала", "помогали")
PODOZHDAL = ("подождал|подождала", "подождали")

# Особое yo: так пишут с ошибкой (ловушка).
BAD_YO = {"buscar": "buscé", "practicar": "practicé", "pagar": "pagé", "llegar": "llegé", "jugar": "jugé", "empezar": "empezé"}


def C(es="", ru="", t="", topics=(), x=(), v=None, k="ynq", pre=None):
    """Дополнение после глагола.
    es, ru — слова после глагола (пусто — глагол без дополнения);
    t — шкалы слов времени, которые подходят по смыслу ("" — без слова времени);
    topics — темы; x — ловушки («@trabajar» — форма trabajar того же лица);
    v — русский глагол для этого дополнения (ед.|жен., мн.); k — виды: y утв., n отриц., q вопрос;
    pre — русское слово перед глаголом: «много», «ничего», «долго»."""
    return {"es": es, "ru": ru, "t": t, "topics": list(topics), "x": list(x), "v": v, "k": k, "pre": pre}


def E(inf, ru, comps, pres=None, key=None):
    """Глагол (или оборот) с дополнениями. ru — (ед. муж.|жен., мн.) прошедшего."""
    return {
        "key": key or inf,
        "inf": inf,
        "past": preterite(inf),
        "pres": pres or present(inf),
        "ru": ru,
        "comps": comps,
        "yo": BAD_YO.get(inf),
    }


def con(x=("de",), t="DW"):
    """«с кем»: con María, con Pedro…"""
    return [
        C("con María", "с Марией", t=t, topics=PREP, x=x),
        C("con Pedro", "с Педро", t=t, topics=PREP, x=x),
    ]


def de_inf(inf, ru, v=None, t="WY"):
    return C("de " + inf, ru, t=t, topics=["combo"], x=["a", "@" + inf.split()[0]], v=v)


ENTRIES = [
    E("trabajar", ("работал|работала", "работали"), [
        C(t="DWY"),
        C("mucho", pre="много", t="DWY", k="yq"),
        C("en Madrid", "в Мадриде", t="WY", topics=PREP, x=["a", "de"]),
        C("en Inglaterra", "в Англии", t="WY", topics=PREP, x=["a", "de"]),
        C("en Argentina", "в Аргентине", t="WY", topics=PREP, x=["a", "de"]),
        C("en un hotel", "в отеле", t="WY", topics=PREP, x=["a", "una"]),
        C("en un banco", "в банке", t="WY", topics=PREP, x=["a", "una"]),
        C("en el hospital", "в больнице", t="DWY", topics=PREP, x=["a", "la"]),
        C("en casa", "дома", t="DW", topics=PREP, x=["a", "de"]),
        C("en el campo", "в деревне", t="WY", topics=PREP, x=["a", "la"]),
        C("en una tienda", "в магазине", t="WY", topics=PREP, x=["a", "un"]),
        C("en el supermercado", "в супермаркете", t="WY", topics=PREP, x=["a", "la"]),
        *con(),
    ]),
    E("hablar", ("говорил|говорила", "говорили"), [
        C("con María", "с Марией", t="HD", topics=PREP, x=["de", "en"]),
        C("con Pedro", "с Педро", t="HD", topics=PREP, x=["de", "en"]),
        C("con Ana", "с Анной", t="HD", topics=PREP, x=["de", "en"]),
        C("con Juan", "с Хуаном", t="HD", topics=PREP, x=["de", "en"]),
        C("con el profesor", "с преподавателем", t="HD", topics=PREP, x=["de", "la"]),
        C("con el camarero", "с официантом", t="H", topics=PREP, x=["de", "la"]),
        C("con el doctor", "с врачом", t="HDW", topics=PREP, x=["de", "la"]),
        C("español", "по-испански", t="DWY", x=["inglés"]),
        C("inglés", "по-английски", t="DWY", x=["español"]),
        C("mucho", pre="много", t="D", k="yq"),
        C("español con María", "по-испански с Марией", t="D", topics=PREP, x=["de"]),
    ]),
    E("comprar", ("купил|купила", "купили"), [
        C("un coche", "машину", t="WY", x=["una"]),
        C("una casa", "дом", t="Y", x=["un"]),
        C("un piso", "квартиру", t="WY", x=["una"]),
        C("pan", "хлеб", t="HD"),
        C("leche", "молоко", t="HD"),
        C("café", "кофе", t="HD"),
        C("carne", "мясо", t="HD"),
        C("cerveza", "пиво", t="HD"),
        C("una pulsera", "браслет", t="DW", x=["un"]),
        C("un anillo", "кольцо", t="DW", x=["una"]),
        C("una cadena", "цепочку", t="DW", x=["un"]),
        C("unos pendientes", "серьги", t="DW", x=["unas"], k="yq"),
        C("un sofá", "диван", t="DWY", x=["una"]),
        C("una mesa", "стол", t="DWY", x=["un"]),
        C("un armario", "шкаф", t="DWY", x=["una"]),
        C("una silla", "стул", t="DW", x=["un"]),
        C("una novela", "роман", t="DW", x=["un"]),
        C("nada", pre="ничего", t="D", k="n"),
        C("pan en el mercado", "хлеб на рынке", t="D", topics=PREP, x=["a"]),
        C("leche en el supermercado", "молоко в супермаркете", t="D", topics=PREP, x=["a"]),
        C("el coche de Pedro", "машину Педро", t="WY", topics=["de"], x=["del"]),
        C("la casa de María", "дом Марии", t="Y", topics=["de"], x=["del"]),
    ]),
    E("bailar", ("танцевал|танцевала", "танцевали"), [
        C("salsa", "сальсу", t="DWY"),
        C("en la fiesta", "на вечеринке", t="DW", topics=PREP, x=["a", "el"]),
        C("con Juan", "с Хуаном", t="DW", topics=PREP, x=["de"]),
        *con(),
        C("en el bar", "в баре", t="DW", topics=PREP, x=["a", "la"]),
        C("en la plaza", "на площади", t="DW", topics=PREP, x=["a", "el"]),
        C("mucho", pre="много", t="DW", k="yq"),
        C("salsa en la fiesta", "сальсу на вечеринке", t="D", topics=PREP, x=["a"]),
        C("salsa con Pedro", "сальсу с Педро", t="D", topics=PREP, x=["de"]),
        C("en la fiesta de María", "на вечеринке Марии", t="DW", topics=PREP + ["de"], x=["del", "a"]),
        C("en la fiesta de ayer", "на вчерашней вечеринке", topics=PREP + ["de"], x=["del", "a"]),
    ]),
    E("viajar", ("путешествовал|путешествовала", "путешествовали"), [
        C(t="WY"),
        C("por Argentina", "по Аргентине", t="WY", topics=PREP, x=["a", "de"]),
        C("por Inglaterra", "по Англии", t="WY", topics=PREP, x=["a", "de"]),
        C("por España", "по Испании", t="WY", topics=PREP, x=["a", "de"]),
        C("a Argentina", "в Аргентину", v=EZDIL, t="WY", topics=["a"], x=["en", "por"]),
        C("a Inglaterra", "в Англию", v=EZDIL, t="WY", topics=["a"], x=["en", "por"]),
        C("a Madrid", "в Мадрид", v=EZDIL, t="WY", topics=["a"], x=["en", "por"]),
        C("a España", "в Испанию", v=EZDIL, t="WY", topics=["a"], x=["en", "por"]),
        C("mucho", pre="много", t="WY", k="yq"),
        C("con María", "с Марией", t="WY", topics=PREP, x=["de"]),
        C("por Argentina con Pedro", "по Аргентине с Педро", t="Y", topics=PREP, x=["a"]),
    ]),
    E("escuchar", ("слушал|слушала", "слушали"), [
        C("las noticias", "новости", t="HD", x=["los"]),
        C("jazz", "джаз", t="DW"),
        C("música", "музыку", t="DW"),
        C("el concierto", "концерт", t="D", x=["la"]),
        C("las noticias de ayer", "вчерашние новости", topics=["de"], x=["del", "los"]),
        C("las noticias de anteayer", "позавчерашние новости", topics=["de"], x=["del", "los"]),
        C("el concierto de ayer", "вчерашний концерт", topics=["de"], x=["del", "la"]),
        C("jazz en el bar", "джаз в баре", t="D", topics=PREP, x=["a"]),
        C("música en casa", "музыку дома", t="D", topics=PREP, x=["a"]),
    ]),
    E("estudiar", ZANIMALSYA, [
        C(t="DW"),
        C("mucho", pre="много", t="DW", k="yq"),
        C("física", "физику", v=IZUCHAL, t="Y"),
        C("química", "химию", v=IZUCHAL, t="Y"),
        C("español", "испанский", v=IZUCHAL, t="WY"),
        C("inglés", "английский", v=IZUCHAL, t="WY"),
        C("en la universidad", "в университете", v=UCHILSYA, t="Y", topics=PREP, x=["a", "el"]),
        C("en Madrid", "в Мадриде", v=UCHILSYA, t="Y", topics=PREP, x=["a", "de"]),
        C("en Inglaterra", "в Англии", v=UCHILSYA, t="Y", topics=PREP, x=["a", "de"]),
        C("en el colegio", "в школе", v=UCHILSYA, t="Y", topics=PREP, x=["a", "la"]),
        C("con María", "с Марией", t="DW", topics=PREP, x=["de"]),
        C("en casa", "дома", t="D", topics=PREP, x=["a"]),
        C("español en Madrid", "испанский в Мадриде", v=IZUCHAL, t="Y", topics=PREP, x=["a"]),
    ]),
    E("llamar", ("позвонил|позвонила", "позвонили"), [
        C(v=ZVONIL, t="HD"),
        C("a casa", "домой", t="HD", topics=["a"], x=["en", "de"]),
        C("al hotel", "в отель", t="HD", topics=["a"], x=["en", "del"]),
        C("al hospital", "в больницу", t="HD", topics=["a"], x=["en", "del"]),
        C("al banco", "в банк", t="HD", topics=["a"], x=["en", "del"]),
        C("a la farmacia", "в аптеку", t="HD", topics=["a"], x=["en", "el"]),
        C("a Inglaterra", "в Англию", t="DW", topics=["a"], x=["en", "de"]),
        C("a Madrid", "в Мадрид", t="DW", topics=["a"], x=["en", "de"]),
        C("a Argentina", "в Аргентину", t="DW", topics=["a"], x=["en", "de"]),
        C("a las nueve", "в девять", t="D", topics=["a"], x=["la", "en"]),
        C("a la una", "в час", t="D", topics=["a"], x=["las", "en"]),
        C("a casa a las diez", "домой в десять", topics=["a"], x=["en", "la"]),
    ]),
    E("cantar", ("пел|пела", "пели"), [
        C("en el concierto", "на концерте", t="DW", topics=PREP, x=["a", "por"]),
        C("en la fiesta", "на вечеринке", t="DW", topics=PREP, x=["a", "por"]),
        C("en el bar", "в баре", t="DW", topics=PREP, x=["a", "la"]),
        C("en el teatro", "в театре", t="DWY", topics=PREP, x=["a", "la"]),
        C("con María", "с Марией", t="DW", topics=PREP, x=["de"]),
        C("jazz", "джаз", t="DW"),
        C("mucho", pre="много", t="DW", k="yq"),
        C("jazz en el bar", "джаз в баре", t="D", topics=PREP, x=["a"]),
        C("en la fiesta de Ana", "на вечеринке Анны", t="D", topics=PREP + ["de"], x=["del"]),
        C("en el concierto de ayer", "на вчерашнем концерте", topics=PREP + ["de"], x=["del"]),
    ]),
    E("contar", ("рассказал|рассказала", "рассказали"), [
        C("el secreto", "тайну", t="DW", x=["la"]),
        C("nada", pre="ничего", t="D", k="n"),
        C("las noticias", "новости", t="HD", x=["los"]),
        C("el secreto de María", "тайну Марии", t="DW", topics=["de"], x=["del", "la"]),
        C("el secreto de Pedro", "тайну Педро", t="DW", topics=["de"], x=["del", "la"]),
        C("las noticias de ayer", "вчерашние новости", topics=["de"], x=["del", "los"]),
    ], pres=["cuento", "cuentas", "cuenta", "contamos", "contáis", "cuentan"]),
    E("pagar", ("заплатил|заплатила", "заплатили"), [
        C(t="HD"),
        C("la cuenta", "счёт", v=OPLATIL, t="HD", x=["el"]),
        C("la cuenta del hotel", "счёт за отель", v=OPLATIL, t="DW", topics=["de"], x=["de", "el"]),
        C("la cuenta del restaurante", "счёт в ресторане", v=OPLATIL, t="D", topics=["de"], x=["de", "el"]),
        C("la cuenta del bar", "счёт в баре", v=OPLATIL, t="D", topics=["de"], x=["de", "el"]),
        C("el café", "за кофе", t="HD", x=["la"]),
        C("la cerveza", "за пиво", t="HD", x=["el"]),
        C("el hotel", "за отель", t="DW", x=["la"]),
        C("el coche", "за машину", t="WY", x=["la"]),
        C("nada", pre="ничего", t="D", k="n"),
    ]),
    E("buscar", ("искал|искала", "искали"), [
        C("un hotel", "отель", t="DW", x=["una"]),
        C("trabajo", "работу", t="WY", x=["la"]),
        C("un piso", "квартиру", t="WY", x=["una"]),
        C("una farmacia", "аптеку", t="HD", x=["un"]),
        C("las llaves", "ключи", t="HD", x=["los"]),
        C("el coche", "машину", t="HD", x=["la"]),
        C("una casa", "дом", t="WY", x=["un"]),
        C("un restaurante", "ресторан", t="D", x=["una"]),
        C("una gasolinera", "заправку", t="HD", x=["un"]),
        C("un aparcamiento", "парковку", t="HD", x=["una"]),
        C("la estación", "вокзал", t="HD", x=["el"]),
        C("las llaves de Pedro", "ключи Педро", t="HD", topics=["de"], x=["del"]),
        C("el coche de María", "машину Марии", t="HD", topics=["de"], x=["del"]),
        C("un hotel en Madrid", "отель в Мадриде", t="DW", topics=PREP, x=["a"]),
        C("trabajo en Inglaterra", "работу в Англии", t="WY", topics=PREP, x=["a"]),
    ]),
    E("practicar", ("практиковал|практиковала", "практиковали"), [
        C("deporte", "спортом", v=ZANIMALSYA, t="WY"),
        C("español", "испанский", t="DW"),
        C("inglés", "английский", t="DW"),
        C("salsa", "сальсой", v=ZANIMALSYA, t="WY"),
        C("deporte en el parque", "спортом в парке", v=ZANIMALSYA, t="D", topics=PREP, x=["a"]),
        C("español con María", "испанский с Марией", t="DW", topics=PREP, x=["de"]),
        C("inglés en Inglaterra", "английский в Англии", t="Y", topics=PREP, x=["a"]),
    ]),
    E("llegar", ("пришёл|пришла", "пришли"), [
        C(v=PRIEHAL, t="HDW"),
        C("a casa", "домой", t="HD", topics=["a"], x=["en", "de"]),
        C("a casa a las nueve", "домой в девять", topics=["a"], x=["en", "la"]),
        C("a casa a la una", "домой в час", topics=["a"], x=["en", "las"]),
        C("a las diez", "в десять", t="D", topics=["a"], x=["la", "en"]),
        C("a las ocho", "в восемь", t="D", topics=["a"], x=["la", "en"]),
        C("a Madrid", "в Мадрид", v=PRIEHAL, t="DWY", topics=["a"], x=["en", "de"]),
        C("a Argentina", "в Аргентину", v=PRIEHAL, t="WY", topics=["a"], x=["en", "por"]),
        C("a Inglaterra", "в Англию", v=PRIEHAL, t="WY", topics=["a"], x=["en", "de"]),
        C("al hotel", "в отель", v=PRIEHAL, t="HD", topics=["a"], x=["en", "del"]),
        C("a la fiesta", "на вечеринку", t="D", topics=["a"], x=["en", "el"]),
        C("al concierto", "на концерт", t="D", topics=["a"], x=["en", "del"]),
        C("a la estación", "на вокзал", v=PRIEHAL, t="HD", topics=["a"], x=["en", "el"]),
        C("al trabajo", "на работу", t="D", topics=["a"], x=["en", "del"]),
        C("a la universidad", "в университет", t="D", topics=["a"], x=["en", "el"]),
        C("de Inglaterra", "из Англии", v=PRIEHAL, t="DWY", topics=["de"], x=["a", "en"], k="yq"),
        C("de Argentina", "из Аргентины", v=PRIEHAL, t="DWY", topics=["de"], x=["a", "en"], k="yq"),
        C("de Madrid", "из Мадрида", v=PRIEHAL, t="DW", topics=["de"], x=["a", "en"], k="yq"),
        C("del concierto", "с концерта", t="HD", topics=["de"], x=["de", "al"], k="yq"),
        C("de la fiesta", "с вечеринки", t="HD", topics=["de"], x=["del", "a"], k="yq"),
        C("del trabajo", "с работы", t="HD", topics=["de"], x=["de", "al"], k="yq"),
        C("del hotel", "из отеля", t="HD", topics=["de"], x=["de", "al"], k="yq"),
        C("del parque", "из парка", t="HD", topics=["de"], x=["de", "al"], k="yq"),
        C("de la universidad", "из университета", t="HD", topics=["de"], x=["del", "a"], k="yq"),
        C("del concierto a las diez", "с концерта в десять", topics=["de", "a"], x=["de", "en"], k="yq"),
    ]),
    E("empezar", ("начал|начала", "начали"), [
        C("a las ocho", "в восемь", t="D", topics=["a"], x=["la", "en"]),
        C("a las nueve", "в девять", t="D", topics=["a"], x=["la", "en"]),
        C("a la una", "в час", t="D", topics=["a"], x=["las", "en"]),
        C("a las diez", "в десять", t="D", topics=["a"], x=["la", "en"]),
        C("a las siete", "в семь", t="D", topics=["a"], x=["la", "en"]),
        C("a las seis", "в шесть", t="D", topics=["a"], x=["la", "en"]),
    ], pres=["empiezo", "empiezas", "empieza", "empezamos", "empezáis", "empiezan"]),
    E("empezar", ("начал|начала", "начали"), [
        C("a trabajar", "работать", t="WY", topics=["combo"], x=["de", "@trabajar"]),
        C("a estudiar", "учиться", t="WY", topics=["combo"], x=["de", "@estudiar"]),
        C("a cantar", "петь", t="WY", topics=["combo"], x=["de", "@cantar"]),
        C("a bailar", "танцевать", t="WY", topics=["combo"], x=["de", "@bailar"]),
        C("a practicar deporte", "заниматься спортом", t="WY", topics=["combo"], x=["de", "@practicar"]),
        C("a estudiar español", "учить испанский", t="WY", topics=["combo"], x=["de", "@estudiar"]),
        C("a viajar", "путешествовать", t="Y", topics=["combo"], x=["de", "@viajar"]),
        C("a trabajar en Madrid", "работать в Мадриде", t="Y", topics=["combo"] + PREP, x=["de", "@trabajar"]),
        C("a trabajar a las ocho", "работать в восемь", topics=["combo", "a"], x=["de", "la"]),
    ], pres=["empiezo", "empiezas", "empieza", "empezamos", "empezáis", "empiezan"], key="empezar a"),
    E("jugar", ("играл|играла", "играли"), [
        C("con Pedro", "с Педро", t="D", topics=PREP, x=["de"]),
        C("con Juan", "с Хуаном", t="D", topics=PREP, x=["de"]),
        C("en el parque", "в парке", t="D", topics=PREP, x=["a", "la"]),
        C("en la calle", "на улице", t="D", topics=PREP, x=["a", "el"]),
        C("al fútbol", "в футбол", t="DW", x=["el"]),
        C("mucho", pre="много", t="DW", k="yq"),
        C("al fútbol con Pedro", "в футбол с Педро", t="D", topics=PREP, x=["de"]),
        C("al fútbol en el parque", "в футбол в парке", t="D", topics=PREP, x=["a"]),
    ], pres=["juego", "juegas", "juega", "jugamos", "jugáis", "juegan"]),
    E("tomar", ("взял|взяла", "взяли"), [
        C("una taza de café", "чашку кофе", v=VYPIL, t="HD", topics=["de"], x=["en", "del"]),
        C("un vaso de agua", "стакан воды", v=VYPIL, t="HD", topics=["de"], x=["en", "del"]),
        C("un vaso de leche", "стакан молока", v=VYPIL, t="HD", topics=["de"], x=["en", "del"]),
        C("café", "кофе", v=PIL, t="HD"),
        C("cerveza", "пиво", v=PIL, t="D"),
        C("el coche", "машину", t="DW", x=["la"]),
        C("las llaves", "ключи", t="HD", x=["los"]),
        C("el coche de Pedro", "машину Педро", t="DW", topics=["de"], x=["del", "a"]),
        C("las llaves de María", "ключи Марии", t="HD", topics=["de"], x=["del"]),
        C("un café en el bar", "кофе в баре", v=VYPIL, t="HD", topics=PREP, x=["a"]),
        C("una taza de café en casa", "чашку кофе дома", v=VYPIL, t="D", topics=["de"] + PREP, x=["a"]),
    ]),
    E("guardar", ("сохранил|сохранила", "сохранили"), [
        C("el secreto", "тайну", x=["la"]),
        C("la carta", "письмо", x=["el"]),
        C("las cartas", "письма", x=["los"]),
        C("el anillo", "кольцо", x=["la"]),
        C("la carta de Ana", "письмо Анны", topics=["de"], x=["del", "el"]),
        C("el secreto de María", "тайну Марии", topics=["de"], x=["del", "la"]),
        C("las cartas de Pedro", "письма Педро", topics=["de"], x=["del", "los"]),
    ]),
    E("dejar", ("оставил|оставила", "оставили"), [
        C("el coche en casa", "машину дома", t="HD", topics=["combo"] + PREP, x=["de", "a"]),
        C("la taza en la mesa", "чашку на столе", t="H", topics=["combo"] + PREP, x=["de", "el"]),
        C("las llaves en casa", "ключи дома", t="HD", topics=["combo"] + PREP, x=["de", "a"]),
        C("las llaves en el coche", "ключи в машине", t="HD", topics=["combo"] + PREP, x=["de", "a"]),
        C("el coche en el aparcamiento", "машину на парковке", t="HD", topics=["combo"] + PREP, x=["de", "a"]),
        C("el coche en la calle", "машину на улице", t="HD", topics=["combo"] + PREP, x=["de", "a"]),
        C("la cuenta en la mesa", "счёт на столе", t="H", topics=["combo"] + PREP, x=["de", "el"]),
        C("una carta", "письмо", t="D", topics=["combo"], x=["de", "un"]),
        C("nada", pre="ничего", t="D", k="n", topics=["combo"], x=["de"]),
        C("el trabajo", "работу", v=BROSIL, t="WY", topics=["combo"], x=["de"]),
    ]),
    E("dejar", BROSIL, [
        de_inf("estudiar", "учёбу"),
        de_inf("trabajar", "работать", v=PERESTAL),
        de_inf("cantar", "петь", v=PERESTAL),
        de_inf("bailar", "танцевать"),
        de_inf("practicar deporte", "заниматься спортом"),
        de_inf("viajar", "путешествовать", v=PERESTAL, t="Y"),
        de_inf("llamar", "звонить", v=PERESTAL, t="W"),
        de_inf("bailar salsa", "танцевать сальсу"),
        de_inf("escuchar jazz", "слушать джаз", v=PERESTAL),
        de_inf("usar el coche", "пользоваться машиной", v=PERESTAL),
        de_inf("estudiar inglés", "учить английский"),
    ], key="dejar de"),
    E("cambiar", ("сменил|сменила", "сменили"), [
        C("de trabajo", "работу", t="WY", topics=["combo"], x=["el", "a"]),
        C("de coche", "машину", t="WY", topics=["combo"], x=["el", "a"]),
        C("de hotel", "отель", t="DW", topics=["combo"], x=["el", "a"]),
        C("de piso", "квартиру", t="WY", topics=["combo"], x=["el", "a"]),
        C("de universidad", "университет", t="Y", topics=["combo"], x=["la", "a"]),
        C("de colegio", "школу", t="Y", topics=["combo"], x=["el", "a"]),
        C("de barrio", "район", t="Y", topics=["combo"], x=["el", "a"]),
        C("de banco", "банк", t="WY", topics=["combo"], x=["el", "a"]),
    ], key="cambiar de"),
    E("terminar", ("закончил|закончила", "закончили"), [
        C(t="HD"),
        C("a las seis", "в шесть", t="D", topics=["a"], x=["la", "en"]),
        C("a las cinco", "в пять", t="D", topics=["a"], x=["la", "en"]),
        C("a la una", "в час", t="D", topics=["a"], x=["las", "en"]),
        C("a las diez", "в десять", t="D", topics=["a"], x=["la", "en"]),
        C("los deberes", "домашнюю работу", t="HD", x=["las"]),
        C("el trabajo", "работу", t="HD", x=["la"]),
        C("la carta", "письмо", t="HD", x=["el"]),
        C("los deberes a las nueve", "домашнюю работу в девять", topics=["a"], x=["la", "en"]),
    ]),
    E("terminar", ("закончил|закончила", "закончили"), [
        de_inf("trabajar", "работать", t="HD"),
        de_inf("estudiar", "заниматься", t="HD"),
        de_inf("cantar", "петь", t="H"),
        de_inf("bailar", "танцевать", t="H"),
        de_inf("escuchar las noticias", "слушать новости", t="H"),
        C("de trabajar a las seis", "работать в шесть", topics=["combo", "a"], x=["en", "@trabajar"]),
        C("de estudiar a las diez", "заниматься в десять", topics=["combo", "a"], x=["en", "@estudiar"]),
        C("de estudiar en la universidad", "учёбу в университете", t="Y", topics=["combo"] + PREP, x=["a", "@estudiar"]),
    ], key="terminar de"),
    E("descansar", ("отдыхал|отдыхала", "отдыхали"), [
        C(t="DW"),
        C("en el campo", "в деревне", t="DWY", topics=PREP, x=["a", "de"]),
        C("en un hotel", "в отеле", t="DWY", topics=PREP, x=["a", "una"]),
        C("en casa", "дома", t="DW", topics=PREP, x=["a", "de"]),
        C("en Argentina", "в Аргентине", t="WY", topics=PREP, x=["a", "de"]),
        C("en Inglaterra", "в Англии", t="WY", topics=PREP, x=["a", "de"]),
        C("en el parque", "в парке", t="D", topics=PREP, x=["a", "la"]),
        C("mucho", pre="много", t="DW", k="yq"),
    ]),
    E("pasear", ("гулял|гуляла", "гуляли"), [
        C(t="D"),
        C("por el parque", "по парку", t="DW", topics=PREP, x=["a", "de"]),
        C("por Madrid", "по Мадриду", t="DWY", topics=PREP, x=["a", "de"]),
        C("por la ciudad", "по городу", t="DW", topics=PREP, x=["a", "el"]),
        C("por el barrio", "по району", t="DW", topics=PREP, x=["a", "la"]),
        C("por la calle", "по улице", t="D", topics=PREP, x=["a", "el"]),
        C("por la plaza", "по площади", t="D", topics=PREP, x=["a", "el"]),
        C("con María", "с Марией", t="D", topics=PREP, x=["de"]),
        C("con Pedro por el parque", "с Педро по парку", t="D", topics=PREP, x=["de", "a"]),
    ]),
    E("ayudar", ("помог|помогла", "помогли"), [
        C(t="D"),
        C("con los deberes", "с домашней работой", t="DW", topics=PREP, x=["de", "las"]),
        C("en casa", "дома", v=POMOGAL, t="DW", topics=PREP, x=["a"]),
        C("en la cocina", "на кухне", v=POMOGAL, t="D", topics=PREP, x=["a", "el"]),
        C("en el hospital", "в больнице", v=POMOGAL, t="WY", topics=PREP, x=["a", "la"]),
        C("mucho", pre="очень", t="DW", k="yq"),
    ]),
    E("contestar", ("ответил|ответила", "ответили"), [
        C(t="HD"),
        C("la carta", "на письмо", t="DW", x=["el"]),
        C("nada", pre="ничего", t="D", k="n"),
        C("en español", "по-испански", t="D", x=["de"]),
        C("en inglés", "по-английски", t="D", x=["de"]),
        C("la carta de María", "на письмо Марии", t="D", topics=["de"], x=["del"]),
    ]),
    E("preguntar", ("спросил|спросила", "спросили"), [
        C(t="HD"),
        C("nada", pre="ничего", t="D", k="n"),
        C("en el hotel", "в отеле", t="HD", topics=PREP, x=["a"]),
        C("en la farmacia", "в аптеке", t="HD", topics=PREP, x=["a"]),
        C("en la estación", "на вокзале", t="HD", topics=PREP, x=["a"]),
        C("en el banco", "в банке", t="HD", topics=PREP, x=["a"]),
        C("en la tienda", "в магазине", t="HD", topics=PREP, x=["a"]),
    ]),
    E("esperar", ("ждал|ждала", "ждали"), [
        C("mucho", pre="долго", k="yq"),
        C("en la estación", "на вокзале", t="HD", topics=PREP, x=["a"]),
        C("en la calle", "на улице", t="HD", topics=PREP, x=["a"]),
        C("en el coche", "в машине", t="HD", topics=PREP, x=["a", "la"]),
        C("en el hotel", "в отеле", t="HD", topics=PREP, x=["a", "la"]),
        C("en el bar", "в баре", t="HD", topics=PREP, x=["a", "la"]),
        C("una hora", "час", t="D", x=["un"], k="yq"),
        C("dos horas", "два часа", t="D", k="yq"),
        C("la carta", "письмо", t="W", x=["el"]),
        C("una hora en la estación", "час на вокзале", t="D", topics=PREP, x=["a"], k="yq"),
    ]),
    E("usar", ("пользовался|пользовалась", "пользовались"), [
        C("el coche", "машиной", t="DW", x=["la"]),
        C("la cocina", "кухней", t="D", x=["el"]),
        C("el coche de Pedro", "машиной Педро", t="DW", topics=["de"], x=["del"]),
        C("la cocina de María", "кухней Марии", t="D", topics=["de"], x=["del"]),
        C("el coche en Madrid", "машиной в Мадриде", t="DW", topics=PREP, x=["a"]),
    ]),
    E("enviar", ("отправил|отправила", "отправили"), [
        C("una carta", "письмо", t="HDW", x=["un"]),
        C("las cartas", "письма", t="DW", x=["los"]),
        C("una carta a Inglaterra", "письмо в Англию", t="DW", topics=["a"], x=["en", "un"]),
        C("una carta a Argentina", "письмо в Аргентину", t="DW", topics=["a"], x=["en", "un"]),
        C("una carta a Madrid", "письмо в Мадрид", t="DW", topics=["a"], x=["en", "un"]),
        C("las cartas a Inglaterra", "письма в Англию", t="W", topics=["a"], x=["en", "los"]),
        C("nada", pre="ничего", t="D", k="n"),
    ], pres=["envío", "envías", "envía", "enviamos", "enviáis", "envían"]),
    E("alquilar", ("снял|сняла", "сняли"), [
        C("un piso", "квартиру", t="WY", x=["una"]),
        C("una casa", "дом", t="WY", x=["un"]),
        C("una habitación", "комнату", t="DW", x=["un"]),
        C("un coche", "машину", v=ARENDOVAL, t="DW", x=["una"]),
        C("un piso en Madrid", "квартиру в Мадриде", t="WY", topics=PREP, x=["a"]),
        C("una casa en el campo", "дом в деревне", t="WY", topics=PREP, x=["a"]),
        C("un coche en Argentina", "машину в Аргентине", v=ARENDOVAL, t="WY", topics=PREP, x=["a"]),
        C("el piso de Juan", "квартиру Хуана", t="WY", topics=["de"], x=["del"]),
    ]),
    E("volar", ("летал|летала", "летали"), [
        C(t="DW"),
        C("a Madrid", "в Мадрид", t="DWY", topics=["a"], x=["en", "de"]),
        C("a Argentina", "в Аргентину", t="WY", topics=["a"], x=["en", "por"]),
        C("a Inglaterra", "в Англию", t="WY", topics=["a"], x=["en", "de"]),
        C("a España", "в Испанию", t="WY", topics=["a"], x=["en", "de"]),
        C("a Barcelona", "в Барселону", t="DWY", topics=["a"], x=["en", "de"]),
        C("de Madrid a Barcelona", "из Мадрида в Барселону", t="DW", topics=["a", "de"], x=["en"]),
    ], pres=["vuelo", "vuelas", "vuela", "volamos", "voláis", "vuelan"]),
    E("cerrar", ("закрыл|закрыла", "закрыли"), [
        C("la puerta", "дверь", t="H", x=["el"]),
        C("la ventana", "окно", t="H", x=["el"]),
        C("la tienda", "магазин", t="HD", x=["el"]),
        C("el bar", "бар", t="HD", x=["la"]),
        C("el coche", "машину", t="H", x=["la"]),
        C("la tienda a las nueve", "магазин в девять", topics=["a"], x=["el", "en"]),
        C("el bar a la una", "бар в час", topics=["a"], x=["las", "en"]),
        C("la puerta de la casa", "дверь дома", t="H", topics=["de"], x=["del"]),
    ], pres=["cierro", "cierras", "cierra", "cerramos", "cerráis", "cierran"]),
]
BY_KEY = {e["key"]: e for e in ENTRIES}

# Вопросы с вопросительным словом: (слово, по-русски, глагол, дополнение, темы, с «no»).
WH = [
    ("dónde", "Где", "trabajar", C(t="Y"), [], False),
    ("dónde", "Где", "comprar", C("el coche", "машину", x=["la"]), [], False),
    ("dónde", "Где", "comprar", C("el pan", "хлеб", x=["la"]), [], False),
    ("dónde", "Где", "dejar", C("el coche", "машину", x=["de"]), ["combo"], False),
    ("dónde", "Где", "dejar", C("las llaves", "ключи", x=["de"]), ["combo"], False),
    ("dónde", "Где", "descansar", C(t="Y"), [], False),
    ("dónde", "Где", "estudiar", C("español", "испанский", v=IZUCHAL), [], False),
    ("dónde", "Где", "alquilar", C("el coche", "машину", v=ARENDOVAL, x=["la"]), [], False),
    ("dónde", "Где", "esperar", C(t="D"), [], False),
    ("dónde", "Где", "buscar", C("las llaves", "ключи", x=["los"]), [], False),
    ("dónde", "Где", "jugar", C("al fútbol", "в футбол", t="D"), [], False),
    ("dónde", "Где", "bailar", C("salsa", "сальсу"), [], False),
    ("dónde", "Где", "pasear", C(t="D"), [], False),
    ("cuándo", "Когда", "llegar", C("a Madrid", "в Мадрид", v=PRIEHAL, x=["en"]), ["a"], False),
    ("cuándo", "Когда", "llegar", C(v=PRIEHAL), [], False),
    ("cuándo", "Когда", "comprar", C("el coche", "машину", x=["la"]), [], False),
    ("cuándo", "Когда", "cambiar de", C("de trabajo", "работу", x=["el"]), ["combo"], False),
    ("cuándo", "Когда", "empezar a", C("a trabajar", "работать", x=["de"]), ["combo"], False),
    ("cuándo", "Когда", "terminar de", C("de estudiar", "учёбу", x=["a"]), ["combo"], False),
    ("cuándo", "Когда", "dejar de", C("de cantar", "петь", v=PERESTAL, x=["a"]), ["combo"], False),
    ("cuándo", "Когда", "viajar", C("a Argentina", "в Аргентину", v=EZDIL, x=["en"]), ["a"], False),
    ("cuándo", "Когда", "enviar", C("la carta", "письмо", x=["el"]), [], False),
    ("cuándo", "Когда", "pagar", C("la cuenta", "счёт", v=OPLATIL, x=["el"]), [], False),
    ("cuándo", "Когда", "llamar", C("a casa", "домой", x=["en"]), ["a"], False),
    ("cuándo", "Когда", "volar", C("a Madrid", "в Мадрид", x=["en"]), ["a"], False),
    ("qué", "Что", "comprar", C(t="D"), [], False),
    ("qué", "Что", "comprar", C("en el mercado", "на рынке", x=["a"]), PREP, False),
    ("qué", "Что", "buscar", C(t="D"), [], False),
    ("qué", "Что", "escuchar", C(t="D"), [], False),
    ("qué", "Что", "estudiar", C("en la universidad", "в университете", v=IZUCHAL, x=["a"]), PREP, False),
    ("qué", "Что", "cantar", C("en la fiesta", "на вечеринке", x=["a"]), PREP, False),
    ("qué", "Что", "dejar", C("en el coche", "в машине", x=["a"]), ["combo"] + PREP, False),
    ("qué", "Что", "contestar", C(), [], False),
    ("qué", "Что", "preguntar", C(), [], False),
    ("qué", "Что", "contar", C(), [], False),
    ("qué", "Что", "enviar", C("a Inglaterra", "в Англию", x=["en"]), ["a"], False),
    ("con quién", "С кем", "hablar", C(t="D"), PREP, False),
    ("con quién", "С кем", "bailar", C("en la fiesta", "на вечеринке", x=["a"]), PREP, False),
    ("con quién", "С кем", "viajar", C("por Argentina", "по Аргентине", x=["a"]), PREP, False),
    ("con quién", "С кем", "trabajar", C(t="Y"), PREP, False),
    ("con quién", "С кем", "pasear", C("por el parque", "по парку", x=["a"]), PREP, False),
    ("con quién", "С кем", "jugar", C("al fútbol", "в футбол"), PREP, False),
    ("con quién", "С кем", "estudiar", C(), PREP, False),
    ("a qué hora", "Во сколько", "llegar", C(t="D"), ["a"], False),
    ("a qué hora", "Во сколько", "llegar", C("a casa", "домой", x=["en"]), ["a"], False),
    ("a qué hora", "Во сколько", "terminar", C(t="D"), ["a"], False),
    ("a qué hora", "Во сколько", "terminar de", C("de trabajar", "работать", x=["@trabajar"]), ["a", "combo"], False),
    ("a qué hora", "Во сколько", "empezar a", C("a trabajar", "работать", x=["de"]), ["a", "combo"], False),
    ("a qué hora", "Во сколько", "llamar", C(t="D"), ["a"], False),
    ("a qué hora", "Во сколько", "cerrar", C("la tienda", "магазин", x=["el"]), ["a"], False),
    ("de dónde", "Откуда", "llegar", C(v=PRIEHAL), ["de"], False),
    ("por qué", "Почему", "llamar", C(), [], True),
    ("por qué", "Почему", "contestar", C(), [], True),
    ("por qué", "Почему", "pagar", C("la cuenta", "счёт", v=OPLATIL, x=["el"]), [], True),
    ("por qué", "Почему", "cambiar de", C("de trabajo", "работу", x=["el"]), ["combo"], False),
    ("por qué", "Почему", "dejar de", C("de estudiar", "учёбу", x=["a"]), ["combo"], False),
    ("por qué", "Почему", "dejar de", C("de bailar", "танцевать", v=PERESTAL, x=["a"]), ["combo"], False),
    ("por qué", "Почему", "trabajar", C(t="D"), [], True),
    ("por qué", "Почему", "estudiar", C(t="D"), [], True),
    ("por qué", "Почему", "comprar", C("un coche", "машину", x=["una"]), [], False),
    ("por qué", "Почему", "viajar", C("a Inglaterra", "в Англию", v=EZDIL, x=["en"]), ["a"], False),
    ("por qué", "Почему", "esperar", C(v=PODOZHDAL), [], True),
    ("por qué", "Почему", "cerrar", C("la puerta", "дверь", x=["el"]), [], True),
    ("por qué", "Почему", "terminar", C("los deberes", "домашнюю работу", x=["las"]), [], True),
]
WH_X = {
    "dónde": ["cuándo", "qué"], "cuándo": ["dónde", "qué"], "qué": ["dónde", "quién"],
    "con quién": ["de", "qué"], "a qué hora": ["en", "cuándo"], "de dónde": ["a", "cuándo"],
    "por qué": ["porque"], "quién": ["qué"],
}
# «Мы …?» в прошедшем звучит естественно только так: «Мы оплатили счёт?», «Мы закрыли дверь?»
WE_ASK = {"pagar", "cerrar", "dejar", "enviar", "terminar"}
WH_WHO = ["tú", "usted", "ellos", "vosotros", "ella", "tú", "ustedes", "él", "ellas", "vosotras"]
# После вопросительного слова местоимение ставят после глагола (у tú и vosotros его нет).
PRON_AFTER = {"él", "ella", "usted", "ellos", "ellas", "ustedes", "vosotras"}

# «Кто …?»: (глагол, дополнение, с «no»).
QUIEN = [
    ("pagar", C("la cuenta", "счёт", v=OPLATIL, x=["el"]), False),
    ("pagar", C(), True),
    ("llamar", C(v=ZVONIL), False),
    ("llamar", C(), True),
    ("cerrar", C("la puerta", "дверь", x=["el"]), False),
    ("comprar", C("el pan", "хлеб", x=["la"]), False),
    ("cantar", C("en la fiesta", "на вечеринке", topics=PREP, x=["a"]), False),
    ("tomar", C("mi coche", "мою машину", x=["la"]), False),
    ("dejar", C("la taza en la mesa", "чашку на столе", topics=["combo"] + PREP, x=["de"]), False),
    ("contar", C("el secreto", "тайну", x=["la"]), False),
    ("terminar", C("los deberes", "домашнюю работу", x=["las"]), False),
    ("cambiar de", C("de trabajo", "работу", topics=["combo"], x=["el"]), False),
    ("buscar", C("las llaves", "ключи", x=["los"]), False),
    ("contestar", C(), True),
]

# costar: (вещь, по-русски, род по-русски: m f n pl).
THINGS = [
    ("el coche", "машина", "f"), ("la casa", "дом", "m"), ("el piso", "квартира", "f"),
    ("el hotel", "отель", "m"), ("la cerveza", "пиво", "n"), ("el anillo", "кольцо", "n"),
    ("la pulsera", "браслет", "m"), ("el sofá", "диван", "m"), ("los pendientes", "серьги", "pl"),
    ("el armario", "шкаф", "m"), ("la mesa", "стол", "m"), ("la cadena", "цепочка", "f"),
    ("el frigorífico", "холодильник", "m"),
]
COSTAR = {"m": "стоил", "f": "стоила", "n": "стоило", "pl": "стоили"}

# «Концерт начался в восемь».
EVENTS = [("el concierto", "Концерт", "m"), ("la fiesta", "Вечеринка", "f")]
HOURS = [
    ("a la una", "в час", "las"), ("a las dos", "в два", "la"), ("a las tres", "в три", "la"),
    ("a las cuatro", "в четыре", "la"), ("a las cinco", "в пять", "la"), ("a las seis", "в шесть", "la"),
    ("a las siete", "в семь", "la"), ("a las ocho", "в восемь", "la"), ("a las nueve", "в девять", "la"),
    ("a las diez", "в десять", "la"),
]


# ---------- Помощники ----------

def sent(words, q):
    body = cap(" ".join(words))
    return f"¿{body}?" if q else f"{body}."


def ru_sent(words, q):
    return cap(" ".join(w for w in words if w)) + ("?" if q else ".")


def ru_verb(v, who, rng):
    """«работал|работала» → по лицу; у я и ты род выбираем случайно."""
    sg, pl = v
    if who is None:
        return sg.split("|")[0]
    if PERSONS[who]["ru_form"] >= 3:
        return pl
    m, f = sg.split("|") if "|" in sg else (sg, sg)
    if who == "ella":
        return f
    if who == "él":
        return m
    return f if rng.random() < 0.35 else m


def pick_time(scales, rng, room, nohace=False):
    """Слово времени по шкалам; nohace — без «hace …» (для фраз с «no»)."""
    pool = [
        t for t in TIMES
        if t[2] in scales and len(t[0].split()) <= room and not (nohace and t[0].startswith("hace"))
    ]
    if not pool:
        return None
    # Сначала шкала (поровну), потом слово по весу.
    scale = rng.choice(sorted({t[2] for t in pool}))
    pool = [t for t in pool if t[2] == scale]
    return rng.choices(pool, weights=[t[4] for t in pool])[0]


def resolve(x, who):
    """«@trabajar» → trabajé / trabajó… (форма того же лица)."""
    if x.startswith("@"):
        return preterite(x[1:])[PERSONS[who]["form"] if who else 2]
    return x


def finish(words, comp_words, traps):
    """Ловушки по порядку: без слов ответа и повторов; артикль того же рода, что в дополнении,
    не даём (un coche → el coche тоже верно); не больше 4 и не больше 12 плиток."""
    ans = {w.lower() for w in words}
    genders = {ART[w.lower()] for w in comp_words if w.lower() in ART}
    out = []
    for x in traps:
        if not x or x.lower() in ans or x in out:
            continue
        if x in ART and ART[x] in genders:
            continue
        out.append(x)
    room = min(4, MAX_TILES - len(words))
    return out[: max(2, room)]


def verb_traps(e, who, rng):
    """Две формы глагола: путаница лиц и настоящее время (hablé → habló, hablo).
    У -car, -gar, -zar: в yo — ошибка письма (pagé), в других лицах — иногда форма yo (pagué).
    Возвращает (ловушки, есть ли форма yo среди них)."""
    f = PERSONS[who]["form"]
    past, pres = e["past"], e["pres"]
    right = past[f]
    if who == "usted":
        cands = [past[1], pres[2], past[5]]
    elif who == "ustedes":
        cands = [past[4], pres[5], past[2]]
    else:
        cands = {
            0: [past[2], pres[0], past[1]],
            1: [past[2], pres[1], past[4]],
            2: [pres[0], past[0], pres[2]],
            3: [past[5], past[4], past[2]],
            4: [past[5], pres[4], past[3]],
            5: [past[3], pres[5], past[2]],
        }[f]
    cands = [x for x in uniq(cands) if x != right]
    first, rest = cands[0], cands[1:]
    if e.get("yo"):
        if f == 0:
            return [e["yo"], rng.choice(cands)], True
        if rng.random() < 0.5:
            return [first, past[0]], True
    return [first, rng.choice(rest)], False


# ---------- Фразы ----------

def conj_phrase(e, who, kind, c, rng):
    """«[когда] кто [no] глагол [дополнение] [когда]» и русская фраза."""
    p = PERSONS[who]
    form = e["past"][p["form"]]
    neg, q = kind == "n", kind == "q"
    comp = c["es"].split()
    core = [who] + (["no"] if neg else []) + [form] + comp
    # «в девять» в дополнении: день ставим в начало («Вчера я пришёл домой в девять»),
    # а в вопросе слово времени не добавляем.
    clock = "a las" in c["es"] or "a la una" in c["es"]
    # С «no» — без «час назад», «две недели назад»: «Вчера я не работал».
    scales = c["t"].replace("H", "") if neg else c["t"]
    when = None
    if scales and not (clock and q):
        chance = 0.75 if not comp else 0.45
        if rng.random() < chance:
            when = pick_time(scales, rng, MAX_WORDS - len(core), nohace=neg)
    tw = when[0].split() if when else []
    first = bool(when) and not q and (clock or rng.random() < 0.55)
    words = tw + core if first else core + tw
    alts = []
    if when:
        alts.append(core + tw if first else tw + core)
    if q and who in ("usted", "ustedes"):
        alts.append((["no"] if neg else []) + [form, who] + comp + tw)

    v = c["v"] or e["ru"]
    pre = c["pre"]
    ru_core = [p["ru"], pre, "не" if neg else None, ru_verb(v, who, rng), c["ru"]]
    if when:
        ru_words = [when[1]] + ru_core if first else ru_core + [when[1]]
    else:
        ru_words = ru_core

    vt, yo_hit = verb_traps(e, who, rng)
    topical = []
    if when:
        topical.append(rng.choice(when[3]))
    xs = [resolve(x, who) for x in c["x"]]
    rng.shuffle(xs)
    topical += xs[:1]
    tail = xs[1:]
    if TWIN.get(who):
        tail.insert(0, TWIN[who])
    pt = pronoun_trap(who, rng, exclude={w.lower() for w in words})
    if pt:
        tail.append(pt)
    if not neg and rng.random() < 0.3:
        tail.append("no")
    extra = finish(words, comp, vt + topical + tail)
    topics = ["ar"] + c["topics"] + (["time"] if when else [])
    if e.get("yo") and (who == "yo" or (yo_hit and e["past"][0] in extra)):
        topics.append("yo")
    return P(
        ru_sent(ru_words, q),
        sent(words, q),
        extra,
        who=who,
        verb=e["inf"],
        topics=topics,
        hint=p.get("hint"),
        alt=[sent(a, q) for a in alts],
    )


def gen_conj(rng):
    out = []
    for e in ENTRIES:
        comps = list(e["comps"])
        rng.shuffle(comps)
        i = 0
        for who in WHO:
            for kind in "ynq":
                if who == "yo" and kind == "q":
                    continue
                if kind == "q" and who in ("nosotros", "nosotras") and e["key"] not in WE_ASK:
                    continue
                for step in range(len(comps)):
                    c = comps[(i + step) % len(comps)]
                    # «No compré un coche» звучит неестественно: с un, una — только утверждение и вопрос.
                    if kind == "n" and c["es"].split()[:1] in (["un"], ["una"], ["unos"], ["unas"]):
                        continue
                    if kind in c["k"] and (c["es"] or not (kind == "q" and who in ("nosotros", "nosotras"))):
                        i += step + 1
                        out.append(conj_phrase(e, who, kind, c, rng))
                        break
        if e.get("yo"):
            # Особое yo: ещё по фразе с yo на каждое дополнение.
            for j, c in enumerate(comps):
                kinds = [k for k in "yn" if k in c["k"]
                     and not (k == "n" and c["es"].split()[:1] in (["un"], ["una"], ["unos"], ["unas"]))]
                out.append(conj_phrase(e, "yo", kinds[j % len(kinds)], c, rng))
    return out


def wh_phrase(wh, wh_ru, e, who, c, neg, topics, rng):
    """¿Dónde dejó usted el coche? — Где Вы оставили машину?"""
    p = PERSONS[who] if who else None
    form = e["past"][p["form"] if p else 2]
    comp = c["es"].split()
    when = None
    room = MAX_WORDS - len(wh.split()) - neg - 1 - len(comp) - (1 if who in PRON_AFTER else 0)
    scales = c["t"].replace("H", "") if neg else c["t"]
    if scales and rng.random() < 0.5:
        when = pick_time(scales, rng, room, nohace=neg)
    tw = when[0].split() if when else []
    head = wh.split()
    neg_w = ["no"] if neg else []
    if who in PRON_AFTER:
        words = head + neg_w + [form, who] + comp + tw
        alts = [head + [who] + neg_w + [form] + comp + tw]
    else:
        words = head + neg_w + [form] + comp + tw
        alts = []
    v = c["v"] or e["ru"]
    ru_words = [wh_ru, p["ru"] if p else None, c["pre"], "не" if neg else None, ru_verb(v, who, rng), c["ru"]]
    if when:
        ru_words.append(when[1])
    vt, yo_hit = verb_traps(e, who or "él", rng)
    if who is None:
        vt = [x for x in vt if x != e["past"][2]]
    traps = vt + WH_X[wh][:1] + ([rng.choice(when[3])] if when else [])
    traps += [resolve(x, who) for x in c["x"]] + WH_X[wh][1:]
    if who in PRON_AFTER and TWIN.get(who):
        traps.append(TWIN[who])
    extra = finish(words, comp, traps)
    all_topics = ["ar"] + topics + c["topics"] + (["time"] if when else [])
    if e.get("yo") and yo_hit and e["past"][0] in extra:
        all_topics.append("yo")
    return P(
        ru_sent(ru_words, True),
        sent(words, True),
        extra,
        who=who,
        verb=e["inf"],
        topics=all_topics,
        hint=p.get("hint") if p else None,
        alt=[sent(a, True) for a in alts],
    )


def gen_wh(rng):
    out = []
    k = 0
    for wh, wh_ru, key, c, topics, neg in WH:
        e = BY_KEY[key]
        for _ in range(4):
            who = WH_WHO[k % len(WH_WHO)]
            k += 1
            out.append(wh_phrase(wh, wh_ru, e, who, c, neg, topics, rng))
    for key, c, neg in QUIEN:
        out.append(wh_phrase("quién", "Кто", BY_KEY[key], None, c, neg, [], rng))
    return out


def gen_costar(rng):
    """El coche costó mucho. — Машина стоила дорого."""
    e = E("costar", ("стоил", "стоили"), [], pres=["cuesto", "cuestas", "cuesta", "costamos", "costáis", "cuestan"])
    out = []
    for es, ru, g in THINGS:
        art, noun = es.split()
        plural = art in ("los", "las")
        who = {"el": "él", "la": "ella", "los": "ellos", "las": "ellas"}[art]
        form = e["past"][5 if plural else 2]
        other = e["past"][2 if plural else 5]
        pres = e["pres"][5 if plural else 2]
        wrong_art = {"el": "la", "la": "el", "los": "las", "las": "los"}[art]
        for kind in "ynq":
            neg, q = kind == "n", kind == "q"
            words = [art, noun] + (["no"] if neg else []) + [form, "mucho"]
            alts = [[form, "mucho", art, noun]] if q else []
            ru_words = [cap(ru), COSTAR[g], "недорого" if neg else "дорого"]
            traps = [pres, other, wrong_art] + ([] if neg else ["no"])
            out.append(P(
                ru_sent(ru_words, q), sent(words, q), finish(words, [], traps), who=who, verb="costar",
                topics=["ar"], alt=[sent(a, q) for a in alts],
            ))
    return out


def gen_events(rng):
    """El concierto empezó a las ocho. — Концерт начался в восемь."""
    out = []
    verbs = [
        (BY_KEY["empezar"], {"m": "начался", "f": "началась"}),
        (BY_KEY["terminar"], {"m": "закончился", "f": "закончилась"}),
    ]
    hours = list(HOURS)
    rng.shuffle(hours)
    n = 0
    for es, ru, g in EVENTS:
        who = "él" if g == "m" else "ella"
        for e, ru_v in verbs:
            for kind in "yq":
                for _ in range(3):
                    h_es, h_ru, h_trap = hours[n % len(hours)]
                    n += 1
                    q = kind == "q"
                    form = e["past"][2]
                    words = es.split() + [form] + h_es.split()
                    alts = [[form] + es.split() + h_es.split()] if q else []
                    traps = [e["pres"][2], e["past"][0], h_trap, "en"]
                    out.append(P(
                        ru_sent([ru, ru_v[g], h_ru], q), sent(words, q), finish(words, [], traps),
                        who=who, verb=e["inf"], topics=["ar", "a"], alt=[sent(a, q) for a in alts],
                    ))
    return out


def build() -> list[dict]:
    rng = random.Random(20261908)
    return gen_conj(rng) + gen_wh(rng) + gen_costar(rng) + gen_events(rng)


if __name__ == "__main__":
    save(LESSON, build())
