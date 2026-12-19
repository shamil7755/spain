"""Урок 6: существительные и артикли, куда и откуда, где что находится (estar или hay), числа 1–10.

Глаголов в уроке мало, поэтому основа — шаблоны с существительными. У каждого слова записаны род,
множественное число и русские формы: банк — в банк — из банка — в банке — около банка — рядом с
банком — два банка — пять банков. Из них собираются фразы:
  куда и откуда:       Yo voy al banco. ¿Tú vienes de la plaza? Ellos vuelven a casa.
  где кто:             Nosotros estamos en el museo. Ella vive cerca del parque.
  где что (estar):     El libro está en la mesa. La farmacia está enfrente del hotel.
  что где есть (hay):  En la plaza hay una farmacia. Detrás del hotel hay un aparcamiento.
  сколько:             En la cocina hay cuatro sillas. Nosotros tenemos dos sillones.
  артикль и род:       Yo trabajo en un banco. Tú buscas una farmacia. Ella abre la ventana.

Русские предлоги места выбраны так, чтобы русская фраза задавала ответ однозначно (как в курсе):
  al lado de — около, cerca de — рядом с, lejos de — далеко от, enfrente de — напротив,
  detrás de — за, a la derecha de — справа от, a la izquierda de — слева от, entre — между.
«Недалеко от» не используем: в основных фразах так переведены и cerca de, и no está lejos de.
«Недалеко» без «от» — только no está lejos.

Ловушки не дают другого верного ответа: после предлога не предлагаем un/una (en un banco — тоже
правильно), к «a casa» не даём la, к hay не даём сразу está и el (это была бы другая верная фраза).

    python -I -X utf8 tools/practice_gen/lesson_06.py
"""
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import PERSONS, TWIN, WHO, P, cap, confused_forms, present, pronoun_trap, save  # noqa: E402

LESSON = 6

# ---------- Существительные ----------
# es, род, мн. ч., род русского слова, предлог «где / куда» (в или на), русские формы через «|»:
#   им. | вин. | род. | твор. | предл. (без предлога) | им. мн. | род. мн. | твор. мн.
# Метки: city — место в городе, room — комната, furn — мебель и вещи, inv — русское слово не
# склоняется (кафе, кино: мн. ч. по-русски не отличить — во мн. ч. такие слова не даём),
# one — одно на город (мэрия: без un и без чисел), car — туда едут (заправка).
NOUN_TABLE = """
banco        m bancos         m в  банк|банк|банка|банком|банке|банки|банков|банками city
museo        m museos         m в  музей|музей|музея|музеем|музее|музеи|музеев|музеями city
teatro       m teatros        m в  театр|театр|театра|театром|театре|театры|театров|театрами city
mercado      m mercados       m на рынок|рынок|рынка|рынком|рынке|рынки|рынков|рынками city
supermercado m supermercados  m в  супермаркет|супермаркет|супермаркета|супермаркетом|супермаркете|супермаркеты|супермаркетов|супермаркетами city
colegio      m colegios       f в  школа|школу|школы|школой|школе|школы|школ|школами city
ayuntamiento m ayuntamientos  f в  мэрия|мэрию|мэрии|мэрией|мэрии|мэрии|мэрий|мэриями city one
aparcamiento m aparcamientos  f на парковка|парковку|парковки|парковкой|парковке|парковки|парковок|парковками city
hotel        m hoteles        m в  отель|отель|отеля|отелем|отеле|отели|отелей|отелями city
hospital     m hospitales     f в  больница|больницу|больницы|больницей|больнице|больницы|больниц|больницами city
bar          m bares          m в  бар|бар|бара|баром|баре|бары|баров|барами city
parque       m parques        m в  парк|парк|парка|парком|парке|парки|парков|парками city
restaurante  m restaurantes   m в  ресторан|ресторан|ресторана|рестораном|ресторане|рестораны|ресторанов|ресторанами city
plaza        f plazas         f на площадь|площадь|площади|площадью|площади|площади|площадей|площадями city
cafetería    f cafeterías     n в  кафе|кафе|кафе|кафе|кафе|кафе|кафе|кафе city inv
farmacia     f farmacias      f в  аптека|аптеку|аптеки|аптекой|аптеке|аптеки|аптек|аптеками city
tienda       f tiendas        m в  магазин|магазин|магазина|магазином|магазине|магазины|магазинов|магазинами city
universidad  f universidades  m в  университет|университет|университета|университетом|университете|университеты|университетов|университетами city
estación     f estaciones     m на вокзал|вокзал|вокзала|вокзалом|вокзале|вокзалы|вокзалов|вокзалами city
gasolinera   f gasolineras    f на заправка|заправку|заправки|заправкой|заправке|заправки|заправок|заправками city car
catedral     f catedrales     m в  собор|собор|собора|собором|соборе|соборы|соборов|соборами city
cine         m cines          n в  кино|кино|кино|кино|кино|кино|кино|кино inv
ciudad       f ciudades       m в  город|город|города|городом|городе|города|городов|городами
casa         f casas          m в  дом|дом|дома|домом|доме|дома|домов|домами
habitación   f habitaciones   f в  комната|комнату|комнаты|комнатой|комнате|комнаты|комнат|комнатами room
cocina       f cocinas        f на кухня|кухню|кухни|кухней|кухне|кухни|кухонь|кухнями room
dormitorio   m dormitorios    f в  спальня|спальню|спальни|спальней|спальне|спальни|спален|спальнями room
salón        m salones        f в  гостиная|гостиную|гостиной|гостиной|гостиной|гостиные|гостиных|гостиными room
cama         f camas          f на кровать|кровать|кровати|кроватью|кровати|кровати|кроватей|кроватями furn
mesa         f mesas          m на стол|стол|стола|столом|столе|столы|столов|столами furn
silla        f sillas         m на стул|стул|стула|стулом|стуле|стулья|стульев|стульями furn
estantería   f estanterías    f на полка|полку|полки|полкой|полке|полки|полок|полками furn
mesilla      f mesillas       f на тумбочка|тумбочку|тумбочки|тумбочкой|тумбочке|тумбочки|тумбочек|тумбочками furn
televisión   f televisiones   m на телевизор|телевизор|телевизора|телевизором|телевизоре|телевизоры|телевизоров|телевизорами furn
ventana      f ventanas       n на окно|окно|окна|окном|окне|окна|окон|окнами furn
puerta       f puertas        f на дверь|дверь|двери|дверью|двери|двери|дверей|дверями furn
sofá         m sofás          m на диван|диван|дивана|диваном|диване|диваны|диванов|диванами furn
armario      m armarios       m в  шкаф|шкаф|шкафа|шкафом|шкафу|шкафы|шкафов|шкафами furn
frigorífico  m frigoríficos   m в  холодильник|холодильник|холодильника|холодильником|холодильнике|холодильники|холодильников|холодильниками furn
horno        m hornos         f на плита|плиту|плиты|плитой|плите|плиты|плит|плитами furn
sillón       m sillones       n в  кресло|кресло|кресла|креслом|кресле|кресла|кресел|креслами furn
libro        m libros         f на книга|книгу|книги|книгой|книге|книги|книг|книгами
"""


def _parse(table: str) -> dict:
    out = {}
    for line in table.strip().splitlines():
        es, g, pl, rg, prep, forms, *tags = line.split()
        nom, acc, gen, ins, loc, npl, gpl, ipl = forms.split("|")
        out[es] = dict(es=es, g=g, pl=pl, rg=rg, prep=prep, nom=nom, acc=acc, gen=gen, ins=ins, loc=loc,
                       npl=npl, gpl=gpl, ipl=ipl, tags=set(tags))
    return out


N = _parse(NOUN_TABLE)
CITY = [k for k, x in N.items() if "city" in x["tags"]]
ROOMS = [k for k, x in N.items() if "room" in x["tags"]]
FURN = [k for k, x in N.items() if "furn" in x["tags"]]

# Имена: подлежащее «он» или «она» (who), по-русски — как в курсе.
NAMES = {
    "Ana": ("Ана", "ella"), "María": ("Мария", "ella"), "Marta": ("Марта", "ella"), "Lucía": ("Люсия", "ella"),
    "Elena": ("Елена", "ella"), "Pedro": ("Педро", "él"), "Juan": ("Хуан", "él"), "Carlos": ("Карлос", "él"),
    "Pablo": ("Пабло", "él"), "Luis": ("Луис", "él"),
}

# Города: куда — где — откуда.
CITIES = [
    ("Madrid", "в Мадрид", "в Мадриде", "из Мадрида"),
    ("Barcelona", "в Барселону", "в Барселоне", "из Барселоны"),
    ("Valencia", "в Валенсию", "в Валенсии", "из Валенсии"),
    ("Sevilla", "в Севилью", "в Севилье", "из Севильи"),
    ("Málaga", "в Малагу", "в Малаге", "из Малаги"),
    ("Granada", "в Гранаду", "в Гранаде", "из Гранады"),
    ("Toledo", "в Толедо", "в Толедо", "из Толедо"),
]

