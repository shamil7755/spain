"""Урок 9: прошедшее время глаголов на -er и -ir. Строит more — все остальные фразы урока
(100 основных лежат в phrases и не меняются).

Что генерируется:
  * спряжение: глаголы на -er, -ir (comer, beber, vivir, escribir, volver, perder, entender…)
    и leer, creer, ver × 12 лиц × утверждение, отрицание, вопрос; к каждой фразе — подходящее
    дополнение из списка глагола и часто слово времени (ayer, el año pasado, hace dos días);
  * a перед человеком: ver, esperar, llamar, ayudar, buscar, escuchar, conocer, entender, creer,
    recoger, dejar + человек (a María, al niño, a los niños), для сравнения — вещи без a (Vi el coche);
  * hasta, desde … hasta: часы (hasta las diez, desde las nueve hasta las seis), годы (hasta 2001,
    desde 2001 hasta 2005), места (hasta el parque), hasta el final;
  * вопросы: qué, dónde, cuándo, por qué, a qué hora, a quién, hasta qué hora, hasta qué año, quién;
  * cuánto, cuánta, cuántos, cuántas + существительное, просто cuánto (¿Cuánto pagaste?)
    и «Сколько стоил компьютер?»;
  * подлежащее-существительное: El niño rompió la ventana. ¿Vieron los niños el concierto?

    python -I -X utf8 tools/practice_gen/lesson_09.py
"""
from __future__ import annotations

import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PERSONS, TWIN, WHO, P, cap, present, preterite, pronoun_trap, save, uniq  # noqa: E402

LESSON = 9
MAX_WORDS = 8
MAX_TILES = 12
A = ["a"]
H = ["hasta"]

# ---------- Слова времени (из урока 8): (es, ru, шкала, ловушки, вес) ----------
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

# «в девять», «до десяти», «с часа до трёх»: время по часам.
CLOCK = re.compile(r"\b(la una|las (dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez))\b")

# Русские формы глагола, когда они зависят от дополнения: (ед. муж.|жен., мн.).
OBEDAL = ("обедал|обедала", "обедали")
SYEL = ("съел|съела", "съели")
VYPIL = ("выпил|выпила", "выпили")
PROBEZHAL = ("пробежал|пробежала", "пробежали")
BEZHAL = ("бежал|бежала", "бежали")
IZUCHAL = ("изучал|изучала", "изучали")
NAUCHILSYA = ("научился|научилась", "научились")
RAZBIL = ("разбил|разбила", "разбили")
SEL = ("сел|села", "сели")
PISAL = ("писал|писала", "писали")
SDERZHAL = ("сдержал|сдержала", "сдержали")
OPOZDAL = ("опоздал|опоздала", "опоздали")
CHITAL = ("читал|читала", "читали")
PROCHITAL = ("прочитал|прочитала", "прочитали")
DOCHITAL = ("дочитал|дочитала", "дочитали")
SMOTREL = ("смотрел|смотрела", "смотрели")
POZVAL = ("позвал|позвала", "позвали")
ZANIMALSYA = ("занимался|занималась", "занимались")
UCHILSYA = ("учился|училась", "учились")

# Так пишут с ошибкой (ловушка): номер испанской формы → ошибка.
MISSPELL = {
    "leer": {2: "leió", 5: "leieron"},
    "creer": {2: "creió", 5: "creieron"},
    "ver": {0: "ví", 2: "vió"},
}

# Люди: (es, кого — вин., кому — дат., с кем — твор.).
PEOPLE = {
    "María": ("a María", "Марию", "Марии", "с Марией"),
    "Pedro": ("a Pedro", "Педро", "Педро", "с Педро"),
    "Ana": ("a Ana", "Анну", "Анне", "с Анной"),
    "Juan": ("a Juan", "Хуана", "Хуану", "с Хуаном"),
    "Carlos": ("a Carlos", "Карлоса", "Карлосу", "с Карлосом"),
    "Elena": ("a Elena", "Елену", "Елене", "с Еленой"),
    "niño": ("al niño", "ребёнка", "ребёнку", "с ребёнком"),
    "niños": ("a los niños", "детей", "детям", "с детьми"),
    "profesor": ("al profesor", "преподавателя", "преподавателю", "с преподавателем"),
    "doctor": ("al doctor", "врача", "врачу", "с врачом"),
    "camarero": ("al camarero", "официанта", "официанту", "с официантом"),
}


def C(es="", ru="", t="", topics=(), x=(), v=None, k="ynq", pre=None, cl=None, skip=(), nh=False):
    """Дополнение после глагола.
    es, ru — слова после глагола (пусто — глагол без дополнения);
    t — шкалы слов времени, которые подходят по смыслу ("" — без слова времени; A — только ayer, anteayer);
    nh — без «hace …» (vivimos aquí el año pasado, но не hace dos años);
    topics — темы; x — ловушки, первая — главная («@volver» — форма volver того же лица);
    v — русский глагол для этого дополнения; k — виды: y утв., n отриц., q вопрос;
    pre — русское слово перед глаголом («ничего», «всё»; пара — для утв. и отриц.: это/этого);
    cl — местоимение перед глаголом (lo, me, te); skip — лица, с которыми дополнение не годится."""
    return {
        "es": es, "ru": ru, "t": t, "topics": list(topics), "x": list(x), "v": v, "k": k,
        "pre": pre, "cl": cl, "skip": set(skip), "nh": nh,
    }


def base_topics(inf):
    if inf in ("leer", "creer", "ver"):
        return ["leyo"]
    return ["erir"] if inf[-2:] in ("er", "ir") else []


def E(inf, ru, comps, pres=None, past=None, key=None, rounds=1, n=None):
    """Глагол с дополнениями. ru — (ед. муж.|жен., мн.) прошедшего.
    rounds — сколько раз пройти по 12 лицам; n — оставить не больше n фраз."""
    return {
        "key": key or inf,
        "inf": inf,
        "past": past or preterite(inf),
        "pres": pres or present(inf),
        "ru": ru,
        "comps": comps,
        "rounds": rounds,
        "n": n,
        "topics": base_topics(inf),
    }


def people(case, names, t="D", v=None, k="ynq", x=()):
    """a María, al niño, a los niños… case: acc — кого, dat — кому, ins — с кем."""
    i = {"acc": 1, "dat": 2, "ins": 3}[case]
    out = []
    for name in names:
        es = PEOPLE[name][0]
        if es.startswith("al "):
            xs = ["el", "a"]
        elif es.startswith("a los "):
            xs = ["al", "de"]
        else:
            xs = ["de", "al"]
        out.append(C(es, PEOPLE[name][i], t=t, topics=A, x=list(x) + xs, v=v, k=k))
    return out


def hours(pairs, v=None, t="D"):
    """hasta las diez — до десяти; desde las nueve hasta las seis — с девяти до шести."""
    out = []
    for es, ru in pairs:
        if es.startswith("desde"):
            out.append(C(es, ru, v=v, t=t, topics=H, x=["en", "por"], k="yq"))
        else:
            out.append(C(es, ru, v=v, t=t, topics=H, x=["desde", "las" if "la una" in es else "la"], k="yq"))
    return out


def years(pairs, v=None, before=""):
    """hasta 2001 — до 2001 года; desde 2001 hasta 2005 — с 2001 по 2005 год."""
    out = []
    for es, ru in pairs:
        es_full = (before[0] + " " + es) if before else es
        ru_full = (before[1] + " " + ru) if before else ru
        if es.startswith("desde"):
            out.append(C(es_full, ru_full, v=v, topics=H, x=["por", "hace"], k="yq"))
        else:
            out.append(C(es_full, ru_full, v=v, topics=H, x=["desde", "en" if not before else "a"], k="yq"))
    return out


ENTRIES = [
    E("comer", ("ел|ела", "ели"), [
        C(t="HD"),
        C("en casa", "дома", t="D", x=["a", "de"]),
        C("en el restaurante", "в ресторане", t="DW", x=["a", "la"]),
        C("en la cafetería", "в кафе", t="D", x=["a", "el"]),
        C("en el bar", "в баре", t="D", x=["a", "la"]),
        C("carne", "мясо", t="D"),
        C("pan", "хлеб", t="D"),
        C("nada", pre="ничего", t="D", k="n"),
        C("mucho", pre="много", t="D", k="yq"),
        C("con María", "с Марией", t="D", x=["de", "a"]),
        C("con los niños", "с детьми", t="D", x=["de", "a"]),
        C("a la una", "в час", v=OBEDAL, t="D", x=["las", "en"], k="yq"),
        C("a las dos", "в два", v=OBEDAL, t="D", x=["la", "en"], k="yq"),
        *hours([
            ("hasta las tres", "до трёх"),
            ("desde la una hasta las tres", "с часа до трёх"),
            ("desde las dos hasta las cuatro", "с двух до четырёх"),
        ], v=OBEDAL),
    ]),
    E("beber", ("пил|пила", "пили"), [
        C("café", "кофе", t="HD"),
        C("agua", "воду", t="H"),
        C("leche", "молоко", t="HD"),
        C("cerveza", "пиво", t="D"),
        C("vino", "вино", t="D"),
        C("nada", pre="ничего", t="D", k="n"),
        C("mucho", pre="много", t="D", k="yq"),
        C("un vaso de agua", "стакан воды", v=VYPIL, t="H", x=["una", "del"], k="yq"),
        C("un vaso de leche", "стакан молока", v=VYPIL, t="H", x=["una", "del"], k="yq"),
        C("una taza de café", "чашку кофе", v=VYPIL, t="H", x=["un", "del"], k="yq"),
        C("dos tazas de café", "две чашки кофе", v=VYPIL, t="D", x=["del", "en"], k="yq"),
        C("mucha agua", "много воды", t="D", x=["mucho"], k="yq"),
        C("café en el bar", "кофе в баре", t="D", x=["a"]),
        C("vino con Pedro", "вино с Педро", t="D", x=["de"]),
        C("cerveza en la fiesta", "пиво на вечеринке", t="D", x=["a"]),
    ]),
    E("correr", ("бегал|бегала", "бегали"), [
        C(t="HD"),
        C("en el parque", "в парке", t="DW", x=["a", "la"]),
        C("por el parque", "по парку", t="D", x=["a", "la"]),
        C("mucho", pre="много", t="DW", k="yq"),
        C("con Pedro", "с Педро", t="D", x=["de"]),
        C("cinco kilómetros", "пять километров", v=PROBEZHAL, t="D", k="yq"),
        C("diez kilómetros", "десять километров", v=PROBEZHAL, t="D", k="yq"),
        C("dos kilómetros", "два километра", v=PROBEZHAL, t="D", k="yq"),
        C("tres kilómetros", "три километра", v=PROBEZHAL, t="D", k="yq"),
        C("hasta el parque", "до парка", v=BEZHAL, t="D", topics=H, x=["desde", "por"], k="yq"),
        C("hasta la estación", "до вокзала", v=BEZHAL, t="D", topics=H, x=["desde", "por"], k="yq"),
        C("hasta casa", "до дома", v=BEZHAL, t="D", topics=H, x=["desde", "en"], k="yq"),
        C("hasta la plaza", "до площади", v=BEZHAL, t="D", topics=H, x=["desde", "por"], k="yq"),
        C("desde casa hasta el parque", "от дома до парка", v=BEZHAL, t="D", topics=H, x=["en", "por"], k="yq"),
        C("desde el parque hasta casa", "от парка до дома", v=BEZHAL, t="D", topics=H, x=["en", "por"], k="yq"),
        C("desde la plaza hasta el hotel", "от площади до отеля", v=BEZHAL, topics=H, x=["en", "por"], k="yq"),
    ]),
    E("aprender", ("выучил|выучила", "выучили"), [
        C("biología", "биологию", v=IZUCHAL, t="Y"),
        C("física", "физику", v=IZUCHAL, t="Y"),
        C("química", "химию", v=IZUCHAL, t="Y"),
        C("biología en la universidad", "биологию в университете", v=IZUCHAL, t="Y", x=["a"]),
        C("español", "испанский", t="WY", x=["inglés"]),
        C("inglés", "английский", t="WY", x=["español"]),
        C("español en Madrid", "испанский в Мадриде", t="Y", x=["a"]),
        C("inglés en Inglaterra", "английский в Англии", t="Y", x=["a"]),
        C("el poema de memoria", "стихотворение наизусть", t="D", x=["la", "en"]),
        C("dos poemas de memoria", "два стихотворения наизусть", t="D", x=["en", "del"], k="yq"),
        C("mucho", pre="многому", v=NAUCHILSYA, t="WY", k="yq"),
    ]),
    E("romper", ("сломал|сломала", "сломали"), [
        C("el ordenador", "компьютер", t="DW", x=["la"]),
        C("la ventana", "окно", v=RAZBIL, t="HD", x=["el"]),
        C("la taza", "чашку", v=RAZBIL, t="HD", x=["el"]),
        C("un vaso", "стакан", v=RAZBIL, t="HD", x=["una"], k="yq"),
        C("la silla", "стул", t="DW", x=["el"]),
        C("la mesa", "стол", t="DW", x=["el"]),
        C("el coche", "машину", t="DW", x=["la"]),
        C("la televisión", "телевизор", t="DW", x=["el"]),
        C("la puerta", "дверь", t="DW", x=["el"]),
        C("la pulsera", "браслет", t="DW", x=["el"]),
        C("nada", pre="ничего", t="D", k="n"),
        C("el ordenador de Pedro", "компьютер Педро", t="D", x=["del"]),
        C("la taza de María", "чашку Марии", v=RAZBIL, t="D", x=["del"]),
    ]),
    E("coger", ("взял|взяла", "взяли"), [
        C("las llaves", "ключи", t="HD", x=["los"]),
        C("el dinero", "деньги", t="HD", x=["los"]),
        C("el autobús", "на автобус", v=SEL, t="HD", x=["al", "en"]),
        C("el monedero", "кошелёк", t="HD", x=["la"]),
        C("la maleta", "чемодан", t="HD", x=["el"]),
        C("el paquete", "посылку", t="HD", x=["la"]),
        C("el libro", "книгу", t="HD", x=["la"]),
        C("el coche", "машину", t="DW", x=["la"]),
        C("las llaves del coche", "ключи от машины", t="HD", x=["de", "los"]),
        C("el dinero de Pedro", "деньги Педро", t="D", x=["del", "los"]),
        C("nada", pre="ничего", t="D", k="n"),
    ], pres=["cojo", "coges", "coge", "cogemos", "cogéis", "cogen"]),
    E("recoger", ("забрал|забрала", "забрали"), [
        C("el paquete", "посылку", t="HD", x=["la"]),
        C("la maleta", "чемодан", t="HD", x=["el"]),
        C("las llaves", "ключи", t="HD", x=["los"]),
        C("las cartas", "письма", t="D", x=["los"]),
        *people("acc", ["María", "niño", "niños", "Ana"], t="HD"),
        C("a Ana en la estación", "Анну на вокзале", t="D", topics=A, x=["de", "al"]),
        C("al niño en el colegio", "ребёнка из школы", t="D", topics=A, x=["a", "de"]),
        C("a los niños en el parque", "детей из парка", t="D", topics=A, x=["al", "de"]),
    ], pres=["recojo", "recoges", "recoge", "recogemos", "recogéis", "recogen"]),
    E("prometer", ("обещал|обещала", "обещали"), [
        C("ayudar", "помочь", t="DW", x=["a", "@ayudar"]),
        C("volver", "вернуться", t="DW", x=["a", "@volver"]),
        C("llamar", "позвонить", t="HD", x=["a", "@llamar"]),
        C("escribir", "написать", t="DW", x=["a", "@escribir"]),
        C("pagar", "заплатить", t="DW", x=["a", "@pagar"]),
        C("volver a las diez", "вернуться в десять", t="D", x=["en", "la"]),
        C("ayudar a María", "помочь Марии", t="D", topics=A, x=["de", "@ayudar"]),
        C("llamar a Pedro", "позвонить Педро", t="D", topics=A, x=["de", "@llamar"]),
        C("nada", pre="ничего", t="D", k="n"),
        C(cl="lo", pre=("это", "этого")),
    ]),
    E("comprender", ("понял|поняла", "поняли"), [
        C("todo", pre="всё", t="D", k="yq", x=["nada"]),
        C("la situación", "ситуацию", t="DW", x=["el"]),
        C("el poema", "стихотворение", t="D", x=["la"]),
    ], n=20),
    E("vender", ("продал|продала", "продали"), [
        C("el coche", "машину", t="WY", x=["la"]),
        C("la casa", "дом", t="WY", x=["el"]),
        C("el piso", "квартиру", t="WY", x=["la"]),
        C("el ordenador", "компьютер", t="DW", x=["la"]),
        C("el anillo", "кольцо", t="DW", x=["la"]),
        C("la pulsera", "браслет", t="DW", x=["el"]),
        C("los libros", "книги", t="DW", x=["las"]),
        C("el sofá", "диван", t="DW", x=["la"]),
        C("nada", pre="ничего", t="D", k="n"),
        C("el coche de Pedro", "машину Педро", t="W", x=["del"]),
        C("la casa en el campo", "дом в деревне", t="Y", x=["a", "del"]),
    ]),
    E("esconder", ("спрятал|спрятала", "спрятали"), [
        C("el dinero", "деньги", t="HD", x=["los"]),
        C("las llaves", "ключи", t="HD", x=["los"]),
        C("el monedero", "кошелёк", t="HD", x=["la"]),
        C("la carta", "письмо", t="D", x=["el"]),
        C("el anillo", "кольцо", t="D", x=["la"]),
        C("el paquete", "посылку", t="D", x=["la"]),
        C("el dinero en casa", "деньги дома", t="D", x=["los", "a"]),
        C("las llaves en el coche", "ключи в машине", t="D", x=["a", "los"]),
        C("el dinero en el armario", "деньги в шкафу", t="D", x=["los", "a"]),
        C("nada", pre="ничего", t="D", k="n"),
    ]),
    E("vivir", ("жил|жила", "жили"), [
        C("en Madrid", "в Мадриде", t="Y", x=["a", "de"]),
        C("en Inglaterra", "в Англии", t="Y", x=["a", "de"]),
        C("en Argentina", "в Аргентине", t="Y", x=["a", "de"]),
        C("en Barcelona", "в Барселоне", t="Y", x=["a", "de"]),
        C("en Sevilla", "в Севилье", t="Y", x=["a", "de"]),
        C("en el campo", "в деревне", t="Y", x=["a", "la"]),
        C("aquí", "здесь", t="Y", x=["allí"]),
        C("en un piso", "в квартире", t="Y", x=["a", "una"]),
        C("con María", "с Марией", t="Y", x=["de"]),
        *years([("hasta 2001", "до 2001 года"), ("desde 1995 hasta 2001", "с 1995 по 2001 год")],
               before=("en Madrid", "в Мадриде")),
        *years([("hasta 2010", "до 2010 года"), ("desde 2001 hasta 2005", "с 2001 по 2005 год")],
               before=("en Inglaterra", "в Англии")),
        *years([("hasta 2005", "до 2005 года"), ("desde 2005 hasta 2010", "с 2005 по 2010 год")],
               before=("en Argentina", "в Аргентине")),
        *years([("hasta 2019", "до 2019 года"), ("desde 2010 hasta 2019", "с 2010 по 2019 год")],
               before=("aquí", "здесь")),
        C("en Barcelona hasta el año pasado", "в Барселоне до прошлого года", topics=H, x=["desde", "pasada"], k="yq"),
        C("en Sevilla hasta el verano pasado", "в Севилье до прошлого лета", topics=H, x=["desde", "pasada"], k="yq"),
    ]),
    E("escribir", ("написал|написала", "написали"), [
        C("una carta", "письмо", t="HDW", x=["un"], k="yq"),
        C("la carta", "письмо", t="HD", x=["el"], k="n"),
        C("un poema", "стихотворение", t="DW", x=["una"], k="yq"),
        C("el poema", "стихотворение", t="DW", x=["la"], k="n"),
        C("una novela", "роман", t="Y", x=["un"], k="yq"),
        C("un libro", "книгу", t="Y", x=["una"], k="yq"),
        C("dos cartas", "два письма", t="D", k="yq"),
        C("la carta en español", "письмо по-испански", t="D", x=["el", "de"]),
        *people("dat", ["María", "Pedro"], t="HD", x=["con"]),
        C("una carta a Ana", "письмо Анне", t="D", topics=A, x=["de", "un"], k="yq"),
        C("nada", pre="ничего", t="D", k="n"),
        C("mucho", pre="много", v=PISAL, t="WY", k="yq"),
        *hours([("hasta las diez", "до десяти")], v=PISAL),
    ]),
    E("recibir", ("получил|получила", "получили"), [
        C("un paquete", "посылку", t="DW", x=["una"], k="y"),
        C("el paquete", "посылку", t="DW", x=["la"], k="nq"),
        C("una carta", "письмо", t="DW", x=["un"], k="y"),
        C("la carta", "письмо", t="DW", x=["el"], k="nq"),
        C("el dinero", "деньги", t="DW", x=["los"]),
        C("dos paquetes", "две посылки", t="DW", k="yq"),
        C("las cartas", "письма", t="DW", x=["los"]),
        C("una carta de María", "письмо от Марии", t="DW", x=["del", "un"], k="yq"),
        C("un paquete de Argentina", "посылку из Аргентины", t="W", x=["del", "una"], k="yq"),
        C("nada", pre="ничего", t="DW", k="n"),
    ]),
    E("cumplir", SDERZHAL, [
        C("la promesa", "обещание", t="DWY", x=["el"]),
    ], n=12),
    E("abrir", ("открыл|открыла", "открыли"), [
        C("la ventana", "окно", t="H", x=["el"]),
        C("la puerta", "дверь", t="H", x=["el"]),
        C("la maleta", "чемодан", t="HD", x=["el"]),
        C("el paquete", "посылку", t="HD", x=["la"]),
        C("la carta", "письмо", t="HD", x=["el"]),
        C("el frigorífico", "холодильник", t="H", x=["la"]),
        C("el armario", "шкаф", t="H", x=["la"]),
        C("la tienda", "магазин", t="D", x=["el"]),
        C("la tienda a las nueve", "магазин в девять", x=["el", "en"]),
        C("el bar a las ocho", "бар в восемь", x=["la", "en"]),
    ]),
    E("admitir", ("признал|признала", "признали"), [
        C("el error", "ошибку", t="D", x=["la"]),
        C("todo", pre="всё", t="D", k="yq", x=["nada"]),
        C("nada", pre="ничего", t="D", k="n"),
    ], n=15),
    E("decidir", ("решил|решила", "решили"), [
        C("cambiar de trabajo", "сменить работу", t="WY", x=["a", "@cambiar"], k="yq"),
        C("volver", "вернуться", t="DW", x=["a", "@volver"], k="yq"),
        C("vender el coche", "продать машину", t="WY", x=["a", "@vender"], k="yq"),
        C("vivir en Madrid", "жить в Мадриде", t="Y", x=["a", "@vivir"], k="yq"),
        C("estudiar biología", "изучать биологию", t="Y", x=["a", "@estudiar"], k="yq"),
        C("dejar de fumar", "бросить курить", t="WY", x=["a", "@dejar"], k="yq"),
        C("aprender español", "выучить испанский", t="Y", x=["a", "@aprender"], k="yq"),
        C("comprar una casa", "купить дом", t="Y", x=["a", "un"], k="yq"),
        C("alquilar un piso", "снять квартиру", t="WY", x=["a", "una"], k="yq"),
        C("esperar", "подождать", t="H", x=["a", "@esperar"], k="yq"),
        C("escribir a María", "написать Марии", t="D", topics=A, x=["de", "@escribir"], k="yq"),
        C("llamar al doctor", "позвонить врачу", t="H", topics=A, x=["el", "@llamar"], k="yq"),
        C("nada", pre="ничего", t="D", k="n"),
    ]),
    E("describir", ("описал|описала", "описали"), [
        C("la situación", "ситуацию", t="D", x=["el"]),
        C("la casa", "дом", t="D", x=["el"]),
        C("el coche", "машину", t="D", x=["la"]),
        C("el hotel", "отель", t="DW", x=["la"]),
        C("la ciudad", "город", t="DW", x=["el"]),
        C("el piso", "квартиру", t="D", x=["la"]),
        C("el barrio", "район", t="DW", x=["la"]),
        C("el concierto", "концерт", t="D", x=["la"]),
        C("la fiesta", "вечеринку", t="D", x=["el"]),
        C("todo", pre="всё", t="D", k="yq", x=["nada"]),
    ]),
    E("volver", ("вернулся|вернулась", "вернулись"), [
        C(t="HD"),
        C("a casa", "домой", t="HD", x=["en", "de"]),
        C("a Madrid", "в Мадрид", t="DW", x=["en", "de"]),
        C("a España", "в Испанию", t="WY", x=["en", "de"]),
        C("de Argentina", "из Аргентины", t="DWY", x=["a", "en"]),
        C("de Inglaterra", "из Англии", t="DWY", x=["a", "en"]),
        C("del trabajo", "с работы", t="HD", x=["de", "al"]),
        C("de la fiesta", "с вечеринки", t="HD", x=["del", "a"]),
        C("del concierto", "с концерта", t="HD", x=["de", "al"]),
        C("al hotel", "в отель", t="HD", x=["en", "del"]),
        C("a casa a las diez", "домой в десять", x=["en", "la"]),
        C("a las ocho", "в восемь", x=["la", "en"]),
    ], pres=["vuelvo", "vuelves", "vuelve", "volvemos", "volvéis", "vuelven"]),
    E("perder", ("потерял|потеряла", "потеряли"), [
        C("el monedero", "кошелёк", t="HD", x=["la"]),
        C("la maleta", "чемодан", t="DW", x=["el"]),
        C("las llaves", "ключи", t="HD", x=["los"]),
        C("el dinero", "деньги", t="DW", x=["los"]),
        C("el paquete", "посылку", t="DW", x=["la"]),
        C("la cadena", "цепочку", t="DW", x=["el"]),
        C("el anillo", "кольцо", t="DW", x=["la"]),
        C("la pulsera", "браслет", t="DW", x=["el"]),
        C("los pendientes", "серьги", t="DW", x=["las"]),
        C("el autobús", "на автобус", v=OPOZDAL, t="HD", x=["al", "la"]),
        C("mucho dinero", "много денег", t="WY", x=["mucha"], k="yq"),
        C("nada", pre="ничего", t="D", k="n"),
        C("las llaves del coche", "ключи от машины", t="HD", x=["de", "los"]),
        C("el monedero en el autobús", "кошелёк в автобусе", t="D", x=["a", "la"], k="yq"),
    ], pres=["pierdo", "pierdes", "pierde", "perdemos", "perdéis", "pierden"]),
    E("entender", ("понял|поняла", "поняли"), [
        C("nada", pre="ничего", t="D", k="n"),
        *people("acc", ["María", "Pedro", "Ana", "Juan", "niño", "niños", "profesor", "doctor", "camarero"], t="HD"),
        C("al profesor de español", "преподавателя испанского", t="D", topics=A, x=["el", "a"]),
    ], pres=["entiendo", "entiendes", "entiende", "entendemos", "entendéis", "entienden"]),
    E("conocer", ("познакомился|познакомилась", "познакомились"), [
        *people("ins", ["María", "Pedro", "Ana", "Juan", "Carlos", "Elena", "profesor", "doctor"], t="WY", x=["con"]),
        C("a María en la fiesta", "с Марией на вечеринке", t="DW", topics=A, x=["con", "de"]),
        C("a Pedro en Madrid", "с Педро в Мадриде", t="WY", topics=A, x=["con", "de"]),
        C("a Ana en la universidad", "с Анной в университете", t="Y", topics=A, x=["con", "de"]),
        C("a Juan en el concierto", "с Хуаном на концерте", t="DW", topics=A, x=["con", "de"]),
    ], pres=["conozco", "conoces", "conoce", "conocemos", "conocéis", "conocen"]),
    E("ofrecer", ("предложил|предложила", "предложили"), [
        C("un café", "кофе", t="H", x=["una"], k="yq"),
        C("dinero", "деньги", t="D"),
        C("un trabajo", "работу", t="WY", x=["una"], k="yq"),
        C("una taza de café", "чашку кофе", t="H", x=["un", "del"], k="yq"),
        C("mucho dinero", "много денег", t="W", x=["mucha"], k="yq"),
        C("un café a María", "Марии кофе", t="H", topics=A, x=["de", "una"], k="yq"),
        C("un trabajo a Pedro", "Педро работу", t="WY", topics=A, x=["de", "una"], k="yq"),
        C("nada", pre="ничего", t="D", k="n"),
    ], pres=["ofrezco", "ofreces", "ofrece", "ofrecemos", "ofrecéis", "ofrecen"], n=24),
    E("salir", ("вышел|вышла", "вышли"), [
        C("de casa", "из дома", t="HD", x=["en", "a"]),
        C("de casa a las ocho", "из дома в восемь", x=["en", "la"]),
        C("del hotel", "из отеля", t="HD", x=["de", "al"]),
        C("del hotel a las nueve", "из отеля в девять", x=["de", "la"]),
        C("de la tienda", "из магазина", t="H", x=["del", "a"]),
        C("del banco", "из банка", t="H", x=["de", "al"]),
        C("del supermercado", "из супермаркета", t="H", x=["de", "al"]),
        C("del restaurante", "из ресторана", t="H", x=["de", "al"]),
        C("del parque", "из парка", t="H", x=["de", "al"]),
        C("a las ocho", "в восемь", x=["la", "en"]),
        C("a las siete", "в семь", x=["la", "en"]),
    ], pres=["salgo", "sales", "sale", "salimos", "salís", "salen"]),
    # leyó, creyó, vi, vio
    E("leer", PROCHITAL, [
        C("la carta", "письмо", t="HD", x=["el"]),
        C("el libro", "книгу", t="DW", x=["la"]),
        C("el poema", "стихотворение", t="D", x=["la"]),
        C("la novela", "роман", t="DW", x=["el"]),
        C("las noticias", "новости", v=CHITAL, t="D", x=["los"]),
        C("nada", pre="ничего", v=CHITAL, t="D", k="n"),
        C("mucho", pre="много", v=CHITAL, t="WY", k="yq"),
        C("dos libros", "две книги", t="W", k="yq"),
        C("la carta de María", "письмо Марии", t="D", x=["del", "el"]),
        C("el poema en español", "стихотворение по-испански", t="D", x=["de", "la"]),
        C("el libro hasta el final", "книгу до конца", t="D", topics=H, x=["desde", "la"], k="yq"),
        C("la novela hasta el final", "роман до конца", t="D", topics=H, x=["desde", "el"], k="yq"),
        C("hasta el final", "до конца", v=DOCHITAL, t="D", topics=H, x=["desde", "la"]),
        *hours([
            ("hasta las diez", "до десяти"),
            ("hasta la una", "до часа"),
            ("desde las ocho hasta las diez", "с восьми до десяти"),
        ], v=CHITAL),
    ], rounds=2),
    E("creer", ("поверил|поверила", "поверили"), [
        *people("dat", ["María", "Pedro", "Ana", "Juan", "niño", "doctor", "profesor"], t="D"),
        C(cl="lo", pre="этому", t="A"),
        C(cl="me", pre="мне", t="A", skip={"yo", "nosotros", "nosotras"}),
        C(cl="te", pre="тебе", t="A", skip={"tú", "vosotros", "vosotras", "usted", "ustedes"}),
        C("nada", pre="ничему", t="D", k="n"),
        C("todo", pre="всему", t="D", k="yq", x=["nada"]),
        C("las noticias", "новостям", t="D", x=["los"]),
    ], rounds=2),
    E("ver", ("видел|видела", "видели"), [
        *people("acc", ["María", "Pedro", "Ana", "Juan", "niño", "niños", "profesor", "doctor", "camarero"], t="HD"),
        C("a María en el parque", "Марию в парке", t="D", topics=A, x=["de", "al"]),
        C("al niño en el parque", "ребёнка в парке", t="D", topics=A, x=["a", "de"]),
        C("a Pedro en la fiesta", "Педро на вечеринке", t="D", topics=A, x=["de", "con"]),
        C("a Juan en el concierto", "Хуана на концерте", t="D", topics=A, x=["de", "con"]),
        C("el coche", "машину", t="HD", topics=A, x=["al", "a"]),
        C("la casa", "дом", t="D", topics=A, x=["a", "el"]),
        C("el coche de Pedro", "машину Педро", t="D", topics=A, x=["al", "a"]),
        C("la casa de María", "дом Марии", t="DW", topics=A, x=["a", "del"]),
        C("el concierto", "концерт", v=SMOTREL, t="D", topics=A, x=["al", "a"]),
        C("las noticias", "новости", v=SMOTREL, t="HD", x=["los"]),
        C("la televisión", "телевизор", v=SMOTREL, t="HD", x=["el"]),
        C("la catedral", "собор", t="WY", topics=A, x=["a", "el"]),
        C("nada", pre="ничего", t="D", k="n"),
        C("todo", pre="всё", t="D", k="yq", x=["nada"]),
    ], pres=["veo", "ves", "ve", "vemos", "veis", "ven"], past=["vi", "viste", "vio", "vimos", "visteis", "vieron"],
        rounds=2),
    # Глаголы на -ar из прошлых уроков: a перед человеком и hasta.
    E("esperar", ("ждал|ждала", "ждали"), [
        *people("acc", ["María", "Pedro", "Ana", "Juan", "niños", "doctor", "profesor", "camarero"], t="HD"),
        C("a María dos horas", "Марию два часа", t="D", topics=A, x=["de", "al"], k="yq"),
        C("a Pedro una hora", "Педро час", t="D", topics=A, x=["de", "un"], k="yq"),
        C("a Ana en la estación", "Анну на вокзале", t="HD", topics=A, x=["de", "al"]),
        C("al doctor en el hospital", "врача в больнице", t="HD", topics=A, x=["a", "de"]),
        C("el paquete", "посылку", t="DW", topics=A, x=["al", "a"]),
        C("la carta", "письмо", t="DW", topics=A, x=["a", "el"]),
        C("el autobús", "автобус", t="H", topics=A, x=["al", "a"]),
        *hours([
            ("hasta las diez", "до десяти"),
            ("hasta la una", "до часа"),
            ("desde las ocho hasta las diez", "с восьми до десяти"),
        ]),
        C("a María hasta las nueve", "Марию до девяти", t="D", topics=A + H, x=["desde", "de"], k="yq"),
        C("a los niños hasta las cinco", "детей до пяти", t="D", topics=A + H, x=["desde", "al"], k="yq"),
    ], rounds=2),
    E("llamar", ("позвонил|позвонила", "позвонили"), [
        *people("dat", ["María", "Pedro", "Ana", "Juan", "niños", "profesor", "doctor"], t="HD", x=["con"]),
        C("al camarero", "официанта", v=POZVAL, t="H", topics=A, x=["el", "a"]),
        C("a María a las diez", "Марии в десять", topics=A, x=["de", "la"]),
        C("a Pedro a la una", "Педро в час", topics=A, x=["de", "las"]),
    ]),
    E("ayudar", ("помог|помогла", "помогли"), [
        *people("dat", ["María", "Pedro", "Ana", "Juan", "niño", "niños", "profesor"], t="DW", x=["con"]),
        C("a María con los deberes", "Марии с домашней работой", t="D", topics=A, x=["de", "al"]),
        C("al niño con los deberes", "ребёнку с домашней работой", t="D", topics=A, x=["el", "de"]),
    ]),
    E("buscar", ("искал|искала", "искали"), [
        *people("acc", ["María", "Pedro", "niño", "niños", "camarero"], t="HD"),
        C("a María en el parque", "Марию в парке", t="D", topics=A, x=["de", "al"]),
        C("las llaves", "ключи", t="HD", topics=A, x=["a", "los"]),
        C("el monedero", "кошелёк", t="HD", topics=A, x=["al", "a"]),
        C("la maleta", "чемодан", t="HD", topics=A, x=["a", "el"]),
    ]),
    E("escuchar", ("слушал|слушала", "слушали"), [
        *people("acc", ["María", "profesor", "doctor", "niños"], t="HD"),
        C("las noticias", "новости", t="HD", topics=A, x=["a", "los"]),
        C("música", "музыку", t="D", topics=A, x=["a"]),
        C("el concierto", "концерт", t="D", topics=A, x=["al", "a"]),
    ], n=26),
    E("dejar", ("оставил|оставила", "оставили"), [
        C("al niño en casa", "ребёнка дома", t="HD", topics=A, x=["el", "a"]),
        C("a los niños en casa", "детей дома", t="HD", topics=A, x=["al", "de"]),
        C("a los niños con María", "детей с Марией", t="D", topics=A, x=["al", "de"]),
        C("al niño con Ana", "ребёнка с Анной", t="D", topics=A, x=["el", "de"]),
        C("el coche en casa", "машину дома", t="HD", topics=A, x=["al", "a"]),
        C("las llaves en casa", "ключи дома", t="HD", topics=A, x=["a", "los"]),
    ], n=24),
    E("trabajar", ("работал|работала", "работали"), [
        *hours([
            ("hasta las diez", "до десяти"),
            ("hasta las ocho", "до восьми"),
            ("hasta la una", "до часа"),
            ("desde las nueve hasta las seis", "с девяти до шести"),
            ("desde las ocho hasta las cinco", "с восьми до пяти"),
            ("desde la una hasta las siete", "с часа до семи"),
        ]),
        *years([("hasta 2010", "до 2010 года"), ("desde 2001 hasta 2005", "с 2001 по 2005 год")],
               before=("en Madrid", "в Мадриде")),
        *years([("hasta 2019", "до 2019 года")], before=("en el banco", "в банке")),
        *years([("desde 2010 hasta 2019", "с 2010 по 2019 год")], before=("en un hotel", "в отеле")),
        C("en el hospital hasta el año pasado", "в больнице до прошлого года", topics=H,
          x=["desde", "pasada"], k="yq"),
    ]),
    E("estudiar", ZANIMALSYA, [
        *hours([
            ("hasta las diez", "до десяти"),
            ("hasta la una", "до часа"),
            ("desde las ocho hasta las diez", "с восьми до десяти"),
            ("desde las cinco hasta las nueve", "с пяти до девяти"),
        ]),
        *years([("hasta 2005", "до 2005 года")], v=UCHILSYA, before=("en Madrid", "в Мадриде")),
        *years([("hasta 2010", "до 2010 года")], v=UCHILSYA, before=("en la universidad", "в университете")),
        *years([("desde 2001 hasta 2005", "с 2001 по 2005 год")], v=UCHILSYA, before=("en Inglaterra", "в Англии")),
        *years([("desde 2005 hasta 2010", "с 2005 по 2010 год")], v=UCHILSYA,
               before=("en la universidad", "в университете")),
    ]),
    E("fumar", ("курил|курила", "курили"), [
        *years([
            ("hasta 2010", "до 2010 года"),
            ("hasta 2019", "до 2019 года"),
            ("hasta 2001", "до 2001 года"),
            ("desde 1995 hasta 2005", "с 1995 по 2005 год"),
            ("desde 2001 hasta 2010", "с 2001 по 2010 год"),
            ("desde 2005 hasta 2019", "с 2005 по 2019 год"),
        ]),
        C("hasta el año pasado", "до прошлого года", topics=H, x=["desde", "pasada"], k="yq"),
        C("hasta el verano pasado", "до прошлого лета", topics=H, x=["desde", "pasada"], k="yq"),
        C("hasta el mes pasado", "до прошлого месяца", topics=H, x=["desde", "pasada"], k="yq"),
    ]),
    E("bailar", ("танцевал|танцевала", "танцевали"), [
        *hours([
            ("hasta la una", "до часа"),
            ("hasta las dos", "до двух"),
            ("hasta las tres", "до трёх"),
            ("desde las diez hasta la una", "с десяти до часа"),
        ]),
        C("salsa hasta las dos", "сальсу до двух", t="D", topics=H, x=["desde", "la"], k="yq"),
        C("en la fiesta hasta la una", "на вечеринке до часа", t="D", topics=H, x=["desde", "las"], k="yq"),
    ], n=18),
]
BY_KEY = {e["key"]: e for e in ENTRIES}
# «Жил»: только el año pasado, прошлым летом, en 2010 — с «hace dos años» прошедшее звучит странно.
for _c in BY_KEY["vivir"]["comps"]:
    _c["nh"] = True