# ---------- Глаголы: 6 испанских форм и 6 русских (я, ты, он/она, мы, вы/Вы, они) ----------
GO = ["иду", "идёшь", "идёт", "идём", "идёте", "идут"]
DRIVE = ["еду", "едешь", "едет", "едем", "едете", "едут"]
COME = ["прихожу", "приходишь", "приходит", "приходим", "приходите", "приходят"]
ARRIVE = ["приезжаю", "приезжаешь", "приезжает", "приезжаем", "приезжаете", "приезжают"]
VERBS = {
    "ir": (["voy", "vas", "va", "vamos", "vais", "van"], GO),
    "venir": (["vengo", "vienes", "viene", "venimos", "venís", "vienen"], GO),
    "llegar": (present("llegar"), COME),
    "volver": (["vuelvo", "vuelves", "vuelve", "volvemos", "volvéis", "vuelven"],
               ["возвращаюсь", "возвращаешься", "возвращается", "возвращаемся", "возвращаетесь", "возвращаются"]),
    "salir": (["salgo", "sales", "sale", "salimos", "salís", "salen"],
              ["выхожу", "выходишь", "выходит", "выходим", "выходите", "выходят"]),
    "estar": (["estoy", "estás", "está", "estamos", "estáis", "están"], None),
    "vivir": (present("vivir"), ["живу", "живёшь", "живёт", "живём", "живёте", "живут"]),
    "trabajar": (present("trabajar"), ["работаю", "работаешь", "работает", "работаем", "работаете", "работают"]),
    "buscar": (present("buscar"), ["ищу", "ищешь", "ищет", "ищем", "ищете", "ищут"]),
    "comprar": (present("comprar"), ["покупаю", "покупаешь", "покупает", "покупаем", "покупаете", "покупают"]),
    "tener": (["tengo", "tienes", "tiene", "tenemos", "tenéis", "tienen"], None),
    "abrir": (present("abrir"), ["открываю", "открываешь", "открывает", "открываем", "открываете", "открывают"]),
    "cerrar": (["cierro", "cierras", "cierra", "cerramos", "cerráis", "cierran"],
               ["закрываю", "закрываешь", "закрывает", "закрываем", "закрываете", "закрывают"]),
}
# «У кого» для tener: У меня есть диван.
HAVE = {
    "yo": "у меня", "tú": "у тебя", "él": "у него", "ella": "у неё", "usted": "у Вас", "nosotros": "у нас",
    "nosotras": "у нас", "vosotros": "у вас", "vosotras": "у вас", "ellos": "у них", "ellas": "у них",
    "ustedes": "у Вас",
}