# Глаголы на -ar, нужные только в вопросах «сколько».
AUX = {
    "comprar": E("comprar", ("купил|купила", "купили"), []),
    "enviar": E("enviar", ("отправил|отправила", "отправили"), [],
                pres=["envío", "envías", "envía", "enviamos", "enviáis", "envían"]),
    "alquilar": E("alquilar", ("снял|сняла", "сняли"), []),
    "pagar": E("pagar", ("заплатил|заплатила", "заплатили"), []),
}

# «Мы …?» в прошедшем звучит естественно только так: «Мы получили посылку?», «Мы потеряли ключи?»
WE_ASK = {"recibir", "perder", "vender", "recoger"}

# Вопросы с вопросительным словом: (слово, по-русски, глагол, дополнение, темы, с «no»).
WH = [
    ("qué", "Что", "comer", C(t="D"), [], False),
    ("qué", "Что", "beber", C(t="D"), [], False),
    ("qué", "Что", "ver", C(t="D"), [], False),
    ("qué", "Что", "leer", C(v=CHITAL, t="DW"), [], False),
    ("qué", "Что", "escribir", C(t="D"), [], False),
    ("qué", "Что", "perder", C(t="D"), [], False),
    ("qué", "Что", "vender", C(t="W"), [], False),
    ("qué", "Что", "recibir", C(t="D"), [], False),
    ("qué", "Что", "romper", C(t="D"), [], False),
    ("qué", "Что", "decidir", C(), [], False),
    ("qué", "Что", "prometer", C(), [], False),
    ("qué", "Что", "aprender", C("de memoria", "наизусть", x=["en"]), [], False),
    ("qué", "Что", "esconder", C("en el armario", "в шкафу", x=["a"]), [], False),
    ("dónde", "Где", "vivir", C(t="Y"), [], False),
    ("dónde", "Где", "comer", C(t="D"), [], False),
    ("dónde", "Где", "perder", C("el monedero", "кошелёк", x=["la"]), [], False),
    ("dónde", "Где", "esconder", C("el dinero", "деньги", x=["los"]), [], False),
    ("dónde", "Где", "aprender", C("español", "испанский"), [], False),
    ("dónde", "Где", "conocer", C("a María", "с Марией", x=["con"]), A, False),
    ("dónde", "Где", "ver", C("a Pedro", "Педро", x=["de"]), A, False),
    ("dónde", "Где", "dejar", C("al niño", "ребёнка", x=["el"]), A, False),
    ("dónde", "Где", "vivir", C("hasta 2005", "до 2005 года", x=["desde"]), H, False),
    ("dónde", "Где", "trabajar", C("hasta 2010", "до 2010 года", x=["desde"]), H, False),
    ("cuándo", "Когда", "volver", C(), [], False),
    ("cuándo", "Когда", "volver", C("de Argentina", "из Аргентины", x=["a"]), [], False),
    ("cuándo", "Когда", "vender", C("el coche", "машину", x=["la"]), [], False),
    ("cuándo", "Когда", "recibir", C("el paquete", "посылку", x=["la"]), [], False),
    ("cuándo", "Когда", "conocer", C("a Ana", "с Анной", x=["con"]), A, False),
    ("cuándo", "Когда", "ver", C("a Juan", "Хуана", x=["de"]), A, False),
    ("cuándo", "Когда", "salir", C("de casa", "из дома", x=["en"]), [], False),
    ("cuándo", "Когда", "escribir", C("la carta", "письмо", x=["el"]), [], False),
    ("cuándo", "Когда", "decidir", C("cambiar de trabajo", "сменить работу", x=["a"]), [], False),
    ("cuándo", "Когда", "perder", C("las llaves", "ключи", x=["los"]), [], False),
    ("cuándo", "Когда", "leer", C("el libro", "книгу", x=["la"]), [], False),
    ("por qué", "Почему", "comer", C(), [], True),
    ("por qué", "Почему", "beber", C(), [], True),
    ("por qué", "Почему", "volver", C(), [], True),
    ("por qué", "Почему", "vender", C("la casa", "дом", x=["el"]), [], False),
    ("por qué", "Почему", "abrir", C("la ventana", "окно", x=["el"]), [], False),
    ("por qué", "Почему", "romper", C("la taza", "чашку", v=RAZBIL, x=["el"]), [], False),
    ("por qué", "Почему", "leer", C("la carta", "письмо", x=["el"]), [], True),
    ("por qué", "Почему", "salir", C("de casa", "из дома", x=["en"]), [], False),
    ("por qué", "Почему", "decidir", C("volver", "вернуться", x=["a"]), [], False),
    ("por qué", "Почему", "llamar", C("a María", "Марии", x=["de"]), A, True),
    ("por qué", "Почему", "esperar", C("a Pedro", "Педро", x=["de"]), A, True),
    ("por qué", "Почему", "creer", C("a Juan", "Хуану", x=["de"]), A, True),
    ("a qué hora", "Во сколько", "volver", C("a casa", "домой", x=["en"]), [], False),
    ("a qué hora", "Во сколько", "salir", C("de casa", "из дома", x=["en"]), [], False),
    ("a qué hora", "Во сколько", "salir", C("del hotel", "из отеля", x=["de"]), [], False),
    ("a qué hora", "Во сколько", "comer", C(v=OBEDAL, t="D"), [], False),
    ("a quién", "Кого", "ver", C(t="D"), A, False),
    ("a quién", "Кого", "ver", C("en la fiesta", "на вечеринке", x=["en"]), A, False),
    ("a quién", "Кого", "esperar", C(t="H"), A, False),
    ("a quién", "Кого", "buscar", C(), A, False),
    ("a quién", "Кого", "recoger", C("en la estación", "на вокзале"), A, False),
    ("a quién", "Кому", "llamar", C(t="H"), A, False),
    ("a quién", "Кому", "ayudar", C(), A, False),
    ("a quién", "Кому", "escribir", C(t="D"), A, False),
    ("a quién", "Кому", "creer", C(), A, False),
    ("a quién", "С кем", "conocer", C("en la fiesta", "на вечеринке", x=["con"]), A, False),
    ("a quién", "С кем", "conocer", C("en Madrid", "в Мадриде", x=["con"]), A, False),
    ("hasta qué hora", "До скольки", "trabajar", C(t="A"), H, False),
    ("hasta qué hora", "До скольки", "estudiar", C(t="A"), H, False),
    ("hasta qué hora", "До скольки", "leer", C(v=CHITAL, t="A"), H, False),
    ("hasta qué hora", "До скольки", "esperar", C(), H, False),
    ("hasta qué hora", "До скольки", "bailar", C("en la fiesta", "на вечеринке", x=["a"]), H, False),
    ("hasta qué año", "До какого года", "vivir", C("en Madrid", "в Мадриде", x=["a"]), H, False),
    ("hasta qué año", "До какого года", "vivir", C("en Inglaterra", "в Англии", x=["a"]), H, False),
    ("hasta qué año", "До какого года", "trabajar", C("en el banco", "в банке", x=["a"]), H, False),
    ("hasta qué año", "До какого года", "estudiar", C("en la universidad", "в университете", v=UCHILSYA),
     H, False),
    ("hasta qué año", "До какого года", "fumar", C(), H, False),
]
WH_X = {
    "qué": ["quién", "dónde"], "dónde": ["cuándo", "qué"], "cuándo": ["dónde", "qué"],
    "por qué": ["porque"], "a qué hora": ["en", "las"], "a quién": ["qué", "de"],
    "hasta qué hora": ["desde", "a"], "hasta qué año": ["desde", "en"], "quién": ["qué"],
}
WH_WHO = ["tú", "usted", "ellos", "vosotros", "ella", "tú", "ustedes", "él", "ellas", "vosotras"]
# После вопросительного слова местоимение ставят после глагола (у tú и vosotros его нет).
PRON_AFTER = {"él", "ella", "usted", "ellos", "ellas", "ustedes", "vosotras"}

# «Кто …?»: (глагол, дополнение, с «no», темы).
QUIEN = [
    ("romper", C("la ventana", "окно", v=RAZBIL, x=["el"]), False, []),
    ("abrir", C("la puerta", "дверь", x=["el"]), False, []),
    ("comer", C("el pan", "хлеб", v=SYEL, x=["la"]), False, []),
    ("beber", C("la cerveza", "пиво", v=VYPIL, x=["el"]), False, []),
    ("escribir", C("la carta", "письмо", x=["el"]), False, []),
    ("leer", C("la carta", "письмо", x=["el"]), False, []),
    ("ver", C("al niño", "ребёнка", x=["el"]), False, A),
    ("ver", C("el concierto", "концерт", v=SMOTREL, x=["al"]), False, A),
    ("perder", C("las llaves", "ключи", x=["los"]), False, []),
    ("recibir", C("el paquete", "посылку", x=["la"]), False, []),
    ("esconder", C("el dinero", "деньги", x=["los"]), False, []),
    ("vender", C("el coche", "машину", x=["la"]), False, []),
    ("volver", C(), True, []),
    ("entender", C(), True, []),
    ("ayudar", C("a María", "Марии", x=["de"]), False, A),
    ("esperar", C("a Ana", "Анну", x=["de"]), False, A),
    ("llamar", C("al doctor", "врачу", x=["el"]), False, A),
]