NUM_ES = {1: "uno", 2: "dos", 3: "tres", 4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho", 9: "nueve", 10: "diez"}
NUM_RU = {2: "два", 3: "три", 4: "четыре", 5: "пять", 6: "шесть", 7: "семь", 8: "восемь", 9: "девять", 10: "десять"}

# Предлоги места: испанский без «de», русский, падеж, противоположный (ловушка), без дополнения.
PREP = {
    "lado": dict(es="al lado", ru="около", case="gen", opp="lejos", alone=None),
    "cerca": dict(es="cerca", ru="рядом с", case="ins", opp="lejos", alone="рядом"),
    "lejos": dict(es="lejos", ru="далеко от", case="gen", opp="cerca", alone="далеко"),
    "derecha": dict(es="a la derecha", ru="справа от", case="gen", opp="izquierda", alone="справа"),
    "izquierda": dict(es="a la izquierda", ru="слева от", case="gen", opp="derecha", alone="слева"),
    "enfrente": dict(es="enfrente", ru="напротив", case="gen", opp="detrás", alone="напротив"),
    "detrás": dict(es="detrás", ru="за", case="ins", opp="enfrente", alone="сзади"),
}

# ---------- Испанские формы ----------

def art(x: dict, d: bool = True, pl: bool = False, flip: bool = False) -> str:
    """el / la / los / las (d) или un / una / unos / unas; flip — другой род (для ловушки)."""
    m = (x["g"] == "m") != flip
    if d:
        return ("los" if m else "las") if pl else ("el" if m else "la")
    return ("unos" if m else "unas") if pl else ("un" if m else "una")


def word(x: dict, pl: bool = False) -> str:
    return x["pl"] if pl else x["es"]


def the(x: dict, pl: bool = False) -> str:
    return f"{art(x, True, pl)} {word(x, pl)}"


def a_(x: dict) -> str:
    return f"al {x['es']}" if x["g"] == "m" else f"a la {x['es']}"


def de_(x: dict) -> str:
    return f"del {x['es']}" if x["g"] == "m" else f"de la {x['es']}"


def en_(x: dict) -> str:
    return f"en {the(x)}"


def wrong_plural(x: dict) -> str:
    """Неверное мн. ч. для ловушки: sillónes, hotels; у слов на гласную — ед. ч. (libro)."""
    s = x["es"]
    if s.endswith("ón"):
        return s + "es"
    if x["pl"].endswith("es") and not s.endswith("e"):
        return s + "s"
    return s


# ---------- Русские формы ----------

def s_(w: str) -> str:
    """«с» или «со»: со школой, со столом, со спальней."""
    return "со" if re.match(r"[сзшж][бвгджзклмнпрстфхцчшщ]", w) else "с"


def ru_to(x: dict) -> str:
    return f"{x['prep']} {x['acc']}"


def ru_from(x: dict) -> str:
    return f"{'из' if x['prep'] == 'в' else 'с'} {x['gen']}"


def ru_at(x: dict) -> str:
    return f"{x['prep']} {x['loc']}"


def ru_prep(prep: str, x: dict, pl: bool = False) -> str:
    """«рядом с банком», «около банка», «за отелем»."""
    form = x["ipl"] if pl and PREP[prep]["case"] == "ins" else x[PREP[prep]["case"]]
    r = PREP[prep]["ru"]
    if r.endswith(" с"):
        r = r[:-1] + s_(form)
    return f"{r} {form}"


def ru_num(n: int, x: dict) -> str:
    w = "две" if n == 2 and x["rg"] == "f" else NUM_RU[n]
    return f"{w} {x['gen'] if n <= 4 else x['gpl']}"


def es_prep(prep: str, x: dict) -> str:
    """«cerca del banco», «a la derecha de la plaza»."""
    return f"{PREP[prep]['es']} {de_(x)}"


# ---------- Сборка фраз ----------

def sent(words: list, q: bool = False) -> str:
    body = cap(" ".join(words))
    return f"¿{body}?" if q else f"{body}."


def ru_sent(parts: list, q: bool = False) -> str:
    return cap(" ".join(p for p in parts if p)) + ("?" if q else ".")


def pick(rng: random.Random, answer: list, groups: list, limit: int = 4) -> tuple[list, list]:
    """Ловушки: из каждой группы [(слово, темы), …] — одно случайное слово, которого нет в ответе.
    Возвращает ловушки и темы, которые они тренируют."""
    ans = {w.lower() for w in answer}
    bad = unsafe_traps(answer, [w for g in groups for w, _ in g if w])
    extra, topics = [], []
    for g in groups:
        cands = [(w, t) for w, t in g if w and w.lower() not in ans and w not in extra and w not in bad]
        if not cands:
            continue
        w, t = rng.choice(cands)
        extra.append(w)
        topics += list(t)
        if len(extra) >= limit:
            break
    return extra, topics


def subject(who: str) -> tuple[str, str, str, str | None]:
    """(испанское подлежащее, русское, лицо глагола, подсказка)."""
    if who in PERSONS:
        p = PERSONS[who]
        return who, p["ru"], who, p.get("hint")
    ru, person = NAMES[who]
    return who, ru, person, None


def act(rng, who, verb, kind, tail_es, tail_ru, groups, topics, ru=None, pron=0.4, no_trap=0.12, ru_subj=None):
    """«Кто + (no) + глагол + хвост»: Yo voy al banco. — Я иду в банк.
    ru — русские формы глагола (иначе из VERBS; у estar русского глагола нет: «Я в банке»).
    groups — ловушки к хвосту (см. pick)."""
    es_subj, ru_s, person, hint = subject(who)
    forms, ru_default = VERBS[verb]
    ru_forms = ru_default if ru is None else ru
    p = PERSONS[person]
    f = forms[p["form"]]
    neg, q = kind in ("no", "qno"), kind in ("q", "qno")
    tail = tail_es.split()
    words = [es_subj] + (["no"] if neg else []) + [f] + tail
    alt = [sent((["no"] if neg else []) + [f, es_subj] + tail, True)] if q else None
    if ru_subj is not None:  # «У меня есть диван»: своё русское подлежащее, глагол уже в tail_ru
        ru_text = ru_sent([ru_subj, tail_ru], q)
    else:
        ru_text = ru_sent([ru_s, "не" if neg else "", ru_forms[p["ru_form"]] if ru_forms else "", tail_ru], q)
    ans = {w.lower() for w in words}
    conf = confused_forms(forms, person, 2, exclude=ans)
    vgroup = [(conf[0], []), (conf[0], [])] + [(c, []) for c in conf[1:]]
    extra, t = pick(rng, words, [vgroup] + groups)
    if who in PERSONS and len(extra) < 4 and rng.random() < pron:
        tw = TWIN.get(who) if rng.random() < 0.5 else None
        tw = tw or pronoun_trap(who, rng, exclude=ans | set(extra))
        if tw and tw not in extra and tw not in ans:
            extra.append(tw)
    if not neg and len(extra) < 4 and rng.random() < no_trap:
        extra.append("no")
    return P(ru_text, sent(words, q), extra, who=person, verb=verb, topics=list(topics) + t, hint=hint, alt=alt)


def wh(rng, who, verb, qw, tail_es, ru_q, tail_ru, groups, topics, ru=None, neg=False):
    """Вопрос с вопросительным словом: ¿Adónde va él? (alt ¿Adónde él va?) — Куда он идёт?"""
    p = PERSONS[who]
    forms, ru_default = VERBS[verb]
    ru_forms = ru_default if ru is None else ru
    f = forms[p["form"]]
    tail = tail_es.split()
    words = qw.split() + (["no"] if neg else []) + [f, who] + tail
    alt = [sent(qw.split() + [who] + (["no"] if neg else []) + [f] + tail, True)]
    ru_text = ru_sent([ru_q, p["ru"], "не" if neg else "", ru_forms[p["ru_form"]] if ru_forms else "", tail_ru], True)
    ans = {w.lower() for w in words}
    conf = confused_forms(forms, who, 2, exclude=ans)
    extra, t = pick(rng, words, [[(conf[0], [])], [(c, []) for c in conf[1:2]]] + groups)
    return P(ru_text, sent(words, True), extra, who=who, verb=verb, topics=list(topics) + t, hint=p.get("hint"), alt=alt)


def thing(rng, x, kind, tail_es, tail_ru, groups, topics, pl=False, alt_tail=False, hay_trap=True):
    """«Что + (no) + está + где»: El banco está cerca. — Банк рядом. who — по роду и числу."""
    subj = the(x, pl).split()
    v = "están" if pl else "está"
    neg, q = kind in ("no", "qno"), kind in ("q", "qno")
    tail = tail_es.split()
    words = subj + (["no"] if neg else []) + [v] + tail
    alt = None
    if q:
        alt = [sent((["no"] if neg else []) + [v] + subj + tail, True)]
        if alt_tail:
            alt.append(sent((["no"] if neg else []) + [v] + tail + subj, True))
    ru_text = ru_sent([x["npl"] if pl else x["nom"], "не" if neg else "", tail_ru], q)
    # К подлежащему: hay или неопределённый артикль (оба неверны с estar), другой род, число.
    g_hay = [("hay", ["hay"]), ("hay", ["hay"]), (art(x, False, pl), ["hay"])] if hay_trap else []
    g_gender = [(art(x, True, pl, flip=True), ["gender"])]
    # «Кафе», «кино» не склоняются: «Кафе на площади» читается и как множественное — están не даём.
    g_num = ([("está", ["plural"]), (wrong_plural(x), ["plural"])] if pl
             else [] if "inv" in x["tags"] else [("están", [])])
    extra, t = pick(rng, words, [g_hay] + groups + [g_gender + g_num])
    who = ("ellos" if x["g"] == "m" else "ellas") if pl else ("él" if x["g"] == "m" else "ella")
    return P(ru_text, sent(words, q), extra, who=who, verb="estar",
             topics=list(topics) + t + (["plural"] if pl else []), alt=alt)


# ---------- Хвосты «куда / откуда / где» с ловушками ----------

def tail_to(x):
    """al banco / a la plaza — в банк / на площадь."""
    if x["g"] == "m":
        return a_(x), [[("a", []), ("del", [])], [("la", ["gender"]), ("de", [])]], ["move", "aldel"]
    return a_(x), [[("al", ["gender"])], [("el", ["gender"]), ("de", [])]], ["move", "aldel", "gender"]


def tail_from(x):
    """del banco / de la plaza — из банка / с площади."""
    if x["g"] == "m":
        return de_(x), [[("de", []), ("al", [])], [("la", ["gender"])]], ["move", "aldel"]
    return de_(x), [[("del", ["gender"])], [("el", ["gender"]), ("al", [])]], ["move", "aldel", "gender"]


def tail_at(x):
    """en el banco / en la plaza — в банке / на площади."""
    if x["g"] == "m":
        return en_(x), [[("al", []), ("a", [])], [("la", ["gender"])]], ["place"]
    return en_(x), [[("el", ["gender"])], [("a", []), ("al", [])]], ["place"]


def tail_prep(prep, x):
    """cerca del banco — рядом с банком. Ловушки: de/del (слияние), противоположный предлог, род."""
    if x["g"] == "m":
        groups = [[("de", ["aldel"])], [(PREP[prep]["opp"], ["place"]), ("la", ["gender"])]]
        return es_prep(prep, x), ru_prep(prep, x), groups, ["place", "aldel"]
    groups = [[("del", ["aldel", "gender"])], [(PREP[prep]["opp"], ["place"]), ("el", ["gender"])]]
    return es_prep(prep, x), ru_prep(prep, x), groups, ["place"]


class Rot:
    """Бесконечная перетасованная череда: все варианты по разу, потом заново (лица и виды фраз).
    used — уже взятые для этого места варианты: их пропускаем, чтобы фраза не повторилась."""

    def __init__(self, items, rng):
        self.items, self.rng, self.buf = list(items), rng, []

    def __call__(self, used=()):
        for _ in range(len(self.items) * 2):
            if not self.buf:
                self.buf = self.items[:]
                self.rng.shuffle(self.buf)
            item = self.buf.pop()
            if item not in used:
                return item
        return item


def who_kinds(rng, subjects=WHO, kinds=("yes", "yes", "no", "q"), no_q=("yo",)):
    """Череда (лицо, вид фразы). no_q — лица без вопросов: «Я в банке?», «Мы в кафе?» — так не спрашивают."""
    items = [(w, k) for w in subjects for k in kinds if not (w in no_q and k.startswith("q"))]
    return Rot(items, rng)


NO_Q_WHERE = ("yo", "nosotros", "nosotras")  # где мы сами — не спрашиваем


def sample(rng, items, n):
    items = list(items)
    return rng.sample(items, min(n, len(items)))


# ---------- 1. Куда и откуда: ir, venir, llegar, volver, salir ----------

def build_move(rng) -> list:
    out = []
    names = list(NAMES)
    subj = WHO + names[:5]  # имена — пореже
    places = CITY + ["cine"]

    def go_ru(x, verb):
        car = "car" in x["tags"]
        if verb in ("ir", "venir"):
            return DRIVE if car else GO
        if verb == "llegar":
            return ARRIVE if x["es"] in ("hotel", "estación", "gasolinera") else COME
        return None

    plan = [  # глагол, куда/откуда, места, сколько фраз на место, виды фраз
        ("ir", "to", places + ROOMS, 4, ("yes", "yes", "no", "q")),
        # «Я не иду из банка» по-русски странно: venir — без отрицания.
        ("venir", "from", places, 3, ("yes", "yes", "q")),
        ("llegar", "to", [p for p in places if p != "cine"], 2, ("yes", "yes", "no", "q")),
        ("volver", "to", [p for p in places if p not in ("gasolinera", "aparcamiento")] + ROOMS, 2, ("yes", "yes", "no", "q")),
        ("volver", "from", [p for p in places if p not in ("gasolinera", "aparcamiento", "plaza")], 1, ("yes", "yes", "q")),
        ("salir", "from", [p for p in places if p not in ("gasolinera", "aparcamiento", "plaza", "mercado")] + ROOMS, 2,
         ("yes", "yes", "no", "q")),
    ]
    for verb, way, keys, k, kinds in plan:
        rot = who_kinds(rng, subj, kinds)
        for key in keys:
            x = N[key]
            used = set()
            for _ in range(k):
                who, kind = rot(used)
                used.add((who, kind))
                if way == "to":
                    es, groups, topics = tail_to(x)
                    ru_tail = ru_to(x)
                else:
                    es, groups, topics = tail_from(x)
                    ru_tail = ru_from(x)
                    if verb == "salir":  # выхожу из кухни, из вокзала (не «с»)
                        ru_tail = f"из {x['gen']}"
                out.append(act(rng, who, verb, kind, es, ru_tail, groups, topics, ru=go_ru(x, verb)))

    # Домой, из дома, дома: casa без артикля.
    home = [
        ("ir", "a casa", "домой", [[("al", []), ("el", [])]], None, 8),
        ("llegar", "a casa", "домой", [[("al", []), ("el", [])]], None, 8),
        ("volver", "a casa", "домой", [[("al", []), ("el", [])]], None, 8),
        ("salir", "de casa", "из дома", [[("del", []), ("el", [])]], None, 7),
        ("venir", "de casa", "из дома", [[("del", []), ("el", [])]], None, 4),
    ]
    for verb, es, ru_t, groups, ru, n in home:
        rot = who_kinds(rng, kinds=("yes", "yes", "q") if verb == "venir" else ("yes", "yes", "no", "q"))
        used = set()
        for _ in range(n):
            who, kind = rot(used)
            used.add((who, kind))
            out.append(act(rng, who, verb, kind, es, ru_t, groups, ["aldel", "move"], ru=ru))

    # Города: a Madrid, de Barcelona — без артикля.
    rot = who_kinds(rng)
    for city, to, at, frm in CITIES:
        for verb, es, ru_t, ru, groups in (
            ("ir", f"a {city}", to, DRIVE, [[("al", []), ("en", [])]]),
            ("venir", f"de {city}", frm, DRIVE, [[("del", []), ("en", [])]]),
            ("llegar", f"a {city}", to, ARRIVE, [[("al", []), ("en", [])]]),
        ):
            who, kind = rot()
            if verb == "venir" and kind == "no":
                kind = "yes"
            out.append(act(rng, who, verb, kind, es, ru_t, groups, ["move"], ru=ru))
    return out


def build_wh(rng) -> list:
    """¿Adónde vas? ¿De dónde viene ella? ¿Dónde estáis? ¿Cuándo llegas al hotel?"""
    out = []
    persons = [w for w in WHO if w != "yo"]
    for who in persons:
        out.append(wh(rng, who, "ir", "adónde", "", "куда", "", [[("qué", []), ("de", [])]], ["move"]))
        if who not in ("nosotros", "nosotras"):  # «Откуда мы идём?» — странный вопрос
            out.append(wh(rng, who, "venir", "de dónde", "", "откуда", "", [[("adónde", [])]], ["move"]))
        out.append(wh(rng, who, "estar", "dónde", "", "где", "", [[("hay", ["hay"]), ("es", [])]], ["hay"]))
    # Когда / почему + куда.
    rot = Rot(persons, rng)
    for key in sample(rng, CITY + ["cine"], 14):
        x = N[key]
        es, groups, topics = tail_to(x)
        who = rot()
        verb = rng.choice(["ir", "llegar", "volver"])
        ru = (DRIVE if "car" in x["tags"] else GO) if verb == "ir" else \
            (ARRIVE if x["es"] in ("hotel", "estación", "gasolinera") else COME) if verb == "llegar" else None
        out.append(wh(rng, who, verb, "cuándo", es, "когда", ru_to(x), groups, topics, ru=ru))
    for key in sample(rng, CITY, 10):
        x = N[key]
        es, groups, topics = tail_to(x)
        who = rot()
        out.append(wh(rng, who, "ir", "por qué", es, "почему", ru_to(x), groups + [[("porque", [])]], topics,
                      ru=DRIVE if "car" in x["tags"] else GO, neg=rng.random() < 0.5))
    for verb, ru_t in (("volver", "домой"), ("llegar", "домой")):
        for who in sample(rng, persons, 4):
            out.append(wh(rng, who, verb, "cuándo", "a casa", "когда", ru_t, [[("al", []), ("el", [])]], ["aldel", "move"]))
    return out


# ---------- 2. Где кто: estar en, estar / vivir / trabajar + предлог места ----------

def build_people(rng) -> list:
    out = []
    subj = WHO + list(NAMES)
    rot = who_kinds(rng, subj, no_q=NO_Q_WHERE)
    for key in [k for k in CITY if k not in ("aparcamiento", "gasolinera")] + ["cine"] + ROOMS:
        x = N[key]
        used = set()
        for _ in range(3):
            who, kind = rot(used)
            used.add((who, kind))
            es, groups, topics = tail_at(x)
            groups = groups + ([[("hay", ["hay"])]] if rng.random() < 0.3 else [])
            out.append(act(rng, who, "estar", kind, es, ru_at(x), groups, topics, pron=0.3))
    # дома
    rot = who_kinds(rng, no_q=NO_Q_WHERE)
    used = set()
    for _ in range(10):
        who, kind = rot(used)
        used.add((who, kind))
        out.append(act(rng, who, "estar", kind, "en casa", "дома", [[("el", []), ("a", [])], [("hay", ["hay"])]], ["aldel"]))
    # в Мадриде
    rot = who_kinds(rng, no_q=NO_Q_WHERE)
    for city, to, at, frm in CITIES:
        who, kind = rot()
        out.append(act(rng, who, "estar", kind, f"en {city}", at, [[("a", []), ("de", [])]], ["place"]))

    # estar / vivir / trabajar + предлог места: Estoy cerca del banco. Vivo enfrente de la catedral.
    town = CITY
    plan = [
        ("estar", ["lado", "cerca", "lejos", "enfrente"], 60),
        ("vivir", ["lado", "cerca", "lejos", "enfrente", "detrás"], 70),
        ("trabajar", ["lado", "cerca", "lejos", "enfrente"], 30),
    ]
    for verb, preps, n in plan:
        combos = [(p, k) for p in preps for k in town if not (verb != "estar" and k in ("aparcamiento", "gasolinera"))]
        rot = who_kinds(rng, subj, no_q=NO_Q_WHERE)
        for prep, key in sample(rng, combos, n):
            who, kind = rot()
            if kind == "no" and not neg_ok(prep):  # «не около», «не далеко от» — так не говорят
                kind = "yes"
            es, ru_t, groups, topics = tail_prep(prep, N[key])
            out.append(act(rng, who, verb, kind, es, ru_t, groups, topics, pron=0.3))
    return out


# ---------- 3. Род и артикль с глаголами: trabajar en un, buscar un, comprar, tener, abrir ----------

def build_articles(rng) -> list:
    out = []
    subj = WHO + list(NAMES)
    # Работаю в банке: в первый раз — un, una (так в теории урока).
    work = ["banco", "hospital", "hotel", "bar", "restaurante", "cafetería", "farmacia", "tienda", "supermercado",
            "museo", "teatro", "colegio", "universidad", "gasolinera", "mercado"]
    rot = who_kinds(rng, subj)
    for key in work:
        x = N[key]
        used = set()
        for _ in range(3):
            who, kind = rot(used)
            used.add((who, kind))
            es = f"en {art(x, False)} {x['es']}"
            groups = [[(art(x, False, flip=True), ["gender"])], [("al", []), ("a", [])]]
            out.append(act(rng, who, "trabajar", kind, es, ru_at(x), groups, ["gender"]))

    # Ищу аптеку (какую-нибудь): un, una.
    # Без отрицания: «No busco un hotel» или «No busco hotel» — тут уже тонкости.
    look = ["farmacia", "hotel", "banco", "restaurante", "bar", "cafetería", "tienda", "supermercado", "gasolinera",
            "aparcamiento", "hospital", "mercado", "sofá", "mesa", "silla", "cama", "armario", "estantería",
            "mesilla", "sillón", "televisión", "frigorífico"]
    rot = who_kinds(rng, subj, kinds=("yes", "yes", "q"))
    for key in look:
        x = N[key]
        used = set()
        for _ in range(2):
            who, kind = rot(used)
            used.add((who, kind))
            es = f"{art(x, False)} {x['es']}"
            g = [(art(x, False, flip=True), ["gender"])]
            g2 = [("uno", ["num"])] if x["g"] == "m" else [("unas", [])]
            out.append(act(rng, who, "buscar", kind, es, x["acc"], [g, g2], ["gender"]))
    # Ищу несколько кресел: unos, unas.
    rot = who_kinds(rng, subj, kinds=("yes", "yes", "q"))
    for key in ["sillón", "silla", "mesa", "estantería", "mesilla", "armario", "libro"]:
        x = N[key]
        who, kind = rot()
        es = f"{art(x, False, True)} {x['pl']}"
        groups = [[(art(x, False, True, flip=True), ["gender"])], [(x["es"], ["plural"])]]
        out.append(act(rng, who, "buscar", kind, es, f"несколько {x['gpl']}", groups, ["plural", "gender"]))

    # Покупаю диван; покупаем четыре стула; покупаю несколько стульев.
    buy = ["sofá", "mesa", "silla", "cama", "armario", "estantería", "mesilla", "sillón", "televisión",
           "frigorífico", "horno", "casa"]
    rot = who_kinds(rng, WHO, kinds=("yes", "yes", "q"))
    for key in buy:
        x = N[key]
        used = set()
        for _ in range(2):
            who, kind = rot(used)
            used.add((who, kind))
            es = f"{art(x, False)} {x['es']}"
            g = [(art(x, False, flip=True), ["gender"])]
            g2 = [("uno", ["num"])] if x["g"] == "m" else [("unos", [])]
            out.append(act(rng, who, "comprar", kind, es, x["acc"], [g, g2], ["gender"]))
    rot = who_kinds(rng, WHO, kinds=("yes", "yes", "q"))
    for key, lo, hi in [("silla", 2, 10), ("sillón", 2, 4), ("mesa", 2, 3), ("cama", 2, 4), ("mesilla", 2, 2),
                        ("estantería", 2, 6), ("armario", 2, 3), ("libro", 2, 10), ("sofá", 2, 2)]:
        x = N[key]
        for n in sample(rng, range(lo, hi + 1), 2):
            who, kind = rot()
            es = f"{NUM_ES[n]} {x['pl']}"
            opts = [m for m in (n - 1, n + 1) if 2 <= m <= 10]
            groups = [[(NUM_ES[rng.choice(opts)], ["num"])] if opts else [], [(wrong_plural(x), ["plural"])]]
            out.append(act(rng, who, "comprar", kind, es, ru_num(n, x), groups, ["num", "plural"], pron=0.2, no_trap=0))
    for key in ["silla", "sillón", "estantería", "libro", "mesilla"]:
        x = N[key]
        who, kind = rot()
        es = f"{art(x, False, True)} {x['pl']}"
        groups = [[(art(x, False, True, flip=True), ["gender"])], [(x["es"], ["plural"])]]
        out.append(act(rng, who, "comprar", kind, es, f"несколько {x['gpl']}", groups, ["plural", "gender"]))

    # У меня есть диван. У нас два кресла.
    have = ["sofá", "televisión", "frigorífico", "armario", "sillón", "mesa", "cama", "estantería", "casa",
            "hotel", "bar", "restaurante", "tienda", "farmacia"]
    rot = who_kinds(rng, WHO, kinds=("yes", "yes", "q"), no_q=NO_Q_WHERE)
    for key in have:
        x = N[key]
        used = set()
        for _ in range(2):
            who, kind = rot(used)
            used.add((who, kind))
            es = f"{art(x, False)} {x['es']}"
            g = [(art(x, False, flip=True), ["gender"])]
            g2 = [("hay", ["hay"]), ("uno", ["num"])] if x["g"] == "m" else [("hay", ["hay"])]
            out.append(act(rng, who, "tener", kind, es, f"есть {x['nom']}", [g, g2], ["gender"],
                           ru_subj=HAVE[who], no_trap=0))
    for key, lo, hi in [("sillón", 2, 4), ("habitación", 2, 6), ("silla", 2, 10), ("cama", 2, 4), ("sofá", 2, 3),
                        ("armario", 2, 4), ("televisión", 2, 3), ("libro", 2, 10), ("ventana", 2, 8)]:
        x = N[key]
        for n in sample(rng, range(lo, hi + 1), 2):
            who, kind = rot()
            es = f"{NUM_ES[n]} {x['pl']}"
            opts = [m for m in (n - 1, n + 1) if 2 <= m <= 10]
            groups = [[(NUM_ES[rng.choice(opts)], ["num"])], [(wrong_plural(x), ["plural"])]]
            out.append(act(rng, who, "tener", kind, es, ru_num(n, x), groups, ["num", "plural"],
                           ru_subj=HAVE[who], pron=0.2, no_trap=0))

    # Открываю окно, закрываем окна.
    rot = who_kinds(rng, WHO)
    for verb in ("abrir", "cerrar"):
        used = set()
        for key in ["ventana", "puerta", "armario", "frigorífico"]:
            x = N[key]
            for _ in range(3):
                who, kind = rot(used)
                used.add((who, kind))
                groups = [[(art(x, True, flip=True), ["gender"])], [(art(x, True, True), [])]]
                out.append(act(rng, who, verb, kind, the(x), x["acc"], groups, ["gender"]))
        for key in ["ventana", "puerta"]:
            x = N[key]
            for _ in range(3):
                who, kind = rot(used)
                used.add((who, kind))
                groups = [[(art(x, True), ["plural"]), (x["es"], ["plural"])], [(art(x, True, True, flip=True), ["gender"])]]
                out.append(act(rng, who, verb, kind, the(x, True), x["npl"], groups, ["plural"]))
    return out


# ---------- 4. Где что: estar с существительным ----------

# Что где стоит в доме (estar en): кровать в спальне, книга на столе.
IN_ROOM = {
    "cama": ["dormitorio", "habitación"], "mesa": ["cocina", "salón", "habitación"],
    "silla": ["cocina", "salón", "habitación", "dormitorio"], "estantería": ["salón", "habitación", "dormitorio"],
    "mesilla": ["dormitorio", "habitación"], "televisión": ["salón", "cocina", "dormitorio", "habitación"],
    "sofá": ["salón", "habitación"], "armario": ["dormitorio", "habitación", "salón", "cocina"],
    "frigorífico": ["cocina"], "horno": ["cocina"], "sillón": ["salón", "habitación", "dormitorio"],
}
BOOK_ON = ["mesa", "estantería", "mesilla", "sofá", "cama", "silla", "sillón", "armario"]
# Мебель рядом с мебелью: (что, предлоги, относительно чего).
FURN_POS = [
    ("mesilla", ["lado", "derecha", "izquierda", "cerca"], "cama"),
    ("televisión", ["enfrente"], "sofá"), ("televisión", ["enfrente"], "cama"), ("televisión", ["enfrente"], "sillón"),
    ("televisión", ["lado", "derecha", "izquierda"], "ventana"), ("televisión", ["lado", "derecha", "izquierda"], "estantería"),
    ("sillón", ["lado", "derecha", "izquierda", "enfrente"], "sofá"), ("sillón", ["lado", "cerca", "derecha", "izquierda"], "ventana"),
    ("sillón", ["enfrente"], "televisión"),
    ("sofá", ["enfrente"], "televisión"), ("sofá", ["lado", "cerca", "enfrente", "lejos"], "ventana"),
    ("sofá", ["lado", "derecha", "izquierda", "enfrente"], "sillón"),
    ("silla", ["detrás"], "puerta"), ("silla", ["lado", "cerca"], "mesa"), ("silla", ["lado", "cerca", "derecha", "izquierda"], "ventana"),
    ("silla", ["lado"], "cama"), ("silla", ["lado"], "armario"),
    ("mesa", ["lado", "cerca", "enfrente", "lejos"], "ventana"), ("mesa", ["enfrente", "lado"], "sofá"), ("mesa", ["lado", "cerca"], "puerta"),
    ("estantería", ["lado", "derecha", "izquierda", "enfrente"], "ventana"), ("estantería", ["lado", "derecha", "izquierda"], "puerta"),
    ("estantería", ["lado", "enfrente"], "cama"), ("estantería", ["lado", "derecha", "izquierda"], "armario"),
    ("estantería", ["detrás", "enfrente", "lado"], "sofá"), ("estantería", ["lado"], "televisión"),
    ("armario", ["lado", "derecha", "izquierda", "enfrente"], "puerta"), ("armario", ["lado", "derecha", "izquierda", "enfrente"], "ventana"),
    ("armario", ["lado", "enfrente"], "cama"),
    ("cama", ["lado", "enfrente", "cerca", "lejos"], "ventana"), ("cama", ["enfrente", "lejos", "lado"], "puerta"), ("cama", ["lado", "enfrente"], "armario"),
    ("frigorífico", ["lado", "derecha", "izquierda", "cerca", "lejos"], "horno"), ("frigorífico", ["lado", "derecha", "izquierda", "detrás"], "puerta"),
    ("frigorífico", ["lado", "cerca", "lejos"], "ventana"), ("frigorífico", ["lado", "cerca"], "mesa"),
    ("horno", ["lado", "derecha", "izquierda", "lejos", "cerca"], "frigorífico"), ("horno", ["lado", "enfrente", "cerca", "lejos"], "ventana"),
    ("horno", ["lado", "enfrente"], "mesa"),
]
# Между: (что, первое, второе) или (что, мн. ч.).
BETWEEN_HOUSE = [
    ("mesilla", "cama", "ventana"), ("mesilla", "cama", "armario"), ("armario", "puerta", "ventana"),
    ("estantería", "puerta", "ventana"), ("estantería", "armario", "ventana"), ("mesa", "sofá", "sillón"),
    ("mesa", "ventana", "puerta"), ("sillón", "sofá", "ventana"), ("sillón", "ventana", "estantería"),
    ("televisión", "ventana", "estantería"), ("frigorífico", "horno", "ventana"), ("frigorífico", "puerta", "ventana"),
    ("horno", "frigorífico", "ventana"), ("silla", "mesa", "ventana"), ("silla", "armario", "puerta"),
    ("cama", "ventana", "armario"), ("sofá", "ventana", "puerta"), ("sofá", "sillón", "estantería"),
]
BETWEEN_PL = [("sofá", "sillón"), ("cama", "mesilla"), ("mesilla", "cama"), ("televisión", "ventana"),
              ("armario", "ventana"), ("estantería", "ventana"), ("sillón", "ventana"), ("mesa", "ventana"),
              ("sofá", "estantería"), ("silla", "ventana")]
# Что внутри чего в городе: кафе на площади, бар в отеле.
CITY_IN = {
    "plaza": ["cafetería", "bar", "restaurante", "farmacia", "tienda", "banco", "hotel", "museo", "teatro",
              "ayuntamiento", "catedral", "mercado"],
    "parque": ["cafetería", "bar", "restaurante", "museo"],
    "estación": ["cafetería", "bar", "restaurante", "farmacia", "tienda"],
    "hotel": ["bar", "restaurante", "cafetería", "tienda"],
    "museo": ["cafetería", "tienda", "restaurante"],
    "universidad": ["cafetería", "bar"],
    "hospital": ["cafetería", "farmacia"],
    "mercado": ["bar", "cafetería"],
    "supermercado": ["farmacia", "cafetería"],
}


def neg_ok(prep: str) -> bool:
    """«Не рядом с», «не справа от» — можно; «не около», «не далеко от» — по-русски так не говорят."""
    return prep not in ("lado", "lejos")


def build_things(rng) -> list:
    out = []
    kinds = Rot(["yes", "yes", "no", "q"], rng)

    def kind_for(prep):
        k = kinds()
        return "yes" if k == "no" and not neg_ok(prep) else k

    # Город: El banco está cerca de la plaza.
    town = [k for k in CITY]
    combos = [(a, p, b) for a in town for b in town if a != b for p in PREP]
    for a, prep, b in sample(rng, combos, 400):
        if len([x for x in out if x.get("_city")]) >= 120:
            break
        es, ru_t, groups, topics = tail_prep(prep, N[b])
        ph = thing(rng, N[a], kind_for(prep), es, ru_t, groups, topics)
        if len(ph["es"].split()) <= 8:
            ph["_city"] = True
            out.append(ph)
    # Город: кафе на площади.
    for cont, items in CITY_IN.items():
        for key in items:
            es, groups, topics = tail_at(N[cont])
            out.append(thing(rng, N[key], kinds(), es, ru_at(N[cont]), groups, topics))
    # Город: El banco está cerca. Банк рядом. / Банк недалеко. / Банк здесь.
    adv = [("cerca", "рядом", "не рядом", "lejos"), ("lejos", "далеко", "недалеко", "cerca"),
           ("a la derecha", "справа", "не справа", "izquierda"), ("a la izquierda", "слева", "не слева", "derecha"),
           ("aquí", "здесь", "не здесь", "allí"), ("allí", "там", "не там", "aquí"),
           ("lejos de aquí", "далеко отсюда", "недалеко отсюда", "cerca")]
    combos = [(a, k) for a in town for k in range(len(adv))]
    for a, i in sample(rng, combos, 70):
        es, ru_yes, ru_no, opp = adv[i]
        kind = kinds()
        topics = ["hay"] + (["place"] if i not in (4, 5) else [])
        ru_t = ru_no if kind == "no" else ru_yes
        ph = thing(rng, N[a], kind, es, ru_t, [[(opp, ["place"] if i not in (4, 5) else [])]], topics,
                   alt_tail=i in (0, 1))
        if kind == "no":  # «не» уже в ru_t: «Банк недалеко.»
            ph["ru"] = cap(f"{N[a]['nom']} {ru_t}.")
        out.append(ph)

    # Дом: холодильник на кухне.
    for key, rooms in IN_ROOM.items():
        for room in rooms:
            es, groups, topics = tail_at(N[room])
            out.append(thing(rng, N[key], kinds(), es, ru_at(N[room]), groups, topics))
    # Книга на столе.
    for key in BOOK_ON:
        es, groups, topics = tail_at(N[key])
        out.append(thing(rng, N["libro"], kinds(), es, ru_at(N[key]), groups, topics))
    # Мебель рядом с мебелью.
    for a, preps, b in FURN_POS:
        for prep in preps:
            es, ru_t, groups, topics = tail_prep(prep, N[b])
            ph = thing(rng, N[a], kind_for(prep), es, ru_t, groups, topics)
            if len(ph["es"].split()) <= 8:
                out.append(ph)
    # Между.
    for a, b, c in BETWEEN_HOUSE:
        es = f"entre {the(N[b])} y {the(N[c])}"
        ru_t = f"между {N[b]['ins']} и {N[c]['ins']}"
        k = rng.choice(["yes", "yes", "q"])
        groups = [[("en", ["place"]), ("de", ["place"])], [(art(N[c], True, flip=True), ["gender"])]]
        out.append(thing(rng, N[a], k, es, ru_t, groups, ["place"]))
    for a, b in BETWEEN_PL:
        es = f"entre {the(N[b], True)}"
        ru_t = f"между {N[b]['ipl']}"
        groups = [[("en", ["place"]), ("de", ["place"])], [(N[b]["es"], ["plural"]), (art(N[b], True, True, flip=True), ["gender"])]]
        out.append(thing(rng, N[a], kinds(), es, ru_t, groups, ["place", "plural"]))
    # Комнаты рядом друг с другом.
    combos = [(a, p, b) for a in ROOMS for b in ROOMS if a != b for p in ("lado", "derecha", "izquierda", "enfrente")]
    for a, prep, b in sample(rng, combos, 24):
        es, ru_t, groups, topics = tail_prep(prep, N[b])
        ph = thing(rng, N[a], kind_for(prep), es, ru_t, groups, topics)
        if len(ph["es"].split()) <= 8:
            out.append(ph)

    # Мн. ч.: Книги на полке. Стулья на кухне. Отели рядом с площадью. Магазины далеко.
    pl_in = [("libro", BOOK_ON), ("silla", ["cocina", "salón", "habitación"]), ("sillón", ["salón", "habitación", "dormitorio"]),
             ("cama", ["dormitorio", "habitación"]), ("mesilla", ["dormitorio"]), ("estantería", ["salón", "habitación", "dormitorio", "cocina"]),
             ("armario", ["dormitorio", "habitación", "cocina"]), ("mesa", ["cocina", "salón"]), ("sofá", ["salón"]),
             ("bar", ["plaza", "estación", "parque"]), ("tienda", ["plaza", "estación"]), ("restaurante", ["plaza", "hotel"]),
             ("farmacia", ["plaza", "estación"])]
    for key, conts in pl_in:
        for cont in conts:
            es, groups, topics = tail_at(N[cont])
            out.append(thing(rng, N[key], kinds(), es, ru_at(N[cont]), groups, topics, pl=True))
    # Во мн. ч. — то, чего в городе много: бары, магазины, рестораны, отели.
    town_pl = ["bar", "tienda", "restaurante", "hotel"]
    combos = [(a, p, b) for a in town_pl for b in town if a != b for p in ("lado", "cerca", "lejos", "enfrente", "detrás")]
    for a, prep, b in sample(rng, combos, 40):
        es, ru_t, groups, topics = tail_prep(prep, N[b])
        ph = thing(rng, N[a], kind_for(prep), es, ru_t, groups, topics, pl=True)
        if len(ph["es"].split()) <= 8:
            out.append(ph)
    for a, i in [(a, i) for a in town_pl + ["farmacia", "banco"] for i in (0, 1)]:
        es, ru_yes, ru_no, opp = adv[i]
        kind = kinds()
        ph = thing(rng, N[a], kind, es, ru_no if kind == "no" else ru_yes, [[(opp, ["place"])]], ["hay", "place"],
                   pl=True, alt_tail=True)
        if kind == "no":
            ph["ru"] = cap(f"{N[a]['npl']} {ru_no}.")
        out.append(ph)

    # Где банк? Где стулья? Где Ана?
    for key in [k for k in CITY + ROOMS + FURN if "cine" != k] + ["libro"]:
        x = N[key]
        words = ["dónde", "está"] + the(x).split()
        extra, t = pick(rng, words, [[("hay", ["hay"])], [(art(x, True, flip=True), ["gender"])],
                                     [("es", [])] if "inv" in x["tags"] else [("están", []), ("es", [])]])
        out.append(P(f"Где {x['nom']}?", sent(words, True), extra, who="él" if x["g"] == "m" else "ella",
                     verb="estar", topics=["hay"] + t))
    for key in ["libro", "silla", "sillón", "cama", "mesilla", "estantería", "armario", "mesa", "hotel", "bar",
                "tienda", "restaurante", "farmacia", "museo", "banco", "ventana", "puerta"]:
        x = N[key]
        words = ["dónde", "están"] + the(x, True).split()
        extra, t = pick(rng, words, [[("hay", ["hay"])], [(art(x, True, True, flip=True), ["gender"])],
                                     [("está", []), (wrong_plural(x), [])]])
        out.append(P(f"Где {x['npl']}?", sent(words, True), extra, who="ellos" if x["g"] == "m" else "ellas",
                     verb="estar", topics=["hay", "plural"] + t))
    for name, (ru, who) in NAMES.items():
        words = ["dónde", "está", name]
        extra, t = pick(rng, words, [[("hay", ["hay"])], [("estás", []), ("es", [])], [("están", [])]])
        out.append(P(f"Где {ru}?", sent(words, True), extra, who=who, verb="estar", topics=["hay"] + t))
    for x in out:
        x.pop("_city", None)
    return out


# ---------- 5. Что где есть: hay ----------

def loc_in(x):
    """en la plaza — на площади."""
    m = x["g"] == "m"
    groups = [[(art(x, True, flip=True), ["gender"]), ("al" if m else "a", [])]]
    return dict(es=en_(x).split(), ru=ru_at(x), style="phrase", groups=groups, topics=["place"])


def loc_prep(prep, x):
    """cerca del teatro — рядом с театром."""
    es, ru_t, groups, topics = tail_prep(prep, x)
    return dict(es=es.split(), ru=ru_t, style="phrase", groups=groups, topics=topics)


LOC_ADV = {
    "aquí": dict(es=["aquí"], ru="здесь", style="adv", groups=[], topics=[]),
    "allí": dict(es=["allí"], ru="там", style="adv", groups=[], topics=[]),
    "cerca": dict(es=["cerca"], ru="рядом", style="cerca", groups=[[("lejos", ["place"])]], topics=["place"]),
}


def there(rng, kind, x, loc, n=None, unos=False):
    """Hay: En la plaza hay una farmacia. / ¿Hay un banco cerca? / No hay farmacia aquí. / Hay cuatro sillas…"""
    if kind == "no" and "inv" in x["tags"]:
        kind = "yes"  # «Здесь нет кафе» — не видно, одного или нескольких: такую фразу не делаем
    q, neg = kind == "q", kind == "no"
    pl = bool(n) or unos
    if neg:
        thing_es = [x["pl"] if pl else x["es"]]
        thing_ru = f"нет {x['gpl'] if pl else x['gen']}"
    elif n:
        thing_es = [NUM_ES[n], x["pl"]]
        thing_ru = ru_num(n, x)
    elif unos:
        thing_es = [art(x, False, True), x["pl"]]
        thing_ru = f"есть несколько {x['gpl']}"
    else:
        thing_es = [art(x, False), x["es"]]
        thing_ru = f"есть {x['nom']}"
    hay = (["no"] if neg else []) + ["hay"]
    L = loc["es"]
    hay_first = hay + thing_es + L
    loc_first = L + hay + thing_es
    if q:
        main, alts = hay_first, ([loc_first] if loc["style"] != "cerca" else [])
    elif neg:
        main, alts = hay_first, [loc_first]
    elif loc["style"] == "cerca":
        main, alts = hay_first, [loc_first]
    else:
        main, alts = loc_first, [hay_first]
    ru_text = ru_sent([loc["ru"], thing_ru], q)
    # Ловушки: está или определённый артикль (одно из двух: вместе они дали бы «El banco está…»),
    # род, число, место.
    g_verb = [("están" if pl else "está", ["hay"]), (art(x, True, pl), ["hay"])]
    groups = [g_verb]
    topics = ["hay"] + loc["topics"]
    if neg:  # после no hay — без артикля: un, una в ловушки не даём (No hay un banco — тоже верно)
        groups = [[("están" if pl else "está", ["hay"])], [(art(x, True, pl, flip=True), ["gender"])]]
        if pl:
            groups.append([(x["es"], ["plural"])])
            topics += ["plural"]
        else:
            groups.append([("es", [])])
    elif n:
        opts = [m for m in (n - 1, n + 1) if 2 <= m <= 10]
        groups.append([(NUM_ES[rng.choice(opts)], ["num"])])
        groups.append([(wrong_plural(x), ["plural"])])
        topics += ["num", "plural"]
    elif unos:
        groups.append([(art(x, False, True, flip=True), ["gender"])])
        groups.append([(x["es"], ["plural"])])
        topics += ["plural"]
    else:
        g = [(art(x, False, flip=True), ["gender"])] * 2 + ([("uno", ["num"])] if x["g"] == "m" else [])
        groups.append(g)
    groups += loc["groups"]
    extra, t = pick(rng, main, groups)
    return P(ru_text, sent(main, q), extra, verb="haber", topics=topics + t, alt=[sent(a, q) for a in alts] or None)


# Что есть в комнате / в здании (hay + un, una).
ROOM_HAS = {
    "cocina": ["frigorífico", "horno", "mesa", "televisión", "armario", "estantería", "silla"],
    "salón": ["sofá", "sillón", "televisión", "mesa", "estantería", "armario"],
    "dormitorio": ["cama", "mesilla", "armario", "televisión", "sillón", "estantería", "mesa"],
    "habitación": ["cama", "mesa", "silla", "armario", "televisión", "sillón", "estantería", "mesilla", "sofá"],
}
CITY_HAS = dict(CITY_IN)
CITY_HAS["ciudad"] = ["catedral", "universidad", "museo", "teatro", "hospital", "estación", "mercado", "parque",
                      "supermercado", "colegio", "gasolinera"]
# Сколько чего: (где, [(что, от, до)]).
COUNTS = {
    "casa": [("habitación", 2, 10), ("ventana", 2, 10), ("puerta", 2, 6), ("dormitorio", 2, 5), ("cama", 2, 8),
             ("televisión", 2, 4), ("armario", 2, 6), ("sofá", 2, 3), ("sillón", 2, 6), ("silla", 2, 10),
             ("mesa", 2, 5), ("estantería", 2, 8)],
    "habitación": [("cama", 2, 4), ("silla", 2, 6), ("ventana", 2, 4), ("mesilla", 2, 2), ("sillón", 2, 3),
                   ("armario", 2, 3), ("mesa", 2, 3), ("estantería", 2, 5)],
    "salón": [("sillón", 2, 5), ("sofá", 2, 3), ("silla", 2, 10), ("ventana", 2, 5), ("puerta", 2, 3),
              ("estantería", 2, 6), ("mesa", 2, 3)],
    "cocina": [("silla", 2, 8), ("ventana", 2, 3), ("armario", 2, 8), ("estantería", 2, 5), ("mesa", 2, 3)],
    "dormitorio": [("cama", 2, 3), ("mesilla", 2, 2), ("ventana", 2, 3), ("armario", 2, 3), ("silla", 2, 4),
                   ("sillón", 2, 2), ("estantería", 2, 4)],
    "mesa": [("libro", 2, 10)], "estantería": [("libro", 2, 10)], "mesilla": [("libro", 2, 5)],
    "plaza": [("bar", 2, 10), ("cafetería", 2, 8), ("restaurante", 2, 10), ("tienda", 2, 10), ("hotel", 2, 5),
              ("farmacia", 2, 3), ("banco", 2, 5)],
    "ciudad": [("hotel", 2, 10), ("museo", 2, 10), ("teatro", 2, 6), ("hospital", 2, 5), ("universidad", 2, 4),
               ("parque", 2, 10), ("mercado", 2, 6), ("supermercado", 2, 10), ("colegio", 2, 10), ("catedral", 2, 3),
               ("estación", 2, 4), ("plaza", 2, 10), ("gasolinera", 2, 8), ("cafetería", 2, 10)],
    "hotel": [("restaurante", 2, 4), ("bar", 2, 5), ("cafetería", 2, 3), ("tienda", 2, 6)],
    "estación": [("cafetería", 2, 5), ("bar", 2, 6), ("tienda", 2, 10), ("restaurante", 2, 4)],
    "universidad": [("cafetería", 2, 5), ("bar", 2, 3)],
    "hospital": [("cafetería", 2, 3), ("farmacia", 2, 3)],
    "mercado": [("bar", 2, 8), ("cafetería", 2, 4)],
    "restaurante": [("mesa", 5, 10)], "bar": [("mesa", 2, 10)], "cafetería": [("mesa", 3, 10)],
}
# «Здесь стол и четыре стула»: (одно, другое, от, до).
PAIRS = [("mesa", "silla", 2, 8), ("sofá", "sillón", 2, 3), ("cama", "mesilla", 2, 2), ("armario", "estantería", 2, 4),
         ("televisión", "sillón", 2, 3), ("mesa", "sillón", 2, 4), ("cama", "silla", 2, 3), ("hotel", "restaurante", 2, 4),
         ("banco", "farmacia", 2, 3), ("parque", "cafetería", 2, 5), ("museo", "teatro", 2, 3),
         ("supermercado", "tienda", 2, 10), ("catedral", "museo", 2, 5), ("plaza", "bar", 2, 10), ("mercado", "bar", 2, 6),
         ("estación", "hotel", 2, 5), ("sofá", "silla", 2, 6), ("frigorífico", "armario", 2, 6)]


def build_hay(rng) -> list:
    out = []
    kinds = Rot(["yes", "yes", "yes", "q", "q", "no"], rng)
    # В комнате / в здании / в городе есть …
    for cont, items in list(ROOM_HAS.items()) + list(CITY_HAS.items()):
        for key in items:
            out.append(there(rng, kinds(), N[key], loc_in(N[cont])))
    # Здесь / там / рядом есть …
    town = [k for k in CITY if "one" not in N[k]["tags"]]
    for key in town:
        for adv in sample(rng, list(LOC_ADV), 2):
            out.append(there(rng, kinds(), N[key], LOC_ADV[adv]))
    # Рядом с театром есть банк. За отелем есть парковка.
    combos = [(a, p, b) for a in town for b in CITY if a != b for p in ("lado", "cerca", "derecha", "izquierda", "enfrente", "detrás")]
    n = 0
    for a, prep, b in sample(rng, combos, 300):
        ph = there(rng, kinds(), N[a], loc_prep(prep, N[b]))
        if len(ph["es"].split()) <= 8:
            out.append(ph)
            n += 1
        if n >= 90:
            break
    # Между банком и аптекой есть бар.
    for _ in range(12):
        a, b, c = rng.sample(town, 3)
        L = dict(es=f"entre {the(N[b])} y {the(N[c])}".split(), ru=f"между {N[b]['ins']} и {N[c]['ins']}",
                 style="phrase", groups=[[("en", ["place"]), ("de", ["place"])]], topics=["place"])
        ph = there(rng, rng.choice(["yes", "yes", "q"]), N[a], L)
        if len(ph["es"].split()) <= 8:
            out.append(ph)
    # Несколько: hay unos bares.
    for cont, key in [("plaza", "bar"), ("plaza", "tienda"), ("plaza", "restaurante"), ("estación", "tienda"),
                      ("estación", "cafetería"), ("ciudad", "museo"), ("ciudad", "parque"), ("ciudad", "hotel"),
                      ("salón", "sillón"), ("cocina", "silla"), ("habitación", "estantería"), ("mesa", "libro"),
                      ("estantería", "libro"), ("mesilla", "libro"), ("dormitorio", "armario"), ("hotel", "tienda"),
                      ("hotel", "restaurante"), ("parque", "cafetería"), ("mercado", "bar")]:
        out.append(there(rng, rng.choice(["yes", "yes", "q"]), N[key], loc_in(N[cont]), unos=True))
    for key in ["tienda", "bar", "restaurante", "hotel", "farmacia", "banco", "museo", "supermercado", "parque",
                "cafetería", "gasolinera", "aparcamiento"]:
        out.append(there(rng, rng.choice(["yes", "q"]), N[key], LOC_ADV[rng.choice(["aquí", "allí", "cerca"])], unos=True))
    # Нет: рядом нет баров.
    for key in ["bar", "tienda", "farmacia", "hotel", "restaurante", "banco", "museo", "supermercado"]:
        out.append(there(rng, "no", N[key], LOC_ADV[rng.choice(["aquí", "allí", "cerca"])], n=None, unos=True))
    # Числа.
    for cont, items in COUNTS.items():
        for key, lo, hi in items:
            for k in sample(rng, range(lo, hi + 1), 2 if hi - lo >= 2 else 1):
                out.append(there(rng, rng.choice(["yes", "yes", "yes", "q"]), N[key], loc_in(N[cont]), n=k))
    for key in ["tienda", "bar", "restaurante", "hotel", "farmacia", "banco", "cafetería", "museo", "supermercado",
                "parque", "aparcamiento", "gasolinera", "estación", "colegio", "teatro"]:
        for adv in ("aquí", "allí"):
            k = rng.randint(2, {"estación": 4, "teatro": 6}.get(key, 10))  # «Здесь семь вокзалов» — странно
            out.append(there(rng, rng.choice(["yes", "yes", "q"]), N[key], LOC_ADV[adv], n=k))
    # Здесь стол и четыре стула.
    for one, many, lo, hi in PAIRS:
        a, b = N[one], N[many]
        for k in sample(rng, range(lo, hi + 1), 2 if hi > lo else 1):
            adv = rng.choice(["aquí", "allí"])
            words = [adv, "hay", art(a, False), a["es"], "y", NUM_ES[k], b["pl"]]
            alt = ["hay", art(a, False), a["es"], "y", NUM_ES[k], b["pl"], adv]
            ru = ru_sent([LOC_ADV[adv]["ru"], a["nom"], "и", ru_num(k, b)])
            opts = [m for m in (k - 1, k + 1) if 2 <= m <= 10]
            g = [(art(a, False, flip=True), ["gender"])] + ([("uno", ["num"])] if a["g"] == "m" else [])
            extra, t = pick(rng, words, [g, [(NUM_ES[rng.choice(opts)], ["num"])], [(wrong_plural(b), ["plural"])]])
            out.append(P(ru, sent(words), extra, verb="haber", topics=["num", "plural", "gender", "hay"] + t, alt=[sent(alt)]))
    # Что есть на площади? Что есть рядом с отелем?
    for cont in ["plaza", "parque", "estación", "hotel", "universidad", "hospital", "mercado", "ciudad", "museo",
                 "cocina", "salón", "dormitorio", "casa", "mesa", "estantería"]:
        L = loc_in(N[cont])
        words = ["qué", "hay"] + L["es"]
        extra, t = pick(rng, words, [[("dónde", [])], [("está", ["hay"]), ("es", [])]] + L["groups"])
        out.append(P(ru_sent(["что есть", L["ru"]], True), sent(words, True), extra, verb="haber", topics=["hay"] + L["topics"] + t))
    combos = [(p, b) for b in CITY for p in ("lado", "cerca", "enfrente", "detrás", "derecha", "izquierda")]
    for prep, b in sample(rng, combos, 30):
        L = loc_prep(prep, N[b])
        words = ["qué", "hay"] + L["es"]
        if len(words) > 8:
            continue
        extra, t = pick(rng, words, [[("dónde", []), ("está", ["hay"])]] + L["groups"])
        out.append(P(ru_sent(["что есть", L["ru"]], True), sent(words, True), extra, verb="haber", topics=["hay"] + L["topics"] + t))
    # Где есть аптека?
    for key in ["farmacia", "banco", "hotel", "supermercado", "restaurante", "bar", "cafetería", "gasolinera",
                "aparcamiento", "tienda", "hospital", "mercado"]:
        x = N[key]
        words = ["dónde", "hay", art(x, False), x["es"]]
        extra, t = pick(rng, words, [[("está", ["hay"]), (art(x, True), ["hay"])], [(art(x, False, flip=True), ["gender"])],
                                     [("qué", [])]])
        out.append(P(f"Где есть {x['nom']}?", sent(words, True), extra, verb="haber", topics=["hay", "gender"] + t))
    return out


# ---------- Сборка и проверка ----------

DEF_TO_INDEF = {"el": "un", "la": "una", "los": "unos", "las": "unas"}
INDEF_TO_DEF = {v: k for k, v in DEF_TO_INDEF.items()}
PREPS_BEFORE_NOUN = ("de", "en", "a", "entre", "y")


def unsafe_traps(words: list, extra: list) -> set:
    """Ловушки, которые после предлога дали бы другую верную фразу:
    cerca de la plaza → cerca de una plaza, en la cocina → en una cocina, del hotel → de un hotel,
    en un banco → en el banco."""
    low = [w.lower() for w in words]
    tiles = set(low) | {e.lower() for e in extra}
    bad = set()
    for i, w in enumerate(low):
        prev = low[i - 1] if i else ""
        if prev in PREPS_BEFORE_NOUN:
            if w in DEF_TO_INDEF:
                bad.add(DEF_TO_INDEF[w])
            if w in INDEF_TO_DEF:
                bad.add(INDEF_TO_DEF[w])
                if w == "un":
                    bad |= {"al", "del"}
        if w == "del" and "de" in tiles or w == "al" and "a" in tiles:
            bad.add("un")
    return bad


def build() -> list[dict]:
    rng = random.Random(20261206)
    out = build_move(rng) + build_wh(rng) + build_people(rng) + build_articles(rng) + build_things(rng) + build_hay(rng)
    good = []
    for p in out:
        words = p["es"].strip("¿?¡!.").split()
        if len(words) > 8:
            continue
        ans = {w.lower() for w in words}
        extra = [e for e in p["extra"] if e.lower() not in ans]
        bad = unsafe_traps(words, extra)
        extra = [e for e in extra if e not in bad]
        for e in ("es", "están" if "está" in ans else "está"):  # запас, если ловушек осталось мало
            if len(extra) < 2 and e not in ans and e not in extra:
                extra.append(e)
        while len(words) + len(extra) > 12 and len(extra) > 2:
            extra.pop()
        p["extra"] = extra
        good.append(p)
    return good


if __name__ == "__main__":
    save(LESSON, build())