# «Сколько»: (cuánto + существительное, по-русски, глагол, русский глагол, дополнение, его перевод,
# шкалы времени, ещё темы).
CUANTO = [
    ("cuánto dinero", "Сколько денег", "perder", None, "", "", "DW", []),
    ("cuánto dinero", "Сколько денег", "recibir", None, "", "", "W", []),
    ("cuánto dinero", "Сколько денег", "esconder", None, "", "", "", []),
    ("cuánto dinero", "Сколько денег", "esconder", None, "en el armario", "в шкафу", "", []),
    ("cuánto dinero", "Сколько денег", "coger", None, "", "", "", []),
    ("cuánto dinero", "Сколько денег", "ofrecer", None, "", "", "", []),
    ("cuánta agua", "Сколько воды", "beber", VYPIL, "", "", "D", []),
    ("cuánta leche", "Сколько молока", "beber", VYPIL, "", "", "D", []),
    ("cuánta leche", "Сколько молока", "comprar", None, "", "", "D", []),
    ("cuánta cerveza", "Сколько пива", "beber", VYPIL, "", "", "D", []),
    ("cuánta cerveza", "Сколько пива", "comprar", None, "", "", "", []),
    ("cuánto café", "Сколько кофе", "beber", VYPIL, "", "", "D", []),
    ("cuánto vino", "Сколько вина", "beber", VYPIL, "", "", "D", []),
    ("cuánta carne", "Сколько мяса", "comer", SYEL, "", "", "D", []),
    ("cuánta carne", "Сколько мяса", "comprar", None, "", "", "", []),
    ("cuánto pan", "Сколько хлеба", "comer", SYEL, "", "", "", []),
    ("cuánto pan", "Сколько хлеба", "comprar", None, "", "", "D", []),
    ("cuántos kilómetros", "Сколько километров", "correr", PROBEZHAL, "", "", "D", []),
    ("cuántos kilómetros", "Сколько километров", "correr", PROBEZHAL, "en el parque", "в парке", "", []),
    ("cuántos libros", "Сколько книг", "leer", None, "", "", "Y", []),
    ("cuántos libros", "Сколько книг", "vender", None, "", "", "W", []),
    ("cuántos libros", "Сколько книг", "comprar", None, "", "", "", []),
    ("cuántos libros", "Сколько книг", "escribir", None, "", "", "", []),
    ("cuántos poemas", "Сколько стихотворений", "aprender", None, "de memoria", "наизусть", "", []),
    ("cuántos poemas", "Сколько стихотворений", "escribir", None, "", "", "Y", []),
    ("cuántos poemas", "Сколько стихотворений", "leer", None, "", "", "", []),
    ("cuántos paquetes", "Сколько посылок", "recibir", None, "", "", "W", []),
    ("cuántos paquetes", "Сколько посылок", "abrir", None, "", "", "", []),
    ("cuántos paquetes", "Сколько посылок", "enviar", None, "", "", "W", []),
    ("cuántos paquetes", "Сколько посылок", "recoger", None, "", "", "", []),
    ("cuántas cartas", "Сколько писем", "escribir", None, "", "", "D", []),
    ("cuántas cartas", "Сколько писем", "recibir", None, "", "", "W", []),
    ("cuántas cartas", "Сколько писем", "leer", None, "", "", "", []),
    ("cuántas cartas", "Сколько писем", "enviar", None, "", "", "D", []),
    ("cuántas maletas", "Сколько чемоданов", "abrir", None, "", "", "", []),
    ("cuántas maletas", "Сколько чемоданов", "perder", None, "", "", "", []),
    ("cuántas maletas", "Сколько чемоданов", "coger", None, "", "", "", []),
    ("cuántas maletas", "Сколько чемоданов", "recoger", None, "", "", "", []),
    ("cuántas tazas de café", "Сколько чашек кофе", "beber", VYPIL, "", "", "D", []),
    ("cuántos vasos de agua", "Сколько стаканов воды", "beber", VYPIL, "", "", "D", []),
    ("cuántas novelas", "Сколько романов", "leer", None, "", "", "Y", []),
    ("cuántas novelas", "Сколько романов", "escribir", None, "", "", "", []),
    ("cuántos coches", "Сколько машин", "vender", None, "", "", "Y", []),
    ("cuántas pulseras", "Сколько браслетов", "comprar", None, "", "", "", []),
    ("cuántas habitaciones", "Сколько комнат", "alquilar", None, "", "", "", []),
    ("cuántos años", "Сколько лет", "vivir", None, "en Madrid", "в Мадриде", "", []),
    ("cuántos años", "Сколько лет", "vivir", None, "en Argentina", "в Аргентине", "", []),
    ("cuántos años", "Сколько лет", "trabajar", None, "en el banco", "в банке", "", []),
    ("cuántos años", "Сколько лет", "trabajar", None, "en el hospital", "в больнице", "", []),
    ("cuántos años", "Сколько лет", "estudiar", UCHILSYA, "en la universidad", "в университете", "", []),
    ("cuántos años", "Сколько лет", "fumar", None, "", "", "", []),
    ("cuántos días", "Сколько дней", "vivir", None, "en el hotel", "в отеле", "", []),
    ("cuántos días", "Сколько дней", "esperar", None, "el paquete", "посылку", "", []),
    ("cuántas horas", "Сколько часов", "trabajar", None, "", "", "D", []),
    ("cuántas horas", "Сколько часов", "esperar", None, "", "", "D", []),
    ("cuántas horas", "Сколько часов", "esperar", None, "a María", "Марию", "", A),
    ("cuántas horas", "Сколько часов", "estudiar", ZANIMALSYA, "", "", "D", []),
    ("cuántas semanas", "Сколько недель", "vivir", None, "en Madrid", "в Мадриде", "", []),
    ("cuántos meses", "Сколько месяцев", "trabajar", None, "en Inglaterra", "в Англии", "", []),
    ("cuántos meses", "Сколько месяцев", "vivir", None, "en Argentina", "в Аргентине", "", []),
    ("cuánto", "Сколько", "pagar", None, "", "", "D", []),
    ("cuánto", "Сколько", "pagar", None, "por el hotel", "за отель", "", []),
    ("cuánto", "Сколько", "pagar", None, "por el coche", "за машину", "", []),
    ("cuánto", "Сколько", "comer", SYEL, "", "", "", []),
    ("cuánto", "Сколько", "beber", VYPIL, "", "", "D", []),
    ("cuánto", "Сколько", "correr", PROBEZHAL, "", "", "D", []),
    ("cuánto", "Сколько", "trabajar", None, "", "", "D", []),
    ("cuánto", "Сколько", "esperar", None, "", "", "", []),
    ("cuánto", "Сколько", "perder", None, "", "", "", []),
    ("cuánto", "Сколько", "leer", None, "", "", "", []),
    ("cuánto", "Сколько", "estudiar", ZANIMALSYA, "", "", "D", []),
]
CUANTO_X = {
    "cuánto": ["cuántos", "cuánta"], "cuánta": ["cuánto", "cuántas"],
    "cuántos": ["cuántas", "cuánto"], "cuántas": ["cuántos", "cuánta"],
}
CUANTO_WHO = ["tú", "usted", "ellos", "vosotros", "ella", "ustedes", "él", "vosotras", "ellas", "tú", "nosotros",
              "usted"]

# «Сколько стоил …?»: (вещь, по-русски, род по-русски: m f n pl).
THINGS = [
    ("el coche", "машина", "f"), ("la casa", "дом", "m"), ("el piso", "квартира", "f"),
    ("el hotel", "отель", "m"), ("la maleta", "чемодан", "m"), ("el monedero", "кошелёк", "m"),
    ("el anillo", "кольцо", "n"), ("la pulsera", "браслет", "m"), ("los pendientes", "серьги", "pl"),
    ("la cadena", "цепочка", "f"), ("el sofá", "диван", "m"), ("los libros", "книги", "pl"),
    ("la habitación", "комната", "f"), ("la novela", "роман", "m"), ("el ordenador", "компьютер", "m"),
]
COSTAR = {"m": "стоил", "f": "стоила", "n": "стоило", "pl": "стоили"}

# Подлежащее-существительное: (подлежащее, по-русски, лицо, глагол, дополнение).
SUBJ = [
    ("el niño", "Ребёнок", "él", "romper", C("la ventana", "окно", v=RAZBIL, x=["la"], t="D")),
    ("el niño", "Ребёнок", "él", "romper", C("la taza", "чашку", v=RAZBIL, x=["un"], t="H")),
    ("el niño", "Ребёнок", "él", "beber", C("la leche", "молоко", v=VYPIL, x=["el"], t="H")),
    ("el niño", "Ребёнок", "él", "perder", C("las llaves", "ключи", x=["los"], t="D")),
    ("el niño", "Ребёнок", "él", "volver", C("a casa", "домой", x=["en"], t="H")),
    ("el niño", "Ребёнок", "él", "leer", C("el libro", "книгу", x=["la"], t="D")),
    ("el niño", "Ребёнок", "él", "comer", C("el pan", "хлеб", v=SYEL, x=["la"], t="H")),
    ("los niños", "Дети", "ellos", "ver", C("el concierto", "концерт", v=SMOTREL, x=["al"], t="D")),
    ("los niños", "Дети", "ellos", "aprender", C("el poema de memoria", "стихотворение наизусть", x=["la"])),
    ("los niños", "Дети", "ellos", "volver", C("del colegio", "из школы", x=["de"], t="H")),
    ("los niños", "Дети", "ellos", "comer", C("en casa", "дома", x=["a"], t="D")),
    ("los niños", "Дети", "ellos", "romper", C("la ventana", "окно", v=RAZBIL, x=["el"], t="D")),
    ("María", "Мария", "ella", "vender", C("el coche", "машину", x=["la"], t="WY")),
    ("María", "Мария", "ella", "conocer", C("a Pedro", "с Педро", x=["con"], t="Y")),
    ("María", "Мария", "ella", "recibir", C("el paquete", "посылку", x=["la"], t="D")),
    ("María", "Мария", "ella", "abrir", C("la maleta", "чемодан", x=["el"], t="H")),
    ("Pedro", "Педро", "él", "perder", C("el monedero", "кошелёк", x=["la"], t="D")),
    ("Pedro", "Педро", "él", "leer", C("la carta", "письмо", x=["el"], t="D")),
    ("Pedro", "Педро", "él", "ver", C("a Ana", "Анну", x=["de"], t="D")),
    ("Pedro", "Педро", "él", "escribir", C("el poema", "стихотворение", x=["la"], t="D")),
    ("el profesor", "Преподаватель", "él", "leer", C("el poema", "стихотворение", x=["la"], t="D")),
    ("el profesor", "Преподаватель", "él", "describir", C("la situación", "ситуацию", x=["el"])),
    ("el profesor", "Преподаватель", "él", "ayudar", C("al niño", "ребёнку", x=["a"])),
    ("el camarero", "Официант", "él", "abrir", C("la puerta", "дверь", x=["la"])),
    ("el camarero", "Официант", "él", "romper", C("un vaso", "стакан", v=RAZBIL, x=["una"], k="yq")),
    ("el doctor", "Врач", "él", "ver", C("al niño", "ребёнка", x=["a"], t="D")),
    ("el doctor", "Врач", "él", "volver", C("al hospital", "в больницу", x=["en"], t="H")),
    ("Ana", "Анна", "ella", "creer", C("a Juan", "Хуану", x=["de"])),
    ("Ana", "Анна", "ella", "salir", C("de casa", "из дома", x=["en"], t="H")),
    ("Juan", "Хуан", "él", "esperar", C("a María", "Марию", x=["de"], t="H")),
]
for _s in SUBJ:
    if _s[3] in ("ver", "creer", "ayudar", "esperar", "conocer") and _s[4]["es"].startswith(("a ", "al ")):
        _s[4]["topics"] = A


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
    """Слово времени по шкалам; A — только ayer, anteayer; nohace — без «hace …»."""
    pool = [
        t for t in TIMES
        if (t[2] in scales or ("A" in scales and t[0] in ("ayer", "anteayer")))
        and len(t[0].split()) <= room and not (nohace and t[0].startswith("hace"))
    ]
    if not pool:
        return None
    scale = rng.choice(sorted({t[2] for t in pool}))
    pool = [t for t in pool if t[2] == scale]
    return rng.choices(pool, weights=[t[4] for t in pool])[0]


def resolve(x, who):
    """«@volver» → volví / volvió… (форма того же лица)."""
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
    """Две формы глагола: путаница лиц и настоящее время (comí → comió, como);
    у leer, creer, ver — иногда ошибка письма (leió, creieron, vió)."""
    f = PERSONS[who]["form"]
    past, pres = e["past"], e["pres"]
    right = past[f]
    ar = e["inf"].endswith("ar")
    if who == "usted":
        cands = [past[1], pres[2], past[5]]
    elif who == "ustedes":
        cands = [past[4], pres[5], past[2]]
    else:
        cands = {
            0: [past[2], pres[0], past[1]],
            1: [past[2], pres[1], past[4]],
            2: [pres[0], past[0], pres[2]] if ar else [past[0], pres[2], past[5]],
            3: [past[5], pres[3], past[4], past[2]],
            4: [past[5], pres[4], past[3]],
            5: [past[3], past[2], pres[5]],
        }[f]
    cands = [x for x in uniq(cands) if x != right]
    first, rest = cands[0], cands[1:]
    bad = MISSPELL.get(e["inf"], {}).get(f)
    if bad and rng.random() < 0.7:
        return [bad, first]
    return [first, rng.choice(rest)]


# ---------- Фразы ----------

def conj_phrase(e, who, kind, c, rng):
    """«[когда] кто [no] [lo] глагол [дополнение] [когда]» и русская фраза."""
    p = PERSONS[who]
    form = e["past"][p["form"]]
    neg, q = kind == "n", kind == "q"
    comp = c["es"].split()
    cl = [c["cl"]] if c["cl"] else []
    core = [who] + (["no"] if neg else []) + cl + [form] + comp
    # «в девять», «до десяти» в дополнении: день ставим в начало («Вчера я читал до десяти»),
    # а в вопросе слово времени не добавляем.
    clock = bool(CLOCK.search(c["es"]))
    # С «не» — без «час назад», «два дня назад»: «Вчера я не видел Марию».
    scales = c["t"].replace("H", "") if neg else c["t"]
    when = None
    if scales and not (clock and q):
        chance = 0.7 if not comp else 0.4
        if rng.random() < chance:
            when = pick_time(scales, rng, MAX_WORDS - len(core), nohace=c["nh"] or neg)
    tw = when[0].split() if when else []
    first = bool(when) and not q and (clock or rng.random() < 0.55)
    words = tw + core if first else core + tw
    alts = []
    if when:
        alts.append(core + tw if first else tw + core)
    if q and who in ("usted", "ustedes"):
        alts.append((["no"] if neg else []) + cl + [form, who] + comp + tw)

    v = c["v"] or e["ru"]
    pre = c["pre"]
    if isinstance(pre, tuple):
        pre = pre[1] if neg else pre[0]
    ru_core = [p["ru"], pre, "не" if neg else None, ru_verb(v, who, rng), c["ru"]]
    if when:
        ru_words = [when[1]] + ru_core if first else ru_core + [when[1]]
    else:
        ru_words = ru_core

    vt = verb_traps(e, who, rng)
    topical = [rng.choice(when[3])] if when else []
    xs = [resolve(x, who) for x in c["x"]]
    topical += xs[:1]
    tail = xs[1:]
    rng.shuffle(tail)
    if TWIN.get(who):
        tail.insert(0, TWIN[who])
    pt = pronoun_trap(who, rng, exclude={w.lower() for w in words})
    if pt:
        tail.append(pt)
    if not neg and rng.random() < 0.3:
        tail.append("no")
    extra = finish(words, comp, vt + topical + tail)
    topics = e["topics"] + c["topics"]
    if not topics:
        raise SystemExit(f"фраза без темы урока: {e['inf']} {c['es']!r}")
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
        got = []
        i = 0
        for _ in range(e["rounds"]):
            for who in WHO:
                for kind in "ynq":
                    if who == "yo" and kind == "q":
                        continue
                    if kind == "q" and who in ("nosotros", "nosotras") and e["key"] not in WE_ASK:
                        continue
                    for step in range(len(comps)):
                        c = comps[(i + step) % len(comps)]
                        if kind not in c["k"] or who in c["skip"]:
                            continue
                        if kind == "q" and who in ("nosotros", "nosotras") and not (c["es"] or c["cl"]):
                            continue
                        i += step + 1
                        got.append(conj_phrase(e, who, kind, c, rng))
                        break
        if e["n"] and len(got) > e["n"]:
            keep = sorted(rng.sample(range(len(got)), e["n"]))
            got = [got[j] for j in keep]
        out += got
    return out


def wh_phrase(head, head_ru, e, who, c, neg, topics, rng, head_x, nohace=False):
    """¿Dónde perdió usted el monedero? — Где Вы потеряли кошелёк?
    ¿Cuántos kilómetros corriste ayer? — Сколько километров ты пробежал вчера?"""
    p = PERSONS[who] if who else None
    form = e["past"][p["form"] if p else 2]
    comp = c["es"].split()
    head_w = head.split()
    after = who in PRON_AFTER
    when = None
    room = MAX_WORDS - len(head_w) - neg - 1 - len(comp) - (1 if after else 0)
    scales = c["t"].replace("H", "") if neg else c["t"]
    if scales and rng.random() < 0.5:
        when = pick_time(scales, rng, room, nohace=nohace or neg or c["nh"])
    tw = when[0].split() if when else []
    neg_w = ["no"] if neg else []
    if after:
        words = head_w + neg_w + [form, who] + comp + tw
        alts = [head_w + [who] + neg_w + [form] + comp + tw]
    else:
        words = head_w + neg_w + [form] + comp + tw
        alts = []
    v = c["v"] or e["ru"]
    ru_words = [head_ru, p["ru"] if p else None, c["pre"], "не" if neg else None, ru_verb(v, who, rng), c["ru"]]
    if when:
        ru_words.append(when[1])
    vt = verb_traps(e, who or "él", rng)
    traps = vt + head_x[:1] + ([rng.choice(when[3])] if when else [])
    traps += [resolve(x, who) for x in c["x"]] + head_x[1:]
    if after and TWIN.get(who):
        traps.append(TWIN[who])
    extra = finish(words, comp, traps)
    all_topics = e["topics"] + list(topics) + c["topics"]
    if not all_topics:
        raise SystemExit(f"вопрос без темы урока: {head} {e['inf']}")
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
        for _ in range(3):
            who = WH_WHO[k % len(WH_WHO)]
            k += 1
            out.append(wh_phrase(wh, wh_ru, e, who, c, neg, topics, rng, WH_X[wh]))
    for key, c, neg, topics in QUIEN:
        out.append(wh_phrase("quién", "Кто", BY_KEY[key], None, c, neg, topics, rng, WH_X["quién"]))
    return out


def gen_cuanto(rng):
    out = []
    k = 0
    for head, head_ru, key, v, tail, tail_ru, t, topics in CUANTO:
        e = BY_KEY.get(key) or AUX[key]
        c = C(tail, tail_ru, t=t, v=v)
        hx = CUANTO_X[head.split()[0]]
        for _ in range(2):
            who = CUANTO_WHO[k % len(CUANTO_WHO)]
            k += 1
            out.append(wh_phrase(head, head_ru, e, who, c, False, ["cuanto"] + topics, rng, hx, nohace=True))
    return out


def gen_costar(rng):
    """¿Cuánto costó el ordenador? — Сколько стоил компьютер?"""
    past = preterite("costar")
    pres = ["cuesto", "cuestas", "cuesta", "costamos", "costáis", "cuestan"]
    out = []
    for es, ru, g in THINGS:
        art, noun = es.split()
        plural = art in ("los", "las")
        who = {"el": "él", "la": "ella", "los": "ellos", "las": "ellas"}[art]
        form = past[5 if plural else 2]
        other = past[2 if plural else 5]
        wrong_art = {"el": "la", "la": "el", "los": "las", "las": "los"}[art]
        words = ["cuánto", form, art, noun]
        traps = [rng.choice(["cuántos", "cuánta"]), pres[5 if plural else 2], other, wrong_art]
        out.append(P(
            ru_sent(["Сколько", COSTAR[g], ru], True), sent(words, True), finish(words, [], traps),
            who=who, verb="costar", topics=["cuanto"],
        ))
    return out


def gen_subj(rng):
    """El niño rompió la ventana. — Ребёнок разбил окно."""
    out = []
    pairs = ["yn", "yq", "nq"]
    for j, (subj, subj_ru, who, key, c) in enumerate(SUBJ):
        e = BY_KEY[key]
        form = e["past"][PERSONS[who]["form"]]
        s = subj.split()
        comp = c["es"].split()
        kinds = [k for k in pairs[j % len(pairs)] if k in c["k"]] or ["y"]
        for kind in kinds:
            neg, q = kind == "n", kind == "q"
            core = s + (["no"] if neg else []) + [form] + comp
            scales = c["t"].replace("H", "") if neg else c["t"]
            when = None
            if scales and rng.random() < 0.4:
                when = pick_time(scales, rng, MAX_WORDS - len(core), nohace=neg)
            tw = when[0].split() if when else []
            first = bool(when) and not q and rng.random() < 0.6
            words = tw + core if first else core + tw
            alts = []
            if when:
                alts.append(core + tw if first else tw + core)
            if q:
                alts.append((["no"] if neg else []) + [form] + s + comp + tw)
            v = c["v"] or e["ru"]
            ru_core = [subj_ru, c["pre"], "не" if neg else None, ru_verb(v, who, rng), c["ru"]]
            if when:
                ru_words = [when[1]] + ru_core if first else ru_core + [when[1]]
            else:
                ru_words = ru_core
            # «El niño rompieron», «Los niños rompió» — число глагола по подлежащему.
            number = e["past"][5 if PERSONS[who]["form"] == 2 else 2]
            traps = verb_traps(e, who, rng) + ([rng.choice(when[3])] if when else [])
            traps += [resolve(x, who) for x in c["x"]] + [number] + ([] if neg else ["no"])
            out.append(P(
                ru_sent(ru_words, q), sent(words, q), finish(words, comp, traps),
                who=who, verb=e["inf"], topics=e["topics"] + c["topics"],
                alt=[sent(a, q) for a in alts],
            ))
    return out


def build() -> list[dict]:
    rng = random.Random(20261909)
    return gen_conj(rng) + gen_wh(rng) + gen_cuanto(rng) + gen_costar(rng) + gen_subj(rng)


if __name__ == "__main__":
    save(LESSON, build())
